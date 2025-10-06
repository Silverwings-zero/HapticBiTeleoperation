import serial
import time

def read_load_cell():
    # Open serial connection
    ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
    time.sleep(2)  # Allow Arduino to reset

    print("Reading from load cell...")

    while True:
        try:
            raw = ser.readline()
            line = raw.decode('utf-8', errors='ignore').strip()
            if line:
                print(f"Load Cell {line}")
        except serial.SerialException as e:
            print(f"Serial error: {e}")
            break
        except KeyboardInterrupt:
            print("Exiting...")
            break

    ser.close()

read_load_cell()