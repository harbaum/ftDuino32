# pixy/led_rainbow.py
from pixy2 import Pixy2

pixy2 = Pixy2()

# fade red in
for v in range(256):
    pixy2.set_led(v,0,0)

# cycle three times through rainbow
for i in range(5):
    for v in range(256):
        pixy2.set_led(255,v,0)
    for v in reversed(range(256)):
        pixy2.set_led(v,255,0)
    for v in range(256):
        pixy2.set_led(0,255,v)
    for v in reversed(range(256)):
        pixy2.set_led(0,v,255)
    for v in range(256):
        pixy2.set_led(v,0,255)
    for v in reversed(range(256)):
        pixy2.set_led(255,0,v)

# fade red out
for v in reversed(range(256)):
    pixy2.set_led(v,0,0)
