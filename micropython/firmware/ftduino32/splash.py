# ftDuino32 logo
# waits for a key press and then loads menu.py

from ftduino32.display.st7735_fb import TFT
from machine import Pin
import time

# writer font handling
from ftduino32.display.writer import Writer
from ftduino32.display.fonts import freesans20
import framebuf

from ftduino32.wifi import Wifi

class Splash():
    def __init__(self):
        self.state = 0
        self.last_status = None
        self.tft = Splash.PaletteTFT()
        self.wri = Writer(self.tft, freesans20, self.tft.WHITE, self.tft.BLACK, False)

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
            self.palette = Splash.Palette()

    # map color index to pattern: __/--\
    def pat(self, i):
        i &= 255
        if i < 85:  return 0
        if i < 128: return 255*(i-85)//43
        if i < 212: return 255
        return 255 - 255*(i-212)//43

    def rainbow(self, pos):
        # convert a value from 0..255 into a color of the raimbow
        return TFT.rgb(self.pat(pos+170), self.pat(pos+85), self.pat(pos))

    def border_point(self, i):
        if i < 64:     return (160*i//64, 0)
        elif i < 128:  return (159, 80*(i-64)//64)
        elif i < 192:  return (159-160*(i-128)//64, 79)
        return (0, 79-80*(i-192)//64)

    def logo(self):
        for i in range(0, 256, 3):
            p1 = self.border_point(i)
            p2 = self.border_point((i+64)%256)
            self.tft.line(p1[0], p1[1], p2[0], p2[1], self.rainbow(self.state+i))
    
        self.tft.show()
        self.state += 2

        return not self.btn.value()    # interrupt a wifi busy wait by button

    def status(self, msg):
        if self.last_status:
            self.tft.fill_rect(self.last_status, 44, 160-2*self.last_status, 8, self.tft.BLACK)

        self.last_status = 80-4*len(msg)
        self.tft.text(msg, self.last_status, 44, self.tft.WHITE)  
        self.tft.show()

    def run(self):
        Pin(2, Pin.OUT).off()  # led off
        self.btn = Pin(0, Pin.IN, Pin.PULL_UP)

        self.logo()  # initial logo

        self.ws = Wifi(self.status, self.logo)

        # if no wifi setup is present, then just display
        # a big "ftDuino32" text in the logos center
        Writer.set_textpos(self.tft, 24 if self.ws.has_config() else 30, 40)
        self.wri.printstring('ftDuino32')
        self.tft.show()

        if self.ws.has_config():
            s = self.ws.setup()
            if s == None: return
            if not s: self.status( "WiFi fail" )

        while True:
            if not self.btn.value():
                return
    
            self.logo()

s = Splash()
s.run()
    