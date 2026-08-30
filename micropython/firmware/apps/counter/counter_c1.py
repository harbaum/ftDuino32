from machine import Pin, Counter

counter = Counter(0, Pin(26), filter_ns=10000)

c = None
while True:
    v = counter.value()
    if c != v:
        print("C", v)
        c = v