from ftduino32.display.st7735_fb import TFT
import math
import os

tft = TFT()

#frame parameters
width = 160
height = 80

x = -0.65
y = 0
xRange = 4.4   # 3.4

precision = 500

yRange = height * xRange / width
minX = x - xRange / 2
maxX = x + xRange / 2
minY = y - yRange / 2
maxY = y + yRange / 2

@micropython.native
def hsv_to_rgb(h, s, v):
    if s == 0.0: return (v, v, v)
    i = int(h*6.) # XXX assume int() truncates!
    f = (h*6.)-i; p,q,t = v*(1.-s), v*(1.-s*f), v*(1.-s*(1.-f)); i%=6
    if i == 0: return (v, t, p)
    if i == 1: return (q, v, p)
    if i == 2: return (p, v, t)
    if i == 3: return (p, q, v)
    if i == 4: return (t, p, v)
    if i == 5: return (v, p, q)

def logColor(distance, base, const, scale):
    color = -1 * math.log(distance, base)
    rgb = colorsys.hsv_to_rgb(const + scale * color,0.8,0.9)
    return tuple(round(i * 255) for i in rgb)

@micropython.native
def powerColor(distance, exp, const, scale):
    color = distance**exp
    rgb = hsv_to_rgb(const + scale * color,1 - 0.6 * color,0.9)   
    return tuple(round(i * 255) for i in rgb)

@micropython.native
def mandelbrot():
    for row in range(height):
        for col in range(width):
            x = minX + col * xRange / width
            y = maxY - row * yRange / height
            oldX = x
            oldY = y
            for i in range(precision + 1):
                a = x*x - y*y      # real component of z^2
                b = 2 * x * y      # imaginary component of z^2
                x = a + oldX       # real component of new z
                y = b + oldY       # imaginary component of new z
                if x*x + y*y > 4:
                    break

            if i < precision:
                distance = (i + 1) / (precision + 1)
                # print("D", distance)
                rgb = powerColor(distance, 0.2, 0.27, 5.0)

                tft.pixel(col, row, TFT.rgb(rgb[0], rgb[1], rgb[2]))

        tft.show()

mandelbrot()