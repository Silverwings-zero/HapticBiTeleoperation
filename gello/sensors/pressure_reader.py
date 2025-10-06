import serial
import threading

class PressureReader:
    def __init__(self,port="/dev/serial/by-id/usb-Arduino__www.arduino.cc__0042_34331323635351D072D1-if00",baudrate=9600):
        self.ser = serial.Serial(port, baudrate, timeout=1)
        self.latest_pressure = 0.0
        self._lock = threading.Lock()
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()

    def _read_loop(self):
        while True:
            # try:
            #     line = self.ser.readline().decode("utf-8").strip()
            #     if line:
            #         pressure = float(line)
            #         print(f"Pressure read: {pressure}")
            #         with self._lock:
            #             self.latest_pressure = pressure
            # # except Exception as e:
            # #     print(f"Pressure read error: {e} with line: {line}")
            # #     continue
            try:
                line = self.ser.readline().decode("utf-8").strip()
                if line:
                    pressure = float(line)
                    print(f"Pressure read: {pressure}")
                    with self._lock:
                        self.latest_pressure = pressure
            except serial.SerialException as e:
                print(f"Pressure read error: {e} with line: {line if 'line' in locals() else 'N/A'}")
            except Exception as e:
                print(f"Unexpected error reading pressure sensor: {e}")


    def get_pressure(self):
        with self._lock:
            return self.latest_pressure
