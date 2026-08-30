# drv8908.py - ftDuino32 output driver for drv8908

from machine import Pin, SPI
import time
from ftduino32 import spi

# TODO:
# - process combined motor ports at once
# - move PWM setup to init

class DRV8908():
    # register names for drv8908
    IC_STAT         = 0x00
    OCP_STAT_1      = 0x01
    OCP_STAT_2      = 0x02
    OCP_STAT_3      = 0x03
    OLD_STAT_1      = 0x04
    OLD_STAT_2      = 0x05
    OLD_STAT_3      = 0x06
    CONFIG_CTRL     = 0x07
    OP_CTRL_1       = 0x08
    OP_CTRL_2       = 0x09
    OP_CTRL_3       = 0x0A
    PWM_CTRL_1      = 0x0B
    PWM_CTRL_2      = 0x0C
    FW_CTRL_1       = 0x0D
    FW_CTRL_2       = 0x0E
    PWM_MAP_CTRL_1  = 0x0F
    PWM_MAP_CTRL_2  = 0x10
    PWM_MAP_CTRL_3  = 0x11
    PWM_MAP_CTRL_4  = 0x12
    PWM_FREQ_CTRL_1 = 0x13
    PWM_FREQ_CTRL_2 = 0x14
    PWM_DUTY_CTRL_1 = 0x15
    PWM_DUTY_CTRL_2 = 0x16
    PWM_DUTY_CTRL_3 = 0x17
    PWM_DUTY_CTRL_4 = 0x18
    PWM_DUTY_CTRL_5 = 0x19
    PWM_DUTY_CTRL_6 = 0x1A
    PWM_DUTY_CTRL_7 = 0x1B
    PWM_DUTY_CTRL_8 = 0x1C
    SR_CTRL_1       = 0x1D
    SR_CTRL_2       = 0x1E
    OLD_CTRL_1      = 0x1F
    OLD_CTRL_2      = 0x20
    OLD_CTRL_3      = 0x21
    OLD_CTRL_4      = 0x22
    OLD_CTRL_5      = 0x23
    OLD_CTRL_6      = 0x24

    OFF  = 0
    LOW  = 1
    HIGH = 2
    # behaviour of 3 is undefined

    O1 = 0
    O2 = 1
    O3 = 2
    O4 = 3
    O5 = 4
    O6 = 5
    O7 = 6
    O8 = 7

    M1 = 0
    M2 = 1
    M3 = 2
    M4 = 3

    def __init__(self):
        self.spi = None
        self.cs = None
        self.debug = True

    def open(self, debug=False, pin_cs=15):
        self.spi = spi.SPI(5000000, firstbit=SPI.MSB, polarity=0, phase=1)
        self.cs = Pin(pin_cs, mode=Pin.OUT, value=1)
        self.debug = debug

        if debug: print("Probing for DRV8908-Q1")
        chip = self.get_chip()
        if chip == "DRV8908-Q1":
            if debug: print("Detected", chip)
            self.reset()
            return True

        if chip == None:
            if debug: print("No DRV89XX-Q1 detected")        
        elif chip != None:
            if debug: print("Unsupported driver detected:", chip)

        return False

    def read_byte(self, addr): 
        self.spi.setup()
   
        self.cs(0)
        rxdata = bytearray(2)
        txdata = bytearray([0x40+addr,0])
        self.spi.spi.write_readinto(txdata, rxdata)
        self.cs(1)

        # first byte is always ic status with
        # both upper bits set
        if rxdata[0] & 0xc0 != 0xc0:
            if self.debug: print("status byte failed")
            return None

        # if bit 0 is clear then the driver has gone through a 
        # power on reset
        if not (rxdata[0] & 1):
            if self.debug: print("Power-on-reset detected")
            self.reset()

        return rxdata[1]

    def write_byte(self, addr, data):    
        self.spi.setup()

        self.cs(0)
        txdata = bytearray([addr,data])
        self.spi.spi.write(txdata)
        self.cs(1)

    def print_status(self):
        bits = {
            # power on reset is handled seperately
            0x02: "OVP, Overvoltage",
            0x04: "UVLO, Undervoltage",
            0x08: "OCP, Overcurrent",
            0x10: "OLD, Open-Load",
            0x20: "OTW, Overtemperature Warning",
            0x40: "OTSD, Overtemperature Shutdown",
            0x80: "MSB, MSB set" }

        status = self.read_byte(DRV8908.IC_STAT)
        print("DRV8908: IC_STAT("+hex(status)+")")
        for i in bits:
            if status & i:
                print(" " + bits[i])

        # clear any fault bit
        self.write_byte(DRV8908.CONFIG_CTRL,1)

    def get_chip(self):
        CHIPNAMES = { 
            0: "DRV8912-Q1",
            1: "DRV8910-Q1",
            2: "DRV8908-Q1",
            3: "DRV8906-Q1",
            4: "DRV8904-Q1"
        }

        cfg = self.read_byte(DRV8908.CONFIG_CTRL)
        if cfg is None: return None

        chip_id = (cfg>>4) & 7
        if not chip_id in CHIPNAMES:
            return None

        return CHIPNAMES[chip_id]

    def reset(self):
        self.write_byte(DRV8908.CONFIG_CTRL,1)   # clear all fault states
        self.write_byte(DRV8908.OP_CTRL_1,0)     # disable outputs 1-4
        self.write_byte(DRV8908.OP_CTRL_2,0)     # disable outputs 5-8
        self.write_byte(DRV8908.PWM_CTRL_1,0)    # all outputs continuous mode
        self.write_byte(DRV8908.OLD_CTRL_1,0xff) # disable open load detection
        self.write_byte(DRV8908.OLD_CTRL_2,0xc0) # ignore OLD condítion

    def mode(self, output, mode=None):
        if output < DRV8908.O5:
            # O1..O4
            reg = DRV8908.OP_CTRL_1
        else:
            # O5..O8
            output -= 4
            reg = DRV8908.OP_CTRL_2          

        val = self.read_byte(reg)  # read current value

        if mode == None:
            # return current mode if none was given
            return (val >> (2*output)) & 3
        else:
            # set requested mode
            val &= ~(3 << (2*output))  # mask mode output mode
            val |= mode << (2*output)  # set output mode
            self.write_byte(reg,val)   # write updated value
        
    def enable_pwm(self, output, on):
        ctrl1 = self.read_byte(DRV8908.PWM_CTRL_1)
        ctrl2 = self.read_byte(DRV8908.PWM_CTRL_2)
        if on: 
            ctrl1 |=  (1<<output)   # set PWM mode
            ctrl2 &= ~(1<<output)   # enable PWM generator
        else:
            ctrl1 &= ~(1<<output)   # set continuous mode
            ctrl2 |=  (1<<output)   # disable PWM generator
        self.write_byte(DRV8908.PWM_CTRL_1, ctrl1)
        self.write_byte(DRV8908.PWM_CTRL_2, ctrl2)

    def map_pwm(self, output, pwm_ch):
        reg = DRV8908.PWM_MAP_CTRL_1 + (output//2)
        shift = 3 if output & 1 else 0
        mask = ~(7 << shift)
        bits = pwm_ch << shift
        map = self.read_byte(reg)
        self.write_byte(reg, (map & mask) | bits)

    # supported PWM frequencies
    FREQ_80HZ   = 0
    FREQ_100HZ  = 1
    FREQ_200HZ  = 2
    FREQ_2KHZ   = 3

    def set_pwm_freq(self, pwm_ch, freq=FREQ_80HZ):
        if pwm_ch < DRV8908.O5:
            reg = DRV8908.PWM_FREQ_CTRL_1
        else:
            reg = DRV8908.PWM_FREQ_CTRL_2
            pwm_ch -= 4

        val = self.read_byte(reg)
        val &= ~(3 << pwm_ch)
        val |=  (freq << pwm_ch)
        self.write_byte(reg, val)

    def pwm_duty(self, pwm_ch, duty = None):
        if duty == None:
            return self.read_byte(DRV8908.PWM_DUTY_CTRL_1+pwm_ch)
        else:
            self.write_byte(DRV8908.PWM_DUTY_CTRL_1+pwm_ch, duty)

    SLEW_06 = 0  # 0.6V / us
    SLEW_25 = 1  # 2.5V / us

    def set_slew_rate(self, output, rate):
        val = self.read_byte(DRV8908.SR_CTRL_1)
        val &= ~(1 << output)
        val |=  (rate << output)
        self.write_byte(DRV8908.SR_CTRL_1, val)

    def set_o(self, output, value=255, mode=HIGH):
        # check if mode and value change. Then set mode to 
        # tritate first, so the PWM change happens without
        # mode set and finally set the desired mode
        if mode != self.mode(output) and value != self.pwm_duty(output):
            self.mode(output, DRV8908.OFF)

        # set a single output
        self.enable_pwm(output, True)
        self.map_pwm(output, output)                   # use pwm ch 1 for O1, ch 2 for O2, ... 
        self.set_pwm_freq(output, DRV8908.FREQ_200HZ)  # 200Hz is fine for motors and lamps
        self.pwm_duty(output, value)
        self.mode(output, mode)

    BRAKE = 1
    CW = 2
    CCW = 3

    def set_m(self, motor, value=255, mode=CW):
        # set a pair of motor outputs
        o_a = 2 * motor # m1 maps to o1+o2, m2 to o3+o4, ...
        o_b = o_a + 1

        if mode == DRV8908.OFF:
            # simply disable both outputs, no PWM
            self.enable_pwm(o_a, False)
            self.enable_pwm(o_b, False)
            self.mode(o_a, DRV8908.OFF)
            self.mode(o_b, DRV8908.OFF)
        elif mode == DRV8908.BRAKE:
            # drive both outouts to GND, no PWM
            self.enable_pwm(o_a, False)
            self.enable_pwm(o_b, False)
            self.mode(o_a, DRV8908.LOW)
            self.mode(o_b, DRV8908.LOW)
        else:
            if mode == DRV8908.CW:
                self.mode(o_a, DRV8908.LOW)
                self.mode(o_b, DRV8908.HIGH)
            else:
                self.mode(o_a, DRV8908.HIGH)
                self.mode(o_b, DRV8908.LOW)

            # make both outputs use the same PWM channel
            self.enable_pwm(o_a, True)
            self.enable_pwm(o_b, True)
            self.map_pwm(o_a, o_a)      # map first PWN channel
            self.map_pwm(o_b, o_a)      # use same channel for second output
            self.set_pwm_freq(o_a, DRV8908.FREQ_200HZ)  # 200Hz is fine for motors and lamps
            self.pwm_duty(o_a, value)
