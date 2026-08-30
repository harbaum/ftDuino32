from ftduino32.display.st7735_fb import TFT
import gifdec

tft = TFT()

def map(c):
    return TFT.rgb(c[0], c[1], c[2])

def pix(x, y, c):
    tft.pixel(x, y, c)

import time

start = time.ticks_ms()
gifdec.decode("robby.gif", map, pix)
print("TIME", time.ticks_ms()-start)
tft.show()
