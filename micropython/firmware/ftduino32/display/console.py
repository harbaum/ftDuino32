#
# console.py - redirect console output to display
#

from ftduino32.display.st7735_fb import TFT
from ftduino32.display.font import Font
import framebuf
import uos
from uio import IOBase

# font needs framebuffer to have a palette
class PaletteTFT(TFT):
    class Palette(framebuf.FrameBuffer):
        def __init__(self):
            buf = bytearray(4)  # OK for <= 16 bit color
            super().__init__(buf, 2, 1, framebuf.RGB565)
        
        def fg(self, color):  # Set foreground color
            self.pixel(1, 0, color)

        def bg(self, color):
            self.pixel(0, 0, color)

    def on_new_client(self):
        self.graphics_client = True

    def __init__(self):
        super().__init__()
        self.palette = PaletteTFT.Palette()

        # request to be notified of further displays being
        # opened as that means that the app has decided to
        # control the display itself (e.g. drawing graphics)
        # 
        # stop doing text output in that case
        self.graphics_client = False
        self.client_connected(self.on_new_client)

class ConsoleWrapper(IOBase):
    def __init__(self):
        # initialize the display
        self.tft = PaletteTFT()
        self.font = Font(self.tft, "font_16x8.fnt")

        self.tft.fill(self.tft.BLACK)
        self.font.color(self.tft.WHITE, self.tft.BLACK)
        self.font.cursor(0,0)

        self.tft.show()

    def write(self, data):
        # if app has opened its own connection to the 
        # display, then stop console
        if self.tft.graphics_client:
            uos.dupterm(None)
        else:
            self.font.print(data)
            self.tft.show()

uos.dupterm(ConsoleWrapper())

def done():
    uos.dupterm(None)