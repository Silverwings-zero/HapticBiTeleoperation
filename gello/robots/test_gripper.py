# import serial
# import time
# import struct

# def test_arduino_gripper(port="/dev/ttyACM1", baudrate=115200):
#     """
#     Test Arduino gripper with sample values and read binary feedback.
    
#     Args:
#         port (str): Serial port path (e.g., "/dev/ttyACM0" on Linux, "COM3" on Windows)
#         baudrate (int): Baud rate (should match Arduino: 115200)
#     """
#     try:
#         # Open serial connection
#         ser = serial.Serial(port, baudrate, timeout=1)
#         print(f"Opened serial port {port} at {baudrate} baud.")
        
#         # Wait for Arduino to reset and initialize
#         time.sleep(3)
#         print("Waiting for Arduino initialization...")
        
#         # Clear any initial messages from Arduino
#         ser.reset_input_buffer()
        
#         # Test values: 0.0 = fully open (270°), 1.0 = fully closed (180°)
#         test_values = [
#             0.0,    # Fully open
#             0.25,   # Quarter closed
#             0.5,    # Half closed  
#             0.75,   # Three quarters closed
#             1.0,    # Fully closed
#             0.5,    # Back to half
#             0.0     # Back to fully open
#         ]
        
#         print("\nStarting gripper test sequence...")
#         print("Expected positions: 0.0->270°, 0.5->225°, 1.0->180°\n")
        
#         for i, val in enumerate(test_values):
#             print(f"Test {i+1}/{len(test_values)}: Sending {val:.3f}")
            
#             # Send command to Arduino
#             command = f"{val:.3f}\n"
#             ser.write(command.encode('utf-8'))
#             ser.flush()
            
#             # Give gripper time to move
#             time.sleep(1.5)
            
#             # Read binary response from Arduino
#             # Arduino sends 4 bytes: [motor1_id, motor1_pos, motor2_id, motor2_pos]
#             response_count = 0
#             start_time = time.time()
            
#             while time.time() - start_time < 3.0 and response_count < 5:
#                 if ser.in_waiting >= 4:
#                     try:
#                         # Read 4 bytes of binary data
#                         raw_data = ser.read(4)
#                         if len(raw_data) == 4:
#                             # Unpack binary data as unsigned bytes
#                             motor1_id, motor1_pos, motor2_id, motor2_pos = struct.unpack('BBBB', raw_data)
#                             print(f"  Response: Motor {motor1_id}={motor1_pos}°, Motor {motor2_id}={motor2_pos}°")
#                             response_count += 1
#                         else:
#                             print(f"  Incomplete data received: {len(raw_data)} bytes")
#                     except Exception as e:
#                         print(f"  Error reading response: {e}")
#                         # Clear buffer if there's an error
#                         ser.reset_input_buffer()
#                         break
                
#                 time.sleep(0.1)
            
#             if response_count == 0:
#                 print("  No valid responses received")
            
#             print(f"  Waiting for movement to complete...\n")
#             time.sleep(1.5)
        
#         print("Test sequence completed!")
#         ser.close()
#         print("Serial port closed.")
        
#     except serial.SerialException as e:
#         print(f"Serial error: {e}")
#         print("Make sure:")
#         print("- Arduino is connected")
#         print("- Correct port is specified") 
#         print("- No other programs are using the serial port")
#     except KeyboardInterrupt:
#         print("\nTest interrupted by user")
#         if 'ser' in locals() and ser.is_open:
#             ser.close()
#     except Exception as e:
#         print(f"Unexpected error: {e}")
#         if 'ser' in locals() and ser.is_open:
#             ser.close()

# def interactive_gripper_control(port="/dev/ttyACM1", baudrate=115200):
#     """
#     Interactive gripper control - allows manual input of values.
#     """
#     try:
#         ser = serial.Serial(port, baudrate, timeout=1)
#         print(f"Connected to gripper on {port}")
#         time.sleep(3)
#         ser.reset_input_buffer()
        
#         print("\n=== Interactive Gripper Control ===")
#         print("Enter values between 0.0 and 1.0:")
#         print("- 0.0 = fully open (270°)")
#         print("- 1.0 = fully closed (180°)")
#         print("- 'q' to quit\n")
        
#         while True:
#             try:
#                 user_input = input("Gripper position (0.0-1.0): ").strip()
                
#                 if user_input.lower() == 'q':
#                     break
                
#                 value = float(user_input)
                
#                 if 0.0 <= value <= 1.0:
#                     command = f"{value:.3f}\n"
#                     ser.write(command.encode('utf-8'))
#                     ser.flush()
#                     print(f"Sent: {value:.3f}")
                    
#                     # Read a few responses
#                     time.sleep(0.5)
#                     response_count = 0
#                     while ser.in_waiting >= 4 and response_count < 3:
#                         raw_data = ser.read(4)
#                         if len(raw_data) == 4:
#                             motor1_id, motor1_pos, motor2_id, motor2_pos = struct.unpack('BBBB', raw_data)
#                             print(f"Position: Motor {motor1_id}={motor1_pos}°, Motor {motor2_id}={motor2_pos}°")
#                             response_count += 1
#                 else:
#                     print("Value must be between 0.0 and 1.0")
                    
#             except ValueError:
#                 print("Please enter a valid number or 'q' to quit")
#             except KeyboardInterrupt:
#                 break
        
#         ser.close()
#         print("Disconnected.")
        
#     except Exception as e:
#         print(f"Error: {e}")

# if __name__ == "__main__":
#     print("Arduino Gripper Controller")
#     print("=" * 30)
    
