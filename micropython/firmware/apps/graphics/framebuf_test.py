from ftduino32.display.st7735_fb import TFT
from machine import SPI

import time

tft = TFT()

tft.fill(tft.BLUE)
tft.text('MicroPython!', 1, 1, tft.BLACK)
tft.text('MicroPython!', 0, 0, tft.WHITE)
tft.hline(0, 10, 97, tft.YELLOW)
tft.hline(0, 12, 97, tft.YELLOW)

# benchmark screen copy
t = time.ticks_us()
for i in range(100):
    tft.show()
t = time.ticks_us() - t
print("Time per frame:", t//100, "us")
print("FPS:", (1000000*100)//t)
