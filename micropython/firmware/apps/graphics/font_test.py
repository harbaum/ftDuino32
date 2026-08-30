from ftduino32.display.st7735_fb import TFT
from ftduino32.display.font import Font
import framebuf, gc, math

str_in = "Hello World! This is a scrolling 8*16 Atari ST font under MicroPythons framebuffer ..." + ' '*20

# font needs framebuffer to have a palette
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

# map color index to pattern: __/--\
def pat(i):
    i &= 255
    if i < 85:  return 0
    if i < 128: return 255*(i-85)//43
    if i < 212: return 255
    return 255 - 255*(i-212)//43

def rainbow(pos):
    # convert a value from 0..255 into a color of the raimbow
    return TFT.rgb(pat(pos+170), pat(pos+85), pat(pos))

strlen = len(str_in)

str = memoryview(str_in + str_in[:20])

colors = []
for i in range(256):
    colors.append(rainbow(i))

# print a sine shaped string 'str' at position x/y with the first
# character of the string being o and the starting color being c
def fprint(x, y, o, c, str):
    for chr in str:
        if c != None: 
            # c is the index of the character in the string
            # map c onto string len
            color = (strlen//32 * 256 * c // strlen) % 256
            font.color(colors[color])
            c += 1

        offset = (8 * math.pi * o / strlen)
        font.cursor(x, y+10+int(10*math.sin(offset)))
        font.print_chr(chr)
        x += 8
        o += 1

# print a string with shadow
def print_shadow(x, y, o, fc, str):
    xs = -(x%8)

    tft.fill_rect(0, y, 160, 18+20, TFT.rgb(224,224,224))

    font.color(tft.BLACK)
    fprint(xs+2, y+2, o, None, str)

    font.color(tft.YELLOW)
    fprint(xs, y, o, fc, str)

tft = PaletteTFT()
font = Font(tft, "font_16x8.fnt")

tft.fill(tft.BLUE)
tft.text('MicroPython!', 32+1, 11, tft.BLACK)
tft.text('MicroPython!', 32+0, 10, tft.WHITE)
tft.hline(30, 20, 97, tft.YELLOW)
tft.hline(30, 22, 97, tft.YELLOW)

x = 0
o = 0
while True:   
    print_shadow(x, 30, x//8+3*o, int(x//8-o), str[x//8:x//8+21])
    tft.show()
    x += 1
    o += 0.2

    if x > 8*(len(str)-20):
        x = 0
