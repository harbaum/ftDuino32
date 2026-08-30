# Complete project details at https://RandomNerdTutorials.com

from machine import I2C
from ftduino32.display import ssd1306
from time import sleep, ticks_ms

# ftDuino32 display seems to work up to 1MHz, rsulting in ~ 120 Hz
try:
    oled = ssd1306.SSD1306_I2C(128, 64, I2C(0, freq=1000000))
except:
    print("No I2C OLED display detected")
    oled = None

if oled:
    oled.text('Hello, World 1!', 0, 0)
    oled.text('Hello, World 2!', 0, 8)  
    oled.text('Hello, World 3!', 0, 16) 
    oled.text('Hello, World 4!', 0, 24)      
    oled.text('Hello, World 5!', 0, 32)      
    oled.text('Hello, World 6!', 0, 40)      
    oled.text('Hello, World 7!', 0, 48)      
    oled.show()

    # try to calculate FPS
    start = ticks_ms()
    for i in range(10):
        oled.show()
    print("FPS", 10000/(ticks_ms()-start))


    i = 0
    while True:
        i = i + 1
        text = "Counter: " + str(i)
        oled.fill_rect(0,56,128,8,0)
        oled.text(text, 0, 56)
        oled.show()
