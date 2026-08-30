from machine import Pin, Counter
from esp32 import PCNT

def handler(x):
    print("Handler!", x)

counter = PCNT(0, pin=Pin(26), rising=PCNT.INCREMENT, minimum=-32, maximum=32)
counter.irq(trigger=PCNT.IRQ_MINIMUM | PCNT.IRQ_MAXIMUM, handler=handler)
counter.start()                                             # start counter

c = None
while True:
    v = counter.value()
    if c != v:
        print("C", v)
        c = v