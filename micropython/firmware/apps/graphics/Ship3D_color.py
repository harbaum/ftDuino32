from ftduino32.display.st7735_fb import TFT
import framebuf
import math
import time
import gc

tft = TFT()

# taken from shipdata.c/h
# x, y, z
cobra3a_point = (
    (  32,    0,   76 ), ( -32,    0,   76 ), # 0-1
    (   0,   26,   24 ), (-120,   -3,   -8 ), # 1-3
    ( 120,   -3,   -8 ), ( -88,   16,  -40 ), # 4-5
    (  88,   16,  -40 ), ( 127,   -8,  -40 ), # 6-7
    (-127,   -8,  -40 ), (   0,   26,  -40 ), # 8-9
    ( -32,  -24,  -40 ), (  32,  -24,  -40 ), # 10-11
    ( -36,    8,  -40 ), (  -8,   12,  -40 ), # 12-13
    (   8,   12,  -40 ), (  36,    8,  -40 ), # 14-15
    (  36,  -12,  -40 ), (   8,  -16,  -40 ), # 16-17
    (  -8,  -16,  -40 ), ( -36,  -12,  -40 ), # 18-19
    (   0,    0,   76 ), (   0,    0,   90 ), # 20-21
    ( -80,   -6,  -40 ), ( -80,    6,  -40 ), # 22-23
    ( -88,    0,  -40 ), (  80,    6,  -40 ), # 24-25
    (  88,    0,  -40 ), (  80,   -6,  -40 )  # 26-27
)

#  faces (one or two), start_point, end_point
cobra3a_line = (
    ((11,  0),  0,  1), # 0
    ((12,  4),  0,  4), # 1
    ((10,  3),  1,  3), # 2
    ((10,  7),  3,  8), # 3
    ((12,  8),  4,  7), # 4
    (( 9,  8),  6,  7), # 5
    (( 9,  6),  6,  9), # 6
    (( 9,  5),  5,  9), # 7
    (( 9,  7),  5,  8), # 8
    (( 5,  1),  2,  5), # 9
    (( 6,  2),  2,  6), # 10
    (( 7,  3),  3,  5), # 11
    (( 8,  4),  4,  6), # 12
    (( 1,  0),  1,  2), # 13
    (( 2,  0),  0,  2), # 14
    ((10,  9),  8, 10), # 15
    ((11,  9), 10, 11), # 16
    ((12,  9),  7, 11), # 17
    ((11, 10),  1, 10), # 18
    ((12, 11),  0, 11), # 19
    (( 3,  1),  1,  5), # 20
    (( 4,  2),  0,  6), # 21
    ((11,  0), 20, 21), # 22   # front laser, rendered with face #0 and face #11
    (( 6,  5),  2,  9), # 31

    # engine lines are only used for single engine faces since
    # they aren't hull faces. Instead engine faces must be drawn last

    # engine #0
    (( 13,), 12, 13), # 23
    (( 13,), 13, 18), # 29
    (( 13,), 18, 19), # 24
    (( 13,), 19, 12), # 30

    # engine #1
    (( 14,), 14, 15), # 25
    (( 14,), 15, 16), # 27
    (( 14,), 16, 17), # 26
    (( 14,), 17, 14), # 28

    # engine #2
    (( 15,), 22, 23), # 34
    (( 15,), 23, 24), # 33
    (( 15,), 24, 22), # 32

    # engine #3
    (( 16,), 25, 26), # 35
    (( 16,), 26, 27), # 36
    (( 16,), 27, 25) # 37
)

# check for faces being used by points
p = [ None ] * len(cobra3a_point)
for h in range(len(p)): p[h] = []

for l in cobra3a_line:
    for f in l[0]:
        for c in range(1,3):
            if f not in p[l[c]]: p[l[c]].append(f)

# create updated point table incl. face references, so we only 
# project points which are part of a currently visible face
new_point = [ ]
for i in range(len(cobra3a_point)):
    c = cobra3a_point[i]
    new_point.append( ( c[0], c[1], c[2], tuple(p[i]) ) )

cobra3a_point = tuple(new_point)

TD_COL_GREY_1 = TFT.rgb(170, 170, 170)
TD_COL_GREY_2 = TFT.rgb(136, 136, 136)
TD_COL_GREY_3 = TFT.rgb(119, 119, 119)

TD_COL_BLUE_1 = TFT.rgb(51, 102, 255) # MK_COLOR(0x4b)
TD_COL_BLUE_2 = TFT.rgb(54, 0, 255) # MK_COLOR(0x4d)
TD_COL_BLUE_3 = TFT.rgb(0, 0, 204) # MK_COLOR(0x65)

