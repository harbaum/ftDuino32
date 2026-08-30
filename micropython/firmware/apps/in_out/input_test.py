# input_test.py - test the input class

from ftduino32.io.input import Input
from time import sleep

inp = Input()

while True:  
    print("\x01\x02", end="")  # clear screen, cursor home

    print("I1:", inp.read(Input.I1, Input.RESISTANCE))
    sleep(.01)

    # read ultrasonic sensor on I2
    print("I2:", inp.ultrasonic(Input.I2))   

    print("I3:", inp.read(Input.I3, Input.RESISTANCE))
    sleep(.01)

    print("I4:", inp.read(Input.I4, Input.VOLTAGE))
    sleep(.01)

    sleep(1)
