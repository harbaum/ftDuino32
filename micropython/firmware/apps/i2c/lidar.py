# lidar.py

import time
from machine import Pin, I2C
from ftduino32.i2c.VL53L0X import VL53L0X

from ftduino32.display.st7735_fb import TFT
from ftduino32.display.font import Font
import framebuf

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
tstr = "Distance"
font.cursor((160-8*len(tstr))//2, 20)
font.print(tstr)

i2c=I2C(0, freq=400000)

tof = VL53L0X(i2c)
tof.set_Vcsel_pulse_period(tof.vcsel_period_type[0], 18)
tof.set_Vcsel_pulse_period(tof.vcsel_period_type[1], 14)

while True:
    # convert from fahrenheit to celsius

    tof.start()
    tof.read()
    dist = tof.read()
    tof.stop()

    tstr = "{:.1f} cm".format(dist/10)
    font.cursor((160-8*len(tstr))//2, 44)
    tft.fill_rect(0, 44, 160, 16, tft.BLACK)
    font.print(tstr)

    tft.show()

    time.sleep(0.1)