#     # You may need to change this port based on your system:
#     # Linux: "/dev/ttyACM0", "/dev/ttyACM1", "/dev/ttyUSB0"  
#     # Windows: "COM3", "COM4", etc.
#     # macOS: "/dev/cu.usbmodem*"
    
#     PORT = "/dev/ttyACM1"  # Change this to match your Arduino port
    
#     print(f"Using port: {PORT}")
#     print("\nChoose test mode:")
#     print("1. Automatic test sequence")
#     print("2. Interactive control")
    
#     try:
#         choice = input("Enter choice (1 or 2): ").strip()
        
#         if choice == "1":
#             test_arduino_gripper(PORT)
#         elif choice == "2":
#             interactive_gripper_control(PORT)
#         else:
#             print("Invalid choice. Running automatic test...")
#             test_arduino_gripper(PORT)
            
#     except KeyboardInterrupt:
#         print("\nExiting...")

#!/usr/bin/env python3
"""
Minimal debug script to isolate where Arduino communication fails
"""

import serial
import time
import os
import sys

def check_hardware():
    """Check basic hardware connectivity"""
    print("=== Hardware Check ===")
    
    # Check if port exists
    port = "/dev/ttyACM1"
    if not os.path.exists(port):
        print(f"❌ Port {port} does not exist!")
        
        # List available ports
        import glob
        ports = glob.glob("/dev/ttyACM*") + glob.glob("/dev/ttyUSB*")
        if ports:
            print(f"Available ports: {ports}")
            return ports[0]
        else:
            print("No Arduino ports found!")
            return None
    else:
        print(f"✅ Port {port} exists")
        
    # Check permissions
    try:
        if os.access(port, os.R_OK | os.W_OK):
            print(f"✅ Port {port} has read/write permissions")
        else:
            print(f"❌ Port {port} lacks permissions. Try: sudo chmod 666 {port}")
    except:
        pass
        
    return port

def test_serial_open(port):
    """Test just opening the serial port"""
    print(f"\n=== Testing Serial Open ===")
    
    try:
        print(f"Opening {port}...")
        ser = serial.Serial()
        ser.port = port
        ser.baudrate = 115200
        ser.timeout = 2
        ser.write_timeout = 2
        
        print("Calling ser.open()...")
        ser.open()
        print("✅ Serial port opened successfully")
        
        print("Waiting 1 second...")
        time.sleep(1)
        
        print("Closing port...")
        ser.close()
        print("✅ Serial port closed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Failed to open serial port: {e}")
        return False

def test_minimal_write(port):
    """Test writing one byte with timeout"""
    print(f"\n=== Testing Minimal Write ===")
    
    try:
        ser = serial.Serial(port, 115200, timeout=1, write_timeout=1)
        print("✅ Port opened")
        
        print("Waiting for Arduino (1 second)...")
        time.sleep(1)
        
        print("Writing single byte 'A'...")
        bytes_written = ser.write(b'A')
        print(f"✅ Wrote {bytes_written} byte(s)")
        
        print("Closing...")
        ser.close()
        print("✅ Closed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Write test failed: {e}")
        return False

def test_arduino_response(port):
    """Check if Arduino is actually running and responding"""
    print(f"\n=== Testing Arduino Response ===")
    
    try:
        # Very short timeouts
        ser = serial.Serial(port, 115200, timeout=0.5, write_timeout=0.5)
        print("✅ Port opened with short timeouts")
        
        # Shorter Arduino wait
        print("Waiting for Arduino (2 seconds)...")
        time.sleep(2)
        
        # Check for any initial data
        if ser.in_waiting > 0:
            initial = ser.read(ser.in_waiting)
            print(f"📥 Arduino sent initial data: {initial}")
        else:
            print("📭 No initial data from Arduino")
        
        # Send simple command
        print("Sending '0.5\\n'...")
        ser.write(b'0.5\n')
        print("✅ Command sent")
        
        # Wait briefly for response
        print("Waiting 1 second for response...")
        time.sleep(1)
        
        if ser.in_waiting > 0:
            response = ser.read(ser.in_waiting)
            print(f"📥 Arduino responded: {len(response)} bytes: {response}")
        else:
            print("📭 No response from Arduino")
            print("   This suggests Arduino sketch is not running or not responding")
        
        ser.close()
        return True
        
    except Exception as e:
        print(f"❌ Arduino response test failed: {e}")
        return False

def check_arduino_sketch():
    """Remind user about Arduino sketch requirements"""
    print(f"\n=== Arduino Sketch Checklist ===")
    print("Make sure:")
    print("1. Arduino sketch is uploaded and running")
    print("2. Arduino Serial Monitor shows 'Gripper ready for teleoperation'")
    print("3. Baud rate is set to 115200 in sketch")
    print("4. Arduino is receiving power (LED should be on)")
    print("5. USB cable is good (try different cable)")
    print("6. No other programs are using the Arduino port")

def main():
    print("🔧 Minimal Arduino Debug Tool")
    print("=" * 40)
    
    # Step 1: Hardware check
    port = check_hardware()
    if not port:
        return
    
    # Step 2: Can we open the port?
    if not test_serial_open(port):
        print("\n❌ Cannot even open serial port!")
        print("Try: sudo chmod 666 /dev/ttyACM*")
        return
    
    # Step 3: Can we write to the port?
    if not test_minimal_write(port):
        print("\n❌ Cannot write to serial port!")
        return
    
    # Step 4: Is Arduino responding?
    if not test_arduino_response(port):
        return
    
    # Step 5: Sketch reminder
    check_arduino_sketch()
    
    print(f"\n=== Manual Test ===")
    print(f"Try this in terminal:")
    print(f"echo '0.5' > {port}")
    print(f"Then check Arduino Serial Monitor for response")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")