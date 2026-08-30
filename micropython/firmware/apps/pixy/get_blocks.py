# pixy/get_blocks.py

# before using this app you need to setup a few signatures in pixymon, so
# the pixy starts detecting blocks with that color

# https://www.ev3dev.org/docs/tutorials/using-pixy-camera/

import time
from pixy2 import Pixy2

pixy2 = Pixy2()
print(pixy2.get_version())

for i in range(20):
    blocks = pixy2.get_blocks(1,5)
    print("Blocks:", blocks)
    
    time.sleep(1)