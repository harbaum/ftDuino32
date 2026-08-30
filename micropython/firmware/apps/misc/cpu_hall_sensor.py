import esp32
import time

while True:
    print("Hall", esp32.hall_sensor())     # read the internal hall sensor
    time.sleep(0.25)