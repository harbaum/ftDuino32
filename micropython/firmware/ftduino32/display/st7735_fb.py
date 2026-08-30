# st7735_fb.py

import machine
import time
import framebuf
from ftduino32 import spi

class TFT(framebuf.FrameBuffer):
    # there's only one physical screen, so we only use one
    # global buffer
    buffer = bytearray(160*80*2)   
    width = 160
    height = 80

    is_init = False
    con_cb = [ ]
    _spi = None

    def __init__(self):
        super().__init__(TFT.buffer, TFT.width, TFT.height, framebuf.RGB565)

        # setüp some default colors
        self.BLACK = 0
        self.RED = TFT.rgb(0xFF, 0x00, 0x00)
        self.GREEN = TFT.rgb(0x00, 0xFF, 0x00)
        self.BLUE = TFT.rgb(0x00, 0x00, 0xFF)
        self.CYAN = TFT.rgb(0x00, 0xFF, 0xFF)
        self.YELLOW = TFT.rgb(0xFF, 0xFF, 0x00)
        self.PURPLE = TFT.rgb(0xFF, 0x00, 0xFF)
        self.WHITE = TFT.rgb(0xFF, 0xFF, 0xFF)

        # TODO: make HW setup global
        self._dc  = machine.Pin(32, machine.Pin.OUT)
        self._cs = machine.Pin(27, machine.Pin.OUT, value=1)

        if not TFT.is_init:
            TFT.is_init = True
            TFT._spi = spi.SPI(80000000, polarity=0, phase=0)
            self.init()        # init the hardware
        else:
            self.fill(self.BLACK)

        self.show()

        # inform all interested clients that a new one has
        # connected
        for cb in TFT.con_cb: cb()

    def client_connected(self, cb):
        TFT.con_cb.append(cb)

    def rgb( aR, aG, aB ):
        return ((aG & 0x1C) << 11) | ((aB & 0xF8) << 5) | (aR & 0xF8) | (aG >> 5)

    def show(self):
        self._spi.setup()

        try:
            self._dc(0)
            self._cs(0)
            self._spi.spi.write(b'\x2C')   # RAMWR
            self._dc(1)
            self._spi.spi.write(TFT.buffer)        
            self._cs(1)
        except:
            # whatever happens: Disable CS afterwards, so later
            # SPI traffic (e.g. for the motor driver) will not mess
            # with the display
            self._cs(1)           

    # initialization sequence
    _cmds = [
        ( b'\x01', None, 150 ),           # SWRESET Software reset.
        ( b'\x11', None, 255 ),           # SLPOUT out of sleep mode.
        ( b'\xB1', b'\x01\x2C\x2D' ),     # FRMCTR1 fastest refresh, 6 lines front, 3 lines back.
        ( b'\xB2', b'\x01\x2C\x2D' ),     # FRMCTR2 Frame rate control.
        ( b'\xB3', b'\x01\x2c\x2d\x01\x2c\x2d', 10), # FRMCTR3
        ( b'\xB4', b'\x07' ),             # INVCTR Display inversion control
        ( b'\xC0', b'\xA2\x02\x84' ),     # PWCTR1 Power control
        ( b'\xC1', b'\xC5' ),             # PWCTR2
        ( b'\xC2', b'\x0A\x00' ),         # PWCTR3 Opamp current small, Boost frequency
        ( b'\xC3', b'\x8A\x2A' ),         # PWCTR4
        ( b'\xC4', b'\x8A\xEE' ),         # PWCTR5
        ( b'\xC5', b'\x0E' ),             # VMCTR1
        ( b'\x21', None ),                # INVON
        ( b'\x36', b'\x68' ),             # MADCTL Set screen rotation and BGR format
        ( b'\x3A', b'\x05' ),             # COLMOD
        ( b'\x2A', b'\x01\x01\x01\xA0' ), # CASET Column address set.
        ( b'\x2B', b'\x1A\x1A\x1A\x69' ), # RASET Row address set.    
        ( b'\xE0', b'\x02\x1c\x07\x12\x37\x32\x29\x2d\x29\x25\x2b\x39\x00\x01\x03\x10' ), # GMCTRP1
        ( b'\xE1', b'\x03\x1d\x07\x06\x2e\x2c\x29\x2d\x2e\x2e\x37\x3f\x00\x00\x02\x10' ), # GMCTRN1
        ( b'\x13', None, 10 ),            # NORON Normal display on.
        ( b'\x29', None, 100 )            # DISPON
    ]

    def off( self ):
        self._dc(0)
        self._cs(0)
        self._spi.spi.write(b'\x01')
        self._dc(1)
        self._cs(2)

    def init( self ) :
        self._spi.setup()

        # Initialize a 160x80 green tab version.
        self._dc(0)
        time.sleep_us(500)

        for cmd in self._cmds:
            self._dc(0)
            self._cs(0)
            self._spi.spi.write(cmd[0])
            if cmd[1]:
                self._dc(1)
                self._spi.spi.write(cmd[1])
            self._cs(1)

            if len(cmd) > 2:
                time.sleep_us(cmd[2])
