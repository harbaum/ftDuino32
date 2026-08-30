# output.py - generic ftDuino32 output class
#
# automatically uses the matching driver for the installed chip
#
from machine import Pin

# force refresh of modules
import sys
for m in [ "ftduino32.io.tle94108", "ftduino32.io.drv8908" ]:
    if m in sys.modules:
        del sys.modules[m]

import ftduino32.io.tle94108
import ftduino32.io.drv8908

class Output():
    # constants may need translation when forwarded to
    # chip drivers
    O1 = 0
    O2 = 1
    O3 = 2
    O4 = 3
    O5 = 4
    O6 = 5
    O7 = 6
    O8 = 7

    OFF  = 0
    LOW  = 1
    HIGH = 2
    # behaviour of 3 is undefined

    M1 = 0
    M2 = 1
    M3 = 2
    M4 = 3
   
    OPEN = 0   # OFF will also work
    BRAKE = 1
    CW = 2
    CCW = 3

    def __init__(self, debug=False):
        # Enable chip (both use the same pins)
        Pin(33, mode=Pin.OUT, value=1)

        # test for TLE94108
        self.dev = ftduino32.io.tle94108.TLE94108() 
        if self.dev.open(debug=debug):
            if debug: print("TLE OK")
        else:
            if debug: print("TLE FAILED")

            # test for DRV8908
            self.dev = ftduino32.io.drv8908.DRV8908() 
            if self.dev.open(debug=debug):
                if debug: print("DRV OK")
            else:
                if debug: print("DRV FAILED")
                self.dev = None

    def deinit(self):
        Pin(33, mode=Pin.OUT, value=0)

    def status(self):
        if self.dev: self.dev.print_status()
        else:        print("No driver chip detected")

    def reset(self):
        self.dev.reset()

    def set_o(self, port, value, mode):
        self.dev.set_o(port, value, mode)

    def set_m(self, motor, value, mode):
        self.dev.set_m(motor, value, mode)
