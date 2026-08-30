# input.py
from machine import Pin, ADC, UART
from time import sleep

class Input():
    I1 = 1
    I2 = 2
    I3 = 3
    I4 = 4
    I5 = 5
    I6 = 6
    I7 = 7
    I8 = 8

    VOLTAGE = 0
    RESISTANCE = 1
    SWITCH = 2

    def __init__(self):
        # pull MUX A-C to GND
        self.mux_a = Pin(21, Pin.OUT)
        self.mux_a.value(1)
        self.mux_b = Pin(22, Pin.OUT)
        self.mux_b.value(1)
        self.mux_c = Pin(23, Pin.OUT)
        self.mux_c.value(1)

        # additional pulldown on adc input
        self.pdown_pin = Pin(32, Pin.OUT)
        self.pdown_pin.value(0)

        # disable pullup 
        self.pup_pin = Pin(4, Pin.OUT)
        self.pup_pin.value(0)

        # setup uart on pin 5/36
        self.uart = UART(1, baudrate=115200, tx=5, rx=36, invert=UART.INV_TX)

        # setup adc
        self.adc = ADC(Pin(36), atten=ADC.ATTN_11DB)    # 0.15 - 2.45V range

        # this is needed to make the uart work concurrently with the adc
        Pin(36, Pin.IN, 0)

    def select(self, i):
        self.mux_a.value(not (i-1) & 1)
        self.mux_b.value(not (i-1) & 2)
        self.mux_c.value(not (i-1) & 4)       

    def pullup(self, enable):
        self.pup_pin.value(enable)

    def pulldown(self, mode = None):
        if mode == None:
            # restore previous setting
            self.pdown_pin.init(mode=Pin.OUT)
            self.pdown_pin.value(self.pdown_value)
        else:
            # store previous state and
            # set given pulldown mode
            self.pdown_value = self.pdown_pin.value()

            # pulling to 3.3V makes no sense here. So we
            # are either pulling low or leaving the pin 
            # open/float by making it an input 
            if mode: self.pdown_pin.value(0)
            else:    self.pdown_pin.init(mode=Pin.IN)

    def read(self, i, mode = VOLTAGE):
        self.select(i)

        if mode == self.VOLTAGE:
            # When measuring voltages of up to 9 Volts we need
            # to activate the additional pulldown to get a 1/3 divider
            # to get into the 0-3.3V range of the esp32 adc.
            self.pullup(False)
            self.pulldown(True)

            rval = self.adc.read_uv()/(1000000/3)

        else:
            # When measuring resistances the signal is pulled to 5V.
            # Thus a 1/2 divider is sufficient to not exceed the 3.3V
            # limit of the ADC input on the esp32.
            self.pullup(True)
            self.pulldown(False)

            # pullup is 2k2 + 1k = 3.2k
            # v = 5 * (rin + 3200) / rin -> rin = v * 3200 / (5-v)
            vin = self.adc.read_uv()/(1000000/2)
            rval = vin * 3200 / (5-vin)

            if mode == self.SWITCH:
                rval = rval < 500     # everything below 500 ohms is "closed"
            else:
            # assume anything > 100k is open (no resistor at all)
                if rval > 100000: rval = None

        self.pulldown()
        return rval

    def ultrasonic(self, i):
        # read ultrasonic sensor on port i
        self.select(i)

        # set 1/2 voltage divider to cope with input signal being
        # interpreted digitally by the uart
        self.pulldown(False)
        self.pullup(True)

        sleep(.001)
        self.uart.read()

        # the trigger input is a low pulse of 7us
        self.uart.write('\0')   # first trigger usually doesn't give a result
        sleep(0.01);
        self.uart.write('\0')
        sleep(0.01);

        # read and parse result
        # depending on which 0 byte triggered the reply we'll
        # either read 0/0/r0/r1 or 0/r0/r1/0
        reply = self.uart.read(5)
        
        # make GPIO32 an output again and restore previous value
        self.pulldown()

        if not reply or len(reply) < 2:
            return None

        i = 0
        while i < len(reply)-1:
            # check at offset i for a useful reply
            if reply[i] & 0x80 and not reply[i+1] & 0x80:
                valid = True if not reply[i] & 0x40 else False
                distance = True if not reply[i] & 0x20 else False
                id = (reply[i] >> 3) & 3
                val = ((reply[i] & 7) << 7) + reply[i+1]

                if valid and distance:
                    return val

            i += 1

        return None
