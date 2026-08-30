from ftduino32.display.st7735_fb import TFT
import random
import gc

tft = TFT()

def draw( x0, y0, x1, y1, x2, y2, c):
    # sort points top to bottom
    if y0 > y1: x0,y0, x1,y1 = x1,y1, x0,y0
    if y1 > y2: x1,y1, x2,y2 = x2,y2, x1,y1
    if y0 > y1: x0,y0, x1,y1 = x1,y1, x0,y0

    # prepare bresenham walk over the long vertical side
    xl = x0
    dxl = abs(x2 - x0)
    dyl = y2 - y0
    errl = dyl / 2
    stepl = 1 if x0 < x2 else -1

    # prepare bresenham walk over the upper short vertical side
    xs = x0
    dxs = abs(x1 - x0)
    dys = y1 - y0
    errs = dys / 2
    steps = 1 if x0 < x1 else -1

    # top half of top flat triangle will not be processed at all,
    # so simply advance xs to the right position
    if y0 == y1: xs = x1
    
    # walk top short side, last line not included as it
    # will be part of bottom short side
    for y in range(y0, y1):
        if xs < xl: tft.hline(xs, y, xl-xs+1, c)
        else:       tft.hline(xl, y, xs-xl+1, c)

        errs -= dxs
        while errs < 0:
            errs += dys
            xs += steps

        if dyl:
            errl -= dxl
            while errl < 0:
                errl += dyl
                xl += stepl

    # prepare bresenham walk over the lower short vertical side
    dxs = abs(x2 - x1)
    dys = y2 - y1 + 1
    errs = dys / 2
    steps = 1 if x1 < x2 else -1

    # walk bottom short side
    for y in range(y1, y2+1):
        if xs < xl: tft.hline(xs, y, xl-xs+1, c)
        else:       tft.hline(xl, y, xs-xl+1, c)

        errs -= dxs
        while errs < 0:
            errs += dys
            xs += steps

        if dyl:
            errl -= dxl
            while errl < 0:
                errl += dyl
                xl += stepl

while True:
    color = TFT.rgb( random.randrange(255), random.randrange(255), random.randrange(255))
    x0, y0 = random.randrange(0, 160), random.randrange(0, 80)
    x1, y1 = random.randrange(0, 160), random.randrange(0, 80)
    x2, y2 = random.randrange(0, 160), random.randrange(0, 80)

    draw( x0,y0, x1,y1, x2,y2, color )
    tft.show()

    # gc.collect()
