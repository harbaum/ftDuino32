from ftduino32.display.st7735_fb import TFT
import framebuf
import math
import time

tft = TFT()

# taken from shipdata.c/h
cobra3a_point = (
    (  32,    0,   76, 31, 15, 15, 15, 15), ( -32,    0,   76, 31, 15, 15, 15, 15),
    (   0,   26,   24, 31, 15, 15, 15, 15), (-120,   -3,   -8, 31,  7,  3, 10, 10),
    ( 120,   -3,   -8, 31,  8,  4, 12, 12), ( -88,   16,  -40, 31, 15, 15, 15, 15),
    (  88,   16,  -40, 31, 15, 15, 15, 15), ( 127,   -8,  -40, 31,  9,  8, 12, 12),
    (-127,   -8,  -40, 31,  9,  7, 10, 10), (   0,   26,  -40, 31,  6,  5,  9,  9),
    ( -32,  -24,  -40, 31, 10,  9, 11, 11), (  32,  -24,  -40, 31, 11,  9, 12, 12),
    ( -36,    8,  -40, 20,  9,  9,  9,  9), (  -8,   12,  -40, 20,  9,  9,  9,  9),
    (   8,   12,  -40, 20,  9,  9,  9,  9), (  36,    8,  -40, 20,  9,  9,  9,  9),
    (  36,  -12,  -40, 20,  9,  9,  9,  9), (   8,  -16,  -40, 20,  9,  9,  9,  9),
    (  -8,  -16,  -40, 20,  9,  9,  9,  9), ( -36,  -12,  -40, 20,  9,  9,  9,  9),
    (   0,    0,   76,  6, 11,  0, 11, 11), (   0,    0,   90, 31, 11,  0, 11, 11),
    ( -80,   -6,  -40,  8,  9,  9,  9,  9), ( -80,    6,  -40,  8,  9,  9,  9,  9),
    ( -88,    0,  -40,  6,  9,  9,  9,  9), (  80,    6,  -40,  8,  9,  9,  9,  9),
    (  88,    0,  -40,  6,  9,  9,  9,  9), (  80,   -6,  -40,  8,  9,  9,  9,  9)
)

cobra3a_line = (
    (31, 11,  0,  0,  1), (31, 12,  4,  0,  4), (31, 10,  3,  1,  3), (31, 10,  7,  3,  8),
    (31, 12,  8,  4,  7), (31,  9,  8,  6,  7), (31,  9,  6,  6,  9), (31,  9,  5,  5,  9),
    (31,  9,  7,  5,  8), (31,  5,  1,  2,  5), (31,  6,  2,  2,  6), (31,  7,  3,  3,  5),
    (31,  8,  4,  4,  6), (31,  1,  0,  1,  2), (31,  2,  0,  0,  2), (31, 10,  9,  8, 10),
    (31, 11,  9, 10, 11), (31, 12,  9,  7, 11), (31, 11, 10,  1, 10), (31, 12, 11,  0, 11),
    (29,  3,  1,  1,  5), (29,  4,  2,  0,  6), ( 6, 11,  0, 20, 21), (20,  9,  9, 12, 13),
    (20,  9,  9, 18, 19), (20,  9,  9, 14, 15), (20,  9,  9, 16, 17), (19,  9,  9, 15, 16),
    (17,  9,  9, 14, 17), (19,  9,  9, 13, 18), (19,  9,  9, 12, 19), (30,  6,  5,  2,  9),
    ( 6,  9,  9, 22, 24), ( 6,  9,  9, 23, 24), ( 8,  9,  9, 22, 23), ( 6,  9,  9, 25, 26),
    ( 6,  9,  9, 26, 27), ( 8,  9,  9, 25, 27)
)

cobra3a_face_normal = (
    (31,    0,   62,   31), (31,  -18,   55,   16), (31,   18,   55,   16), (31,  -16,   52,   14),
    (31,   16,   52,   14), (31,  -14,   47,    0), (31,   14,   47,    0), (31,  -61,  102,    0),
    (31,   61,  102,    0), (31,    0,    0,  -80), (31,   -7,  -42,    9), (31,    0,  -30,    6),
    (31,    7,  -42,    9)
)

