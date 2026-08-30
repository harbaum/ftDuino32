# o1_fade.py

# This test is somewhat tricky for the tle94108 driver as the value of
# O1 will regularily pass the values of O2 and O4 and thus the PWM unit
# will in that moment be shared with between those ports. The transition
# must not cause any unwanted intermediate state which would cause e.g.
# a LED to flicker

import sys
if "ftduino32.io.output" in sys.modules:
        del sys.modules["ftduino32.io.output"]

import ftduino32.io.output
import time

# open the generic output driver. This will automatically
# select the matching driver for the two supported driver chips
dev = ftduino32.io.output.Output(False)
dev.status()

# set three different PWM values. This will work with both chips
dev.set_o(dev.O1, 10, dev.HIGH)
time.sleep(0.5)
dev.set_o(dev.O1, 255, dev.HIGH)
time.sleep(0.5)
dev.set_o(dev.O1, 0, dev.HIGH)

dev.set_o(dev.O2, 100, dev.HIGH)
dev.set_o(dev.O4, 50, dev.HIGH)
#dev.set_o(dev.O3, 50, dev.HIGH)

# and fade O1 up and down
while True:
    for i in range(256):
        dev.set_o(dev.O7, i, dev.HIGH)
        time.sleep(0.005)
    for i in reversed(range(256)):
        dev.set_o(dev.O7, i, dev.HIGH)
        time.sleep(0.005)
