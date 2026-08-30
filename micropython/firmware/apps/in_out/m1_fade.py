# m1_fade.py

# fades motor output m1 and does some port mapping beforehand to trigger PWM
# allocation especially on the tle94108

import sys
if "ftduino32.io.output" in sys.modules:
        del sys.modules["ftduino32.io.output"]

import ftduino32.io.output
import time

# open the generic output driver. This will automatically
# select the matching driver for the two supported driver chips
dev = ftduino32.io.output.Output(False)
dev.status()

dev.set_o(dev.O1, 50, dev.HIGH)
dev.set_o(dev.O2, 40, dev.HIGH)
dev.set_o(dev.O1, 0, dev.HIGH)  # this should free one pwm
dev.set_m(dev.M1, 20, dev.CW)   # this should reuse the pwm on port 2 for port 1
dev.set_o(dev.O1, 0, dev.HIGH)  # this should disable O2 as well

# and fade M1 up and down and forth and back
while True:
    for i in range(256):
        dev.set_m(dev.M1, i, dev.CW)
        time.sleep(0.005)
    for i in reversed(range(256)):
        dev.set_m(dev.M1, i, dev.CW)
        time.sleep(0.005)
    for i in range(256):
        dev.set_m(dev.M1, i, dev.CCW)
        time.sleep(0.005)
    for i in reversed(range(256)):
        dev.set_m(dev.M1, i, dev.CCW)
        time.sleep(0.005)