TD_COL_ENGINE = 0
TD_COL_DARK_RED = TFT.rgb(204, 0, 0) # MK_COLOR(0x8f)

# x, y, z
cobra3a_face_normal = (
    (  0,   62,   31, TD_COL_GREY_2), # 0
    (-18,   55,   16, TD_COL_BLUE_1), # 1
    ( 18,   55,   16, TD_COL_BLUE_1), # 2
    (-16,   52,   14, TD_COL_BLUE_3), # 3
    ( 16,   52,   14, TD_COL_BLUE_3), # 4
    
    (-14,   47,    0, TD_COL_GREY_1), # 5
    ( 14,   47,    0, TD_COL_GREY_1), # 6
    
    (-61,  102,    0, TD_COL_BLUE_2), # 7
    ( 61,  102,    0, TD_COL_BLUE_2), # 8
    
    (  0,    0,  -80, TD_COL_BLUE_2), # 9
    
    ( -7,  -42,    9, TD_COL_GREY_3), # 10
    (  0,  -30,    6, TD_COL_DARK_RED), # 11
    (  7,  -42,    9, TD_COL_GREY_3), # 12
    
    (  0,    0,  -80, TD_COL_ENGINE), # 13, engine #0
    (  0,    0,  -80, TD_COL_ENGINE), # 14, engine #1
    (  0,    0,  -80, TD_COL_DARK_RED ), # 15, engine #2
    (  0,    0,  -80, TD_COL_DARK_RED ), # 16, engine #3
)

engine_col = (
    TFT.rgb(255, 0, 51), TFT.rgb(204, 0,  0),
    TFT.rgb(153, 0,  0), TFT.rgb(102, 0,  0),
    TFT.rgb(153, 0,  0), TFT.rgb(204, 0,  0)
)

# collect all coordinates of each face
faces = [ ]
for i in range(len(cobra3a_face_normal)):
#    print("Face #"+str(i))
    lines = [ ]

    # iterate over all lines
    for l in cobra3a_line:
        # check if line is part of current face
        if i in l[0]:
            # append to list of lines
            lines.append( ( l[1], l[2] ) )

    polygon = [ lines[0][0], lines[0][1] ]
    single = [ ]
    # for all lines find the one connecting to it
    lines = lines[1:]
    while polygon[0] != polygon[-1]:
        # search other line that attaches to current one
        m0 = [x for x in lines if polygon[-1] == x[0] ]
        m1 = [x for x in lines if polygon[-1] == x[1] ]

        if len(m0) == 1:
            lines.remove(m0[0])
            polygon.append( m0[0][1] )
        elif len(m1) == 1:
            lines.remove(m1[0])
            polygon.append( m1[0][0] )
        else: raise ValueError("ERROR " + str(m0) + " " + str(m1))

    # drop last point from polygon as it's the same as the first
    polygon = polygon[:-1]
        
    # everything left in lines are (hopefully) single lines
        
    # append polygon data and line data to face
    faces.append( ( cobra3a_face_normal[i][0], cobra3a_face_normal[i][1],
                    cobra3a_face_normal[i][2], cobra3a_face_normal[i][3],
                    tuple(polygon), tuple(lines) ) )

cobra3a_face_normal = tuple(faces)        
    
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
            
# prepare global buffers for polygon draw routine
bresen_buffer = [ ]
for i in range(tft.height):
    bresen_buffer.append( [0,0] )

polygon = [ ]
for i in range(20):
    polygon.append( [0,0] )

edge_table = ( 0,0,0,1,1,1,2,2,2,3,3,3,4,4,4,5 )

