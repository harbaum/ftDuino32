import machine
from ftduino32.display.st7735_fb import TFT

# check if the device woke from a deep sleep
if machine.reset_cause() == machine.DEEPSLEEP_RESET:
    print('woke from a deep sleep')

# shut down peripherals
TFT().off()                     # actually backlight led is still on ...
machine.Pin(33, mode=machine.Pin.OUT, value=0)  # disable output driver

# put the device to sleep for 10 seconds
machine.deepsleep(10000)