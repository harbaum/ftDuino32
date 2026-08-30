# driver_detect.py

import sys
if "ftduino32.io.output" in sys.modules:
        del sys.modules["ftduino32.io.output"]

import ftduino32.io.output

dev = ftduino32.io.output.Output(True)
dev.status()
