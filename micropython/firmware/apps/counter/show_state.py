import machine, time

c = [ 26, 25, 35, 34 ]

for i in range(len(c)):
    c[i] = machine.Pin(c[i], machine.Pin.IN, machine.Pin.PULL_UP)

while True:
    states = [ ]
    for i in range(len(c)):
        states.append(str(c[i].value()))

    print("C:", ":".join(states))
    time.sleep(.1)