# polygon routine taken from
# https://github.com/harbaum/palmos/blob/master/elite/src/threed.c#L216
def draw_polygon(edges, coo, color):
    edgenum = len(coo)

    # copy edges
    for i in range(edgenum):
        polygon[i][0] = edges[coo[i]][X]
        polygon[i][1] = edges[coo[i]][Y]

    # find lowest/highest y coordinate
    e1 = 0
    e2 = 0
    dx = polygon[0][Y];	# first y coordinate
    dy = dx
    for i in range(edgenum):
        if polygon[i][Y] < dx:
            e1 = i;
            dx = polygon[i][Y]

        if polygon[i][Y] > dy:
            e2 = i;
            dy = polygon[i][Y]

    # e1/e2 now contains number of edge with lowest/highest y coordinate

    # now do two times bresenham from e1 to e2
    to = e1
    y = polygon[e1][Y]

    frst = True
    while frst or to != e2:
        frst = False
        frm = to
       
        to = (edgenum - 1) if to == 0 else (to - 1)
        dy = polygon[to][Y] - polygon[frm][Y]
        if polygon[to][X] > polygon[frm][X]:
            add = 1
            dx = polygon[to][X] - polygon[frm][X]
        else:
            add = -1
            dx = polygon[frm][X] - polygon[to][X]

        m = dx / 2
        x = polygon[frm][X]

        while y < polygon[to][Y]:
            while m > dy:
                m -= dy
                x += add

            if y >= 0 and y < tft.height:
                bresen_buffer[y][0] = x
                
            y += 1
            m += dx

    to = e1
    y = polygon[e1][Y]

    frst = True
    while frst or to != e2:
        frst = False
        frm = to
        to = 0 if to == (edgenum - 1) else (to + 1)
        dy = polygon[to][Y] - polygon[frm][Y]
        if polygon[to][X] > polygon[frm][X]:
            add = 1
            dx = polygon[to][X] - polygon[frm][X]
        else:
            add = -1
            dx = polygon[frm][X] - polygon[to][X]

        m = dx / 2
        x = polygon[frm][X]

        while y < polygon[to][Y]:
            while m > dy:
                m -= dy
                x += add
                
            if y >= 0 and y < tft.height:
                bresen_buffer[y][1] = x

            y += 1
            m += dx

    e1 = polygon[e1][Y]
    if e1 < 0:           e1 = 0
    if e1 > tft.height:  e1 = tft.height

    e2 = polygon[e2][Y]
    if e2 < 0:           e2 = 0
    if e2 > tft.height:  e2 = tft.height

    if e2 <= e1: return

    while e1 < e2:
        p = bresen_buffer[e1]
        if p[0] > p[1]:
            tft.hline(p[1], e1, p[0]-p[1], color)
        else:
            tft.hline(p[0], e1, p[1]-p[0], color)
        e1 += 1

try:
    const(0)
except:
    def const(a):
        return a
                
VIEW_DIST = const(8)
SCALE = const(128)

X = const(0)
Y = const(1)
Z = const(2)

rot = ( 0, 0, 0 )
depth = 0

face_is_visible = [ None ] * len(cobra3a_data["faces"])
corners2d = [ None ] * len(cobra3a_data["points"])
r = [ 0,0,0 ]
rcos = [0,0,0]
rsin = [0,0,0]
engine_color = 0

# check how many faces are actually stored in the lines. The way
# faces are stored causes multiple faces with their "texture" to
# be stored as a single face. E.g. the rear side with the "engines"
faces = [ ]
for i in cobra3a_data["lines"]:
    pass    

while True:
    dist = 100*VIEW_DIST - 128*4*math.sin(depth);
    
    # precompute sin and cos
    for i in range(3):
        rsin[i] = math.sin(rot[i])
        rcos[i] = math.cos(rot[i])

    # check which faces are visible
    for i in range(len(cobra3a_data["faces"])):
        f = cobra3a_data["faces"][i]
        # rotate normal around Z axis
        x1 = f[X] * rcos[Z] - f[Y] * rsin[Z]
        y1 = f[X] * rsin[Z] + f[Y] * rcos[Z]     

        # around Y axis
        z1 = x1 * rsin[Y] + f[Z] * rcos[Y];   
    
        # around X axis and check if z is negative
        face_is_visible[i] = (y1 * rsin[X] + z1 * rcos[X]) < 0

    # process all corners of the ship
    for i in range(len(cobra3a_data["points"])):
        p = cobra3a_data["points"][i]
        # check if this point is part of any visible face
        vis = False
        for f in p[3]:
            if face_is_visible[f]:
                vis = True

        if vis:            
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
            corners2d[i] = ( int(160/2 + (SCALE * r[X]) / ((dist + r[Z])/2)),
                             int(tft.height/2 + (SCALE * r[Y]) / ((dist + r[Z])/2) ) )

    tft.fill(tft.BLACK)

    # draw all visible faces
    for i in range(len(cobra3a_data["faces"])):
        if face_is_visible[i]:
            color = cobra3a_data["faces"][i][3] if cobra3a_data["faces"][i][3] != 0 else engine_col[engine_color]
            draw_polygon(corners2d, cobra3a_data["faces"][i][4], color)

            # some faces conatain extra lines (e.g. the front laser)
            for l in cobra3a_data["faces"][i][5]:
                line(corners2d[l[0]][X], corners2d[l[0]][Y],
                     corners2d[l[1]][X], corners2d[l[1]][Y], 
                     tft.WHITE)

    engine_color += 1
    if engine_color == len(engine_col):
        engine_color = 0

    tft.show()

    # progress ships rotation
    rot = ( rot[X]+0.1, rot[Y] + 0.05, rot[Z] + 0.03)
    depth  += 0.05
