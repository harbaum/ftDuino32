# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
# SPDX-License-Identifier: MIT

# Simple test of primitive drawing with ILI9341 TFT display.
# This is made to work with ESP8266 MicroPython and the TFT FeatherWing, but
# adjust the SPI and display initialization at the start to change boards.
# Author: Tony DiCola
# License: MIT License (https://opensource.org/licenses/MIT)

# Adopted to ftDuino32 by Till Harbaum

import time
from ftduino32.display import gfx
from ftduino32.display.st7735_fb import TFT
import machine

# Setup display
display=TFT()

# Initialize the GFX library, giving it the display pixel function as its pixel
# drawing primitive command.  The hline and vline parameters specify optional
# optimized horizontal and vertical line drawing functions.  You can remove these
# to see how much slower the filled shape functions perform!
graphics = gfx.GFX(160, 80, display.pixel, hline=display.hline, vline=display.vline)

# Now loop forever drawing different primitives.
while True:
    # Clear screen and draw a red line.
    display.fill(0)
    graphics.line(0, 0, 159, 79, TFT.rgb(255, 0, 0))
    display.show()
    time.sleep(2)
    # Clear screen and draw a green rectangle.
    display.fill(0)
    graphics.rect(0, 0, 80, 40, TFT.rgb(0, 255, 0))
    display.show()
    time.sleep(2)
    # Clear screen and draw a filled green rectangle.
    display.fill(0)
    graphics.fill_rect(0, 0, 80, 40, TFT.rgb(0, 255, 0))
    display.show()
    time.sleep(2)
    # Clear screen and draw a blue circle.
    display.fill(0)
    graphics.circle(80, 40, 30, TFT.rgb(0, 0, 255))
    display.show()
    time.sleep(2)
    # Clear screen and draw a filled blue circle.
    display.fill(0)
    graphics.fill_circle(80, 40, 30, TFT.rgb(0, 0, 255))
    display.show()
    time.sleep(2)
    # Clear screen and draw a pink triangle.
    display.fill(0)
    graphics.triangle(80, 10, 120, 40, 40, 80, TFT.rgb(255, 0, 255))
    display.show()
    time.sleep(2)
    # Clear screen and draw a filled pink triangle.
    display.fill(0)
    graphics.fill_triangle(80, 10, 120, 40, 40, 80, TFT.rgb(255, 0, 255))
    display.show()
    time.sleep(2)
