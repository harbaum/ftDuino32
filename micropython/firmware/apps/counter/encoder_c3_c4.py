from machine import Encoder, Pin

encoder = Encoder(0, Pin(34), Pin(35), filter_ns=10000)

e = None
while True:
    v = encoder.value()
    if e != v:
        print("E", v)
        e = v