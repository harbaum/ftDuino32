# ntp_clock.py

from ftduino32.display.st7735_fb import TFT
from ftduino32.display.font import Font
import framebuf

import machine, time, ntptime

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

# from
# https://forum.micropython.org/viewtopic.php?f=16&t=3675&sid=f576e4417037a530dfd9569fa9d774e9&start=10#p46051
def getntptime():
    now  = ntptime.time()
    year = time.localtime(now)[0]       # get current year
    HHMarch   = time.mktime((year,3 ,(31-(int(5*year/4+4))%7),1,0,0,0,0,0)) # Time of March change to CEST
    HHOctober = time.mktime((year,10,(31-(int(5*year/4+1))%7),1,0,0,0,0,0)) # Time of October change to CET
    if now < HHMarch :               # we are before last sunday of march
        adjust = 3600 # CET:  UTC+1H
    elif now < HHOctober :           # we are before last sunday of october
        adjust = 7200 # CEST: UTC+2H
    else:                            # we are after last sunday of october
        adjust = 3600 # CET:  UTC+1H

    tm = time.gmtime(now + adjust)
    machine.RTC().datetime((tm[0], tm[1], tm[2], tm[6] + 1, tm[3], tm[4], tm[5], 0))

getntptime()

tft = PaletteTFT()
font = Font(tft, "font_16x8.fnt")
font.color(tft.WHITE)

def nstr(i):
    return ("0"+str(i))[-2:]

while True:
    tft.fill(tft.BLACK)

    t = time.localtime(time.time())

    tstr = str(t[3]) + ":" + nstr(t[4]) + ":" + nstr(t[5])
    font.cursor((160-8*len(tstr))//2, 40-16)
    font.print(tstr)

    tstr = str(t[2]) + "." + str(t[1]) + "." + str(t[0])
    font.cursor((160-8*len(tstr))//2, 40)
    font.print(tstr)

    tft.show()

    time.sleep(0.5)