cobra3a_data = {
    "name": "Cobra MkIII",
    "points": cobra3a_point,
    "lines": cobra3a_line,
    "faces": cobra3a_face_normal
}

def line(x0, y0, x1, y1, c):
    """Line drawing function.  Will draw a single pixel wide line starting at
        x0, y0 and ending at x1, y1."""
    steep = abs(y1 - y0) > abs(x1 - x0)
    if steep:
        x0, y0 = y0, x0
        x1, y1 = y1, x1
    if x0 > x1:
        x0, x1 = x1, x0
        y0, y1 = y1, y0
    dx = x1 - x0
    dy = abs(y1 - y0)
    err = dx // 2
    ystep = 0
    if y0 < y1:
        ystep = 1
    else:
        ystep = -1
    while x0 <= x1:
        if steep:
            tft.pixel(y0, x0, c)
        else:
            tft.pixel(x0, y0, c)
        err -= dy
        if err < 0:
            y0 += ystep
            err += dx
            
        x0 += 1
            
def triangle( x0, y0, x1, y1, x2, y2, c):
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
    # so simple advance xs to the right position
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

# TODO: use const
VIEW_DIST = const(8)
SCALE = const(128)

X = const(0)
Y = const(1)
Z = const(2)

rot = ( 0, 0, 0 )
depth = 0

while True:
    dist = 128*VIEW_DIST - 128*4*math.sin(depth);
    
    # precompute sin and cos
    rcos = []; rsin = []
    for i in range(3):    
        rsin.append(math.sin(rot[i]))
        rcos.append(math.cos(rot[i]))

    # check which faces are visible
    face_is_visible = [ ]
    for face in cobra3a_data["faces"]:
        # rotate normal around Z axis
        x1 = face[1] * rcos[Z] - face[2] * rsin[Z]
        y1 = face[1] * rsin[Z] + face[2] * rcos[Z]     

        # around Y axis
        z1 = x1 * rsin[Y] + face[3] * rcos[Y];   
    
        # around X axis and check if z is negative
        face_is_visible.append((y1 * rsin[X] + z1 * rcos[X]) < 0)

    # process all corners of the ship
    corners2d = []
    for p in cobra3a_data["points"]:
        # check if this point is part of any visible face
        if (((p[4] >= 13) or face_is_visible[p[4]]) or
            ((p[5] >= 13) or face_is_visible[p[5]]) or
            ((p[6] >= 13) or face_is_visible[p[6]]) or
            ((p[7] >= 13) or face_is_visible[p[7]])):
            r = [ 0,0,0 ]
            
            # around Z axis
            x1   = p[X] * rcos[Z] - p[Y] * rsin[Z]
            y1   = p[X] * rsin[Z] + p[Y] * rcos[Z]      

            # around Y axis
            z1   =   x1 * rsin[Y] + p[Z] * rcos[Y]   
            r[X] =   x1 * rcos[Y] - p[Z] * rsin[Y]   
    
            # around X axis
            r[Y] =   y1 * rcos[X] -   z1 * rsin[X]
            r[Z] =   y1 * rsin[X] +   z1 * rcos[X]

            # project TODO: use w/h from tft
            corners2d.append( ( int(160/2 + (SCALE * r[X]) / ((dist + r[Z])/2)),
                                int(80/2 + (SCALE * r[Y]) / ((dist + r[Z])/2) ) ) )
        else:
            corners2d.append( None )

    # draw all lines
    tft.fill(tft.BLACK)
    
    for i in range(len(cobra3a_data["lines"])):
        l = cobra3a_data["lines"][i]
        if face_is_visible[l[1]] or face_is_visible[l[2]]:
            line(corners2d[l[3]][X], corners2d[l[3]][Y],
                 corners2d[l[4]][X], corners2d[l[4]][Y], 
                 tft.WHITE)

    tft.show()

    rot = ( rot[X]+0.1, rot[Y] + 0.05, rot[Z] + 0.03)
    depth  += 0.05

#    time.sleep(0.1)
