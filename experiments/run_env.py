import datetime
import glob
import time
import keyboard
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
import tyro

from gello.agents.agent import BimanualAgent, DummyAgent
from gello.agents.gello_agent import GelloAgent
from gello.data_utils.format_obs import save_frame
from gello.env import RobotEnv
from gello.robots.robot import PrintRobot
from gello.zmq_core.robot_node import ZMQClientRobot

# Gripper client (Franka Hand)
from polymetis import GripperInterface

# Pressure sensor 
from gello.sensors.pressure_reader import PressureReader

# Gelsight Sensor
import subprocess
import os

# New Gripper 
from gello.robots.arduino_gripper import ArduinoGripperInterface


def launch_gelsight_demo():
    gelsight_python = "/home/panda/gsrobotics/gsrobotics-env/bin/python"
    demo_script = "/home/panda/gsrobotics/demo_liveview.py"

    # Check paths exist (optional)
    if not os.path.exists(gelsight_python):
        print(f"[GelSight] Python interpreter not found at {gelsight_python}")
        return
    if not os.path.exists(demo_script):
        print(f"[GelSight] Demo script not found at {demo_script}")
        return

    print("[GelSight] Launching live video stream...")
    # Launch demo_liveview.py as a background process
    subprocess.Popen([gelsight_python, demo_script])

DEFAULT_JOINT_6 = 0.8565767798912193  # Keeps wrist at default neutral pose
DEFAULT_MAX_GRIPPER = 1 #0.08
DEFAULT_JOINT_2 = -0.013338535955337325
DEFAULT_JOINT_4 = -0.020623556808653437

def map_omx_to_franka(omx_joints: np.ndarray, mapping: Tuple[int, ...], 
                      gripper_idx: Optional[int] = None, gripper_val: Optional[float] = None, robot: str = "sim_panda") -> np.ndarray:
    franka_joints = np.array([0.0, 0.0, DEFAULT_JOINT_2, 0.0, DEFAULT_JOINT_4, 0.0, DEFAULT_JOINT_6, 0.0])
    for i, franka_idx in enumerate(mapping):
        franka_joints[franka_idx] = omx_joints[i]
    # if gripper_idx is not None and gripper_val is not None:
    #     franka_joints[7] = gripper_val
    if gripper_idx is not None and gripper_val is not None:
        if robot.lower() == "sim_panda":
            franka_joints[7] = np.clip(gripper_val * 255, 0, 255)
        else:
            #franka_joints[7] = np.clip(gripper_val * DEFAULT_MAX_GRIPPER, 0.0, DEFAULT_MAX_GRIPPER)
            franka_joints[7] = np.clip((1.0 - gripper_val) * DEFAULT_MAX_GRIPPER, 0.0, DEFAULT_MAX_GRIPPER)


    return franka_joints


def print_color(*args, color=None, attrs=(), **kwargs):
    import termcolor

    if len(args) > 0:
        args = tuple(termcolor.colored(arg, color=color, attrs=attrs) for arg in args)
    print(*args, **kwargs)


@dataclass
class Args:
    agent: str = "none"
    robot_port: int = 6001
    wrist_camera_port: int = 5000
    base_camera_port: int = 5001
    hostname: str = "127.0.0.1"
    robot_type: str = None  # only needed for quest agent or spacemouse agent
    hz: int = 100
    start_joints: Optional[Tuple[float, ...]] = None

    gello_port: Optional[str] = "/dev/serial/by-id/usb-ROBOTIS_OpenCR_Virtual_ComPort_in_FS_Mode_FFFFFFFEFFFF-if00"
    mock: bool = False
    use_save_interface: bool = False
    data_dir: str = "~/bc_data"
    bimanual: bool = False
    verbose: bool = False

    # AP added for open manipulator x 
    joint_mapping: Tuple[int, int, int, int] = (0, 1, 2, 3)  # AP: mapping OM-X to Franka
    #For gripper 
    enable_gripper: bool = False
    gripper_omx_index: Optional[int] = 4  # e.g., 4 or 5 if your OM-X gripper output index
    gripper_franka_index: int = 7  # Franka gripper joint index
    robot: str = "sim_panda"



