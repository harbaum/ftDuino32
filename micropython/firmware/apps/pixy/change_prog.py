# pixy/change_prog.py

# force re-import of module to ease modeule development
import sys
if "pixy2" in sys.modules:
    del sys.modules["pixy2"]

import time
from pixy2 import Pixy2

pixy2 = Pixy2()
pixy2.change_prog("nase")