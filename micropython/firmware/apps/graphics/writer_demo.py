# writer_demo.py Demo pogram for rendering arbitrary fonts to an SSD1306 OLED display.
# Illustrates a minimal example. Requires ssd1306_setup.py which contains
# wiring details.

# The MIT License (MIT)
#
# Copyright (c) 2018 Peter Hinch
# Modified for ftDuino32 2022 Till Harbaum 
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.


# https://learn.adafruit.com/monochrome-oled-breakouts/wiring-128x32-spi-oled-display
# https://www.proto-pic.co.uk/monochrome-128x32-oled-graphic-display.html

# V0.3 13th Aug 2018

from ftduino32.display.st7735_fb import TFT
from ftduino32.display.writer import Writer
import framebuf

# Font
from ftduino32.display.fonts import freesans20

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

def test():
    ssd = PaletteTFT()

    rhs = ssd.width -1
    ssd.line(rhs - 20, 0, rhs, 20, ssd.GREEN)
    square_side = 10
    ssd.fill_rect(rhs - square_side, 0, square_side, square_side, ssd.GREEN)

    wri = Writer(ssd, freesans20, ssd.YELLOW, ssd.BLUE)
    Writer.set_textpos(ssd, 0, 0)  # verbose = False to suppress console output
    wri.printstring('ftDuino\n')
    wri.printstring('12 Aug 2018\n')
    wri.printstring('10.30am')
    ssd.show()

test()