def main(args):
    
    #launch_gelsight_demo()



    #gripper_ip = "localhost"

    # Create GripperInterface client
    #gripper_client = GripperInterface(ip_address=gripper_ip)
    if args.robot != "sim_panda":
        gripper_client = ArduinoGripperInterface(port="/dev/ttyACM2", baudrate=115200)

    if args.mock:
        robot_client = PrintRobot(8, dont_print=True)
        camera_clients = {}
        gripper_client = None
    else:
        camera_clients = {
            # you can optionally add camera nodes here for imitation learning purposes
            # "wrist": ZMQClientCamera(port=args.wrist_camera_port, host=args.hostname),
            # "base": ZMQClientCamera(port=args.base_camera_port, host=args.hostname),
        }
        robot_client = ZMQClientRobot(port=args.robot_port, host=args.hostname)

    env = RobotEnv(robot_client, control_rate_hz=args.hz, camera_dict=camera_clients)

    if args.bimanual:
        if args.agent == "gello":
            # dynamixel control box port map (to distinguish left and right gello)
            right = "/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FT7WBG6A-if00-port0"
            left = "/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FT7WBEIA-if00-port0"
            left_agent = GelloAgent(port=left)
            right_agent = GelloAgent(port=right)
            agent = BimanualAgent(left_agent, right_agent)
        elif args.agent == "quest":
            from gello.agents.quest_agent import SingleArmQuestAgent

            left_agent = SingleArmQuestAgent(robot_type=args.robot_type, which_hand="l")
            right_agent = SingleArmQuestAgent(
                robot_type=args.robot_type, which_hand="r"
            )
            agent = BimanualAgent(left_agent, right_agent)
            # raise NotImplementedError
        elif args.agent == "spacemouse":
            from gello.agents.spacemouse_agent import SpacemouseAgent

            left_path = "/dev/hidraw0"
            right_path = "/dev/hidraw1"
            left_agent = SpacemouseAgent(
                robot_type=args.robot_type, device_path=left_path, verbose=args.verbose
            )
            right_agent = SpacemouseAgent(
                robot_type=args.robot_type,
                device_path=right_path,
                verbose=args.verbose,
                invert_button=True,
            )
            agent = BimanualAgent(left_agent, right_agent)
        else:
            raise ValueError(f"Invalid agent name for bimanual: {args.agent}")

        # System setup specific. This reset configuration works well on our setup. If you are mounting the robot
        # differently, you need a separate reset joint configuration.
        reset_joints_left = np.deg2rad([0, -90, -90, -90, 90, 0, 0])
        reset_joints_right = np.deg2rad([0, -90, 90, -90, -90, 0, 0])
        reset_joints = np.concatenate([reset_joints_left, reset_joints_right])
        curr_joints = env.get_obs()["joint_positions"]
        max_delta = (np.abs(curr_joints - reset_joints)).max()
        steps = min(int(max_delta / 0.01), 100)

        for jnt in np.linspace(curr_joints, reset_joints, steps):
            env.step(jnt)
    else:
        if args.agent == "gello":
            gello_port = args.gello_port
            if gello_port is None:
                usb_ports = glob.glob("/dev/serial/by-id/*")
                print(f"Found {len(usb_ports)} ports")
                # Filter for motor controller port
                gello_ports = [p for p in usb_ports if "OpenCR" in p or "ROBOTIS" in p]
                if len(gello_ports) == 0:
                    raise ValueError("No gello motor controller port found, please specify one or plug in the device")
                gello_port = gello_ports[0]
                print(f"Using gello motor controller port: {gello_port}")
                # if len(usb_ports) > 0:
                #     gello_port = usb_ports[0]
                #     print(f"using port {gello_port}")
                # else:
                #     raise ValueError(
                #         "No gello port found, please specify one or plug in gello"
                #     )
                if args.start_joints is None:
                    reset_joints = np.zeros(7)
                    for i in args.joint_mapping:
                        reset_joints[i] = 0.0  # or your preferred default
                else:
                    reset_joints = np.zeros(7)
                    reset_joints[6] = DEFAULT_JOINT_6
                    for omx_val, franka_idx in zip(args.start_joints, args.joint_mapping):
                        reset_joints[franka_idx] = omx_val

            else:
                    # maybe set reset_joints here as well, e.g. based on start_joints or default zeros
                if args.start_joints is not None:
                    reset_joints = np.zeros(7)
                    reset_joints[6] = DEFAULT_JOINT_6
                    for omx_val, franka_idx in zip(args.start_joints, args.joint_mapping):
                        reset_joints[franka_idx] = omx_val
                else:
                    reset_joints = np.zeros(7)
                    reset_joints[6] = DEFAULT_JOINT_6


            agent = GelloAgent(port=gello_port, start_joints=args.start_joints)
            curr_joints = env.get_obs()["joint_positions"]
            if reset_joints.shape == curr_joints[:7].shape:    #AP edited 
                max_delta = (np.abs(curr_joints[:7] - reset_joints)).max()
                steps = min(int(max_delta / 0.01), 100)

                for jnt in np.linspace(curr_joints[:7], reset_joints, steps):

                    #AP added
                    full_jnt = curr_joints.copy()
                    full_jnt[:7] = jnt  # only update mapped joints
                    env.step(full_jnt)
                    time.sleep(0.001)
        elif args.agent == "quest":
            from gello.agents.quest_agent import SingleArmQuestAgent

            agent = SingleArmQuestAgent(robot_type=args.robot_type, which_hand="l")
        elif args.agent == "spacemouse":
            from gello.agents.spacemouse_agent import SpacemouseAgent

            agent = SpacemouseAgent(robot_type=args.robot_type, verbose=args.verbose)
        elif args.agent == "dummy" or args.agent == "none":
            agent = DummyAgent(num_dofs=robot_client.num_dofs())
        elif args.agent == "policy":
            raise NotImplementedError("add your imitation policy here if there is one")
        else:
            raise ValueError("Invalid agent name")

    # going to start position
    print("Going to start position")


    # AP added for open manipulator x 
    raw_start_pos = agent.act(env.get_obs())  # OM-X 4-DOF output
    print(f"Raw agent output shape: {raw_start_pos.shape}, values: {raw_start_pos}")
    start_pos = map_omx_to_franka(raw_start_pos, args.joint_mapping)
    print(f"Mapped start_pos shape: {start_pos.shape}, values: {start_pos}")

    obs = env.get_obs()
    joints = obs["joint_positions"]
    print(f"Sliced env joint_positions shape: {joints[:7].shape}, values: {joints[:7]}")

    # AP modified 
    abs_deltas = np.abs(start_pos[:7]-joints[:7])
    id_max_joint_delta = np.argmax(abs_deltas)

    max_joint_delta = 0.8
    if abs_deltas[id_max_joint_delta] > max_joint_delta:
        id_mask = abs_deltas > max_joint_delta
        print()
        ids = np.arange(len(id_mask))[id_mask]
        for i, delta, joint, current_j in zip(
            ids, abs_deltas[id_mask], start_pos[:7][id_mask], joints[:7][id_mask]
        ):
            print(
                f"joint[{i}]: \t delta: {delta:4.3f} , leader: \t{joint:4.3f} , follower: \t{current_j:4.3f}"
            )

    print(f"Start pos: {len(start_pos)} Joints: {len(joints[:7])}")



    mapped_idxs = list(args.joint_mapping)
    assert len(start_pos[mapped_idxs]) == len(joints[mapped_idxs]), (
        f"Mapped agent output dim = {len(start_pos[mapped_idxs])}, "
        f"but env dim = {len(joints[mapped_idxs])}"
    )


    max_delta = 0.05


    for _ in range(25):
        obs = env.get_obs()
        raw_action = agent.act(obs)
        action = map_omx_to_franka(raw_action, args.joint_mapping)
        raw_action = agent.act(obs)
        if args.enable_gripper and args.gripper_omx_index is not None:
            gripper_val = raw_action[args.gripper_omx_index]
        else:
            gripper_val = None

        current_joints = obs["joint_positions"]
        delta = action[:7] - current_joints[:7]
        max_joint_delta = np.abs(delta).max()
        if max_joint_delta > max_delta:
            delta = delta / max_joint_delta * max_delta

        full_cmd = current_joints.copy()
        full_cmd[:7] = current_joints[:7] + delta
        #for gripper 
        full_cmd[7] = action[7]

        env.step(full_cmd)



    obs = env.get_obs()
    joints = obs["joint_positions"][:7]  # Only compare first 7 joints

    raw_action = agent.act(obs)
    print(f"Final action raw output: {raw_action.shape}, {raw_action}")

    # Pad to 7 DOFs
    action = np.zeros(7)
    action[:len(raw_action)] = raw_action

    if (action - joints > 0.5).any():

        print("Action is too big")

        # print which joints are too big
        joint_index = np.where(action - joints > 0.8)
        for j in joint_index:
            print(
                f"Joint [{j}], leader: {action[j]}, follower: {joints[j]}, diff: {action[j] - joints[j]}"
            )
        #exit()

    if args.use_save_interface:
        from gello.data_utils.keyboard_interface import KBReset

        kb_interface = KBReset()

    print_color("\nStart 🚀🚀🚀", color="green", attrs=("bold",))

    save_path = None
    start_time = time.time()
    grip_lock = False
    while True:
        num = time.time() - start_time
        message = f"\rTime passed: {round(num, 2)}          "
        print_color(
            message,
            color="white",
            attrs=("bold",),
            end="",
            flush=True
        )
       #action = agent.act(obs)

        dt = datetime.datetime.now()
        if args.use_save_interface:
            state = kb_interface.update()
            if state == "start" :
                dt_time = datetime.datetime.now()
                save_path = (
                    Path(args.data_dir).expanduser()
                    / args.agent
                    / dt_time.strftime("%m%d_%H%M%S")
                )
                save_path.mkdir(parents=True, exist_ok=True)
                print(f"Saving to {save_path}")

                # Create GelSight start trigger immediately when starting
                trigger_file = save_path / "start_video.trigger"
                trigger_file.touch()
                print(f"Start trigger for GelSight created at {trigger_file}")
                print(f"Saving to {save_path}")

                
            elif state == "save":
                assert save_path is not None, "something went wrong"

                obs=env.get_obs()
                pressure_value = env.get_pressure()
                obs["pressure"] = np.array([pressure_value], dtype=np.float32)
                #print(f"Saving pressure: {pressure_value} (from obs: {obs.get('pressure', 'missing')})")
                save_frame(save_path, dt, obs, action)
                
                # # Trigger GelSight every time without checking key
                # trigger_file = "/tmp/gello_trigger.txt"
                # if not os.path.exists(trigger_file):
                #     open(trigger_file, 'a').close()
                # os.utime(trigger_file, None)
            elif state == "normal":
                if save_path is not None:
                    # Create stop trigger
                    stop_trigger = save_path / "stop_video.trigger"
                    stop_trigger.touch()
                    print(f"Stop trigger created at {stop_trigger}")
                    
                    # Clean up start trigger to prevent re-detection
                    start_trigger = save_path / "start_video.trigger"
                    if start_trigger.exists():
                        try:
                            start_trigger.unlink()
                            print(f"Cleaned up start trigger: {start_trigger}")
                        except Exception as e:
                            print(f"Could not clean up start trigger: {e}")
                        
                save_path = None

            elif state == "lock_gripper":
                grip_lock = not grip_lock

            else:
                raise ValueError(f"Invalid state {state}")

        raw_action = agent.act(obs)
       #print(f"Raw action from agent: {raw_action}")


        # Extract gripper value if enabled
        if args.enable_gripper and args.gripper_omx_index is not None:
            gripper_val = raw_action[args.gripper_omx_index]
        else:
            gripper_val = None

        # Create full 8-DOF vector from mapped OM-X output
        mapped_action = map_omx_to_franka(
            raw_action,
            args.joint_mapping,
            gripper_idx=args.gripper_franka_index,
            gripper_val=gripper_val,
            robot=args.robot,
        )

        # Start with current joint positions
        full_action = np.copy(obs["joint_positions"])

        # Only update mapped OM-X joints
        for i, franka_idx in enumerate(args.joint_mapping):
            full_action[franka_idx] = mapped_action[franka_idx]


        if args.enable_gripper:
            # print("✅ Gripper is enabled")
            if args.robot.lower() != "sim_panda":
            #    print("✅ Robot is not sim_panda")
               gripper_pos = mapped_action[args.gripper_franka_index]
               #print(f"Sending gripper command: {gripper_pos}")
               gripper_client.goto(gripper_pos) #, speed=100, force=50)
            else:
                # Simulation: include gripper in joint command
                full_action[args.gripper_franka_index] = mapped_action[args.gripper_franka_index]


        env.step(full_action)


if __name__ == "__main__":
    main(tyro.cli(Args))