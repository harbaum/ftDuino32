# tle94108.py - ftDuino32 output driver for tle94108

# The tle94018 is rather tricky. It comes with 8 outputs but
# only 3 independent PWM units. This driver is rather simple
# and will use a PWM unit for every output that needs one.
# It will share one PWM for the two individial ports of a
# motor output. If more PWM units are needed then available
# an exception is being thrown.

from machine import Pin, SPI
from ftduino32 import spi

class TLE94108():
    # register address count of the tle familiy is weird as
    # transfer is LSB first and the MSB counts like a LSB. This
    # could be written more intuitive, but we leave it this way
    # to match the datasheet

    # control register names for tle94xxx
    HB_ACT_1_CTRL    = 0b000_0011
    HB_ACT_2_CTRL    = 0b100_0011
    HB_MODE_1_CTRL   = 0b110_0011
    HB_MODE_2_CTRL   = 0b001_0011
    PWM_CH_FREQ_CTRL = 0b011_0011
    PWM1_DC_CTRL     = 0b111_0011
    PWM2_DC_CTRL     = 0b000_1011
    PWM3_DC_CTRL     = 0b100_1011
    FW_OL_CTRL       = 0b110_1011
    FW_CTRL          = 0b110_1011
    CONFIG_CTRL      = 0b110_0111

    # status register names
    SYS_DIAG_1       = 0b001_1011
    SYS_DIAG_2       = 0b101_1011
    SYS_DIAG_3       = 0b011_1011
    SYS_DIAG_4       = 0b000_0111
    SYS_DIAG_5       = 0b100_0111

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
        # PWM map: list of ports using using the PWM unit
        self.pwm_map = [ [], [], [] ]

    def open(self, debug=False, pin_cs=15):
        self.spi = spi.SPI(5000000, firstbit=SPI.LSB, polarity=0, phase=1)
        self.cs = Pin(pin_cs, mode=Pin.OUT, value=1)
        self.debug = debug

        if debug: print("Probing for TLE94108EL")
        chip = self.get_chip()
        if chip == "TLE94108EL":
            if debug: print("Detected", chip)
            return True

        if chip == None:
            if debug: print("No TLE94108EL detected")        
        elif chip != None:
            if debug: print("Unsupported driver detected:", chip)

        return False

    def read_byte(self, addr):
        self.spi.setup()
 
        self.cs(0)      
        rxdata = bytearray(2)
        txdata = bytearray([addr,0])
        self.spi.spi.write_readinto(txdata, rxdata)
        self.cs(1)

        # first byte is always ic status with
        # lowest bit clear
        if rxdata[0] & 0x81 != 0x00:
            if self.debug: print("status byte failed")
            return None

        # if bit 8 is clear then the driver has gone through a 
        # power on reset
        if not (rxdata[0] & 8):
            if self.debug: print("Power-on-reset detected")
            self.reset()

        return rxdata[1]

    def write_byte(self, addr, data):    
        self.spi.setup()

        self.cs(0)
        txdata = bytearray([addr | 0x80, data])
        self.spi.spi.write(txdata)
        self.cs(1)

    def print_status(self):
        bits = {
            # power on reset is handled seperately
            0x01: "LSB, LSB set",
            0x02: "TPW, Temperature pre-warning",
            0x04: "TSD, Temperature shutdown",
            0x10: "VS_OV, Overvoltage",
            0x20: "VS_UV, Undervoltage",
            0x40: "LE, Load error",
            0x80: "SPI_ERR, SPI error" }
       
        status = self.read_byte(TLE94108.SYS_DIAG_1)
        print("TLE94108: SYS_DIAG_1("+hex(status)+")")
        for i in bits:
            if status & i:
                print(" " + bits[i])

        # read overcurrent state
        oc = self.read_byte(TLE94108.SYS_DIAG_2) | (self.read_byte(TLE94108.SYS_DIAG_3)<<8)
        if oc:
            print(" Overcurrent: ", end="")
            for i in range(8):
                if oc & (1<<(2*i)): print("LS"+str(i+1), end=" ")
                if oc & (2<<(2*i)): print("HS"+str(i+1), end=" ")
            print("")

        # read open load state
        ol = self.read_byte(TLE94108.SYS_DIAG_4) | (self.read_byte(TLE94108.SYS_DIAG_5)<<8)
        if ol:
            print(" Open load: ", end="")
            for i in range(8):
                if ol & (1<<(2*i)): print("LS"+str(i+1), end=" ")
                if ol & (2<<(2*i)): print("HS"+str(i+1), end=" ")
            print("")

        # clear any fault bit
        self.write_byte(TLE94108.SYS_DIAG_1,0)
        self.write_byte(TLE94108.SYS_DIAG_2,0)
        self.write_byte(TLE94108.SYS_DIAG_3,0)
        self.write_byte(TLE94108.SYS_DIAG_4,0)
        self.write_byte(TLE94108.SYS_DIAG_5,0)

    def get_chip(self):
        CHIPNAMES = { 
            0: "TLE94112EL",
            1: "TLE94110EL",
            2: "TLE94108EL",
            3: "TLE94106EL",
            4: "TLE94104EP",
            5: "TLE94103EP"
        }

        cfg = self.read_byte(TLE94108.CONFIG_CTRL)
        if cfg is None: return None

        chip_id = cfg & 7
        if not chip_id in CHIPNAMES:
            return None

        return CHIPNAMES[chip_id]

    def reset(self):
        self.write_byte(TLE94108.SYS_DIAG_1,0)        # clear all fault states
        self.write_byte(TLE94108.HB_ACT_1_CTRL,0)     # disable outputs 1-4
        self.write_byte(TLE94108.HB_ACT_2_CTRL,0)     # disable outputs 5-8

    def mode(self, output, mode=None):
        if output < TLE94108.O5:
            reg = TLE94108.HB_ACT_1_CTRL    # O1..O4
        else:
            reg = TLE94108.HB_ACT_2_CTRL    # O5..O8
            output -= 4            

        val = self.read_byte(reg)  # read current value
        if mode == None:
            return (val >> (2*output)) & 3
        else:
            # check if mode has to be set at all
            if (val >> (2*output)) & 3 == mode:
                return

            val &= ~(3 << (2*output))  # mask mode output mode
            val |= mode << (2*output)  # set output mode
            self.write_byte(reg,val)   # write updated value
        
    PWM_OFF = None
    PWM1    = 0
    PWM2    = 1
    PWM3    = 2

    # supported PWM modulations
    MOD_OFF        = 0
    MOD_FREQ_15KHZ = 1
    MOD_FREQ_31KHZ = 2
    MOD_FREQ_61KHZ = 3

    # supported PWM frequencies
    FREQ_OFF    = 0
    FREQ_80HZ   = 1
    FREQ_100HZ  = 2
    FREQ_200HZ  = 3

    def set_pwm(self, channel, duty = None, freq = None, mod = None):
        if mod != None:
            val = self.read_byte(TLE94108.PWM_CH_FREQ_CTRL)
            val &= ~0xc0
            val |= (mod << 6)
            self.write_byte(TLE94108.PWM_CH_FREQ_CTRL, val)
        if duty != None:
            ctrl = [ TLE94108.PWM1_DC_CTRL, TLE94108.PWM2_DC_CTRL, TLE94108.PWM3_DC_CTRL ][channel]
            self.write_byte(ctrl, duty)
        if freq != None:
            shift = 2 * channel   # 0,2,4
            val = self.read_byte(TLE94108.PWM_CH_FREQ_CTRL)
            val &= ~(3 << shift)
            val |= freq << shift
            self.write_byte(TLE94108.PWM_CH_FREQ_CTRL, val)

    def map_pwm(self, output, channel):
        # map channel to HB mode value (0=off, 1=pwm1, ...)
        channel = 0 if channel == None else channel + 1

        ctrl = TLE94108.HB_MODE_1_CTRL if output < TLE94108.O5 else TLE94108.HB_MODE_2_CTRL
        if output >= TLE94108.O5: output -= 4        
        shift = output * 2
        val = self.read_byte(ctrl)
        val &= ~(3 << shift)
        val |= channel << shift
        self.write_byte(ctrl, val)

    def get_pwm_channel(self, port):
        # return PWM channel used by port or None
        for p in range(len(self.pwm_map)):
            if port in self.pwm_map[p]:
                if self.debug: print("port", port, "is", p, "in", self.pwm_map)
                return p

        if self.debug: print("port", port, "not in", self.pwm_map)
        return None

    def pwm_alloc(self, ports):
        # check if this port already is assigned to a PWM unit
        for p in range(len(self.pwm_map)):
            if not len(self.pwm_map[p]):
                self.pwm_map[p] = ports
                return p

        raise ValueError("No more PWM units available")

    BRAKE = 1
    CW = 2
    CCW = 3

    def unmap_other_port(self, port, pwm_ch):
        # when changing a single ports PWM, the second port of 
        # a motor output may be mapped as well. Disable this
        # port
        other_port = port ^ 1   # the other port of a motor pair (1/2, 3/4, ...)
        if self.get_pwm_channel(other_port) == pwm_ch:
            if self.debug: print("unmap other", other_port)
    
            # remove second port from pwm map
            self.pwm_map[pwm_ch].remove(other_port)

            # sanity check: There must not be any other port
            # mapped to this PWM
            if len(self.pwm_map[pwm_ch]) == 1 and port not in self.pwm_map[pwm_ch]:
                 raise ValueError("Internal error: port map mismatch #1")

            if len(self.pwm_map[pwm_ch]) > 1:
                 raise ValueError("Internal error: port map mismatch #2")

            # switch second port off and disconnect it from PWM
            self.mode(other_port, TLE94108.OFF)
            self.map_pwm(other_port, None)

    def set_o(self, port, value=255, mode=HIGH):
        if self.debug: print("SET O", port, value, mode)

        # check if we need PWM for this
        if value > 0 and value < 255:
            if self.debug: print("PWM required")

            # check if port is already assigned to a PWM unit
            pwm_ch = self.get_pwm_channel(port)
            if self.debug: print("Channel is", pwm_ch)

            if pwm_ch == None:
                # no PWM unit assigned to this port. Get a fresh one
                pwm_ch = self.pwm_alloc( [ port ] )
                if self.debug: print("new pwm:", pwm_ch)

                self.set_pwm(pwm_ch, value, TLE94108.FREQ_200HZ)
                self.map_pwm(port, pwm_ch)

            else:
                if self.debug: print("existing PWM:", pwm_ch)

                # check if the other port of a motor pair is
                # also mapped to this PWM
                self.unmap_other_port(port, pwm_ch)

                # just change the value
                self.set_pwm(pwm_ch, value)

            self.mode(port, mode)

        else:
            # value of 0 or 255 does not require PWM
           
            if self.debug: print("no PWM required", value)
            # no PWM required, so free any PWM we might have been using
            pwm_ch = self.get_pwm_channel(port)
            if pwm_ch != None:
                if self.debug: print("release PWM")

                # unmap second port if in use
                self.unmap_other_port(port, pwm_ch)

                # remove port from pwm map
                self.pwm_map[pwm_ch].remove(port)

                # switch port off before disabling the PWM as that 
                # may make the signal jump to 100%
                self.mode(port, TLE94108.OFF)
                self.map_pwm(port, None)

            # a value of 0 means the port is not driven at all
            # so let it float regardless of the mode the user requested
            # (it doesn't e.g. make any sense to drive a pin HI at 0%)
            self.mode(port, TLE94108.OFF if not value else mode)

        if self.debug: print("MAP", self.pwm_map)

    def pwm_release(self, ports):
        # make sure a port does not use PWM anymore.
        for port in ports:
            pwm_ch = self.get_pwm_channel(port)
            if pwm_ch != None:
                self.pwm_map[pwm_ch].remove(port)

                # switch port off before disabling the PWM as that 
                # may make the signal jump to 100%
                self.mode(port, TLE94108.OFF)
                self.map_pwm(port, None)

    def set_m(self, motor, value=255, mode=CW):
        if self.debug: print("SET M", motor, value, mode)

        # a motor needs only one PWM for both of its outputs. 
        # set_o will handle this automatically

        # set a pair of motor outputs
        o_a = 2 * motor # m1 maps to o1+o2, m2 to o3+o4, ...
        o_b = o_a + 1

        if mode == TLE94108.OFF:
            # simply disable both outputs, no pWM
            self.pwm_release( (o_a, o_b) )
            self.mode(o_a, TLE94108.OFF)
            self.mode(o_b, TLE94108.OFF)
        elif mode == TLE94108.BRAKE:
            # drive both outouts to GND, no PWM
            self.pwm_release( (o_a, o_b) )
            self.mode(o_a, TLE94108.LOW)
            self.mode(o_b, TLE94108.LOW)
        else:
            # check if we need PWM for this
            if value > 0 and value < 255:
                if self.debug: print("PWM required")

                # check if port is already assigned to a PWM unit
                pwm_a = self.get_pwm_channel(o_a)
                pwm_b = self.get_pwm_channel(o_b)
                if self.debug: print("Channels are", pwm_a, pwm_b)

                # there is already a PWM for port_a
                if pwm_a != None:
                    if pwm_a == pwm_b:
                        if self.debug: print("reuse same PWM")
                    else:
                        if pwm_b != None:
                            if self.debug: print("free second PWM and remap to first one")
                            self.pwm_release( (o_b, ) )
                        else:
                           if self.debug: print("assign pwm to second port as well")
                           # second port has no PWM yet
                           self.mode(o_b, TLE94108.OFF)

                        self.pwm_map[pwm_a].append(o_b) 
                        self.map_pwm(o_b, pwm_a)                    

                    # both ports now use pwm_a
                    self.set_pwm(pwm_a, value)
                else:
                    if pwm_b != None:
                        if self.debug: print("assign pwm to first port as well")
                        # second port already has PWM, assign to fist one as well
                        self.mode(o_a, TLE94108.OFF)
                        self.pwm_map[pwm_b].append(o_a) 
                        self.map_pwm(o_a, pwm_b)
                        self.set_pwm(pwm_b, value)
                    else:
                        if self.debug: print("allocate new PWM")
                        # no pwm at all, get a fresh one
                        self.mode(o_a, TLE94108.OFF)
                        self.mode(o_b, TLE94108.OFF)
                        pwm = self.pwm_alloc( [ o_a, o_b ] )
                        if self.debug: print("new pwm:", pwm)
                        self.set_pwm(pwm, value, TLE94108.FREQ_200HZ)
                        self.map_pwm(o_a, pwm)
                        self.map_pwm(o_b, pwm)

            else:
                # No PWM required
                if self.debug: print("No PWM required")

            # configure both output modes
            if mode == TLE94108.CW:
                self.mode(o_a, TLE94108.LOW)
                self.mode(o_b, TLE94108.HIGH)
            else:
                self.mode(o_a, TLE94108.HIGH)
                self.mode(o_b, TLE94108.LOW)

        if self.debug: print("MAP", self.pwm_map)