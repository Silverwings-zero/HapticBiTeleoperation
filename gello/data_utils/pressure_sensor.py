import threading
import serial
import time

class PressureSensorThread:
    def __init__(self, port="/dev/ttyACM0", baudrate=9600):
        self.latest_value = None
        self.lock = threading.Lock()
        self.running = True

        self.ser = serial.Serial(port, baudrate, timeout=1)
        self.thread = threading.Thread(target=self.read_loop, daemon=True)
        self.thread.start()

    def read_loop(self):
        while self.running:
            line = self.ser.readline().decode().strip()
            if line:
                try:
                    val = float(line)
                    with self.lock:
                        self.latest_value = val
                except ValueError:
                    continue

    def get_latest_value(self):
        with self.lock:
            return self.latest_value

    def stop(self):
        self.running = False
        self.thread.join()
        self.ser.close()
