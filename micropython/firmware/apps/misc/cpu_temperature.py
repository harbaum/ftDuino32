# cpu_temperature.py

from ftduino32.display.st7735_fb import TFT
from ftduino32.display.font import Font
import framebuf

import time
import esp32

# writer needs framebuffer to have a palette
class Palette(framebuf.FrameBuffer):
    def __init__(self):
        buf = bytearray(4)  # OK for <= 16 bit color
        super().__init__(buf, 2, 1, framebuf.RGB565)
    
    def fg(self, color):  # Set foreground color
        self.pixel(1, 0, color)

    def bg(self, color):
        self.pixel(0, 0, color)

class PaletteTFT(TFT):
    def __init__(self):
        super().__init__()
        self.palette = Palette()

tft = PaletteTFT()
font = Font(tft, "font_16x8.fnt")
font.color(tft.WHITE)

tft.fill(tft.BLACK)
tstr = "CPU Temperature"
font.cursor((160-8*len(tstr))//2, 20)
font.print(tstr)

while True:
    # convert from fahrenheit to celsius
    temp = (esp32.raw_temperature() - 32)/1.8

    tstr = "{:.2f} \xf8C".format(temp)
    font.cursor((160-8*len(tstr))//2, 44)
    tft.fill_rect(0, 44, 160, 16, tft.BLACK)
    font.print(tstr)

    tft.show()

    time.sleep(0.1)