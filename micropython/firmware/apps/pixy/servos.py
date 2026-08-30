# pixy/servos.py
import time
from pixy2 import Pixy2

pixy2 = Pixy2()

for i in range(5):
    pixy2.set_servos(0, 1000)
    time.sleep(1)
    pixy2.set_servos(500, 500)
    time.sleep(1)
    pixy2.set_servos(1000, 0)
    time.sleep(1)

# return to center
pixy2.set_servos(500, 500)
