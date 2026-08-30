# pixy/lamp_blink.py

# force re-import of module to ease modeule development
import sys
if "pixy2" in sys.modules:
    del sys.modules["pixy2"]

import time
from pixy2 import Pixy2

pixy2 = Pixy2()
print(pixy2.get_version())

for i in range(5):
    # switch pixy lamp on
    pixy2.set_lamp(1, 0)
    
    time.sleep(0.5)
   
    # switch pixy lamp off
    pixy2.set_lamp(0, 1)

    time.sleep(0.5)

pixy2.set_lamp(0, 0)
