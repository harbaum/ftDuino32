import time

from lib.controller import *
from lib.nase import *


nase = None


def dododo():
    global nase
    nase = 42


print(machwas(42))
dododo()
for count in range(10):
    TXT_M_O2_led.set_brightness(int(512))
    time.sleep(0.2)
    TXT_M_O2_led.set_brightness(int(0))
    time.sleep(0.2)
