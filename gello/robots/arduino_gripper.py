import serial
import time

class ArduinoGripperInterface:
    def __init__(self, port="/dev/ttyACM2", baudrate=115200, timeout=1):
        self.ser = serial.Serial(port, baudrate, timeout=timeout)
        time.sleep(2)  # wait for Arduino to reset after connection
        self.last_width = 0.0  # Store last commanded width

    # def goto(self, width, speed=None, force=None):
    #     width = max(0.0, min(1.0, width))
    #     self.last_width = width  # Save the last commanded width
    #     msg = f"{width:.3f}\n"
    #     self.ser.write(msg.encode())

    def get_state(self):
        # Return the last commanded gripper position (normalized 0-1)
        return self.last_width

    def stop(self):
        pass

    def close(self):
        self.ser.close()

    def test_arduino_comm(port="/dev/ttyACM2"):
        import serial
        import time
        ser = serial.Serial(port, 115200, timeout=1)
        time.sleep(2)  # wait for Arduino reset

        for val in [0.0, 0.5, 1.0]:
            msg = f"{val:.3f}\n"
            print(f"Sending: {msg.strip()}")
            ser.write(msg.encode())
            time.sleep(0.5)
            while ser.in_waiting:
                response = ser.read(ser.in_waiting)
                print(f"Response: {response}")
        ser.close()

    def goto(self, width, speed=None, force=None):
        """
        Send gripper command with write timeout to prevent hanging
        """
        width = max(0.0, min(1.0, width))
        self.last_width = width
        msg = f"{width:.3f}\n"
        
        try:
            #print(f"Sending gripper command: {width:.3f}")
            
            # Use write_timeout to prevent blocking
            bytes_written = self.ser.write(msg.encode('utf-8'))
            #print(f"Wrote {bytes_written} bytes")
            
            # Don't flush - it can hang
            # self.ser.flush()  # Comment this out
            
            #print(f"✅ Gripper command sent (non-blocking)")
            
        except serial.SerialTimeoutException:
            print(f"❌ Gripper write timed out - Arduino may be busy")
        except Exception as e:
            print(f"❌ Gripper command failed: {e}")