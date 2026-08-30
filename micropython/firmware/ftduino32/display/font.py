import framebuf

class Font:
    def __init__(self, fb, filename):
        self._fb = fb
        with open("/ftduino32/display/fonts/" + filename, "rb") as f:
            self._font = memoryview(f.read(4096))
        
        self._x = 0
        self._y = 0
        self._bg = None

        self.glyphbuf = bytearray(16)
        self.glyph = framebuf.FrameBuffer(self.glyphbuf, 8, 16, framebuf.MONO_HLSB)

    def cursor(self, x, y):
        self._x = x
        self._y = y

    def print_chr(self, chr):
        if type(chr) is not int: chr = ord(chr)
        key = self._fb.palette.pixel(0,0) if self._bg == None else -1
        self.glyphbuf[:] = self._font[chr*16:(chr+1)*16]
        self._fb.blit(self.glyph, self._x, self._y, key, self._fb.palette)
        self._x += 8

    def print_ctrl(self, chr):
        if type(chr) is not int: chr = ord(chr)

        if chr == ord('\r'):
            self._x = self._x % 8
        elif chr == ord('\n'):
            self._y += 16
        elif chr == 0x01:    # clear screen
            self._fb.fill(self._bg)
        elif chr == 0x02:    # home
            self._x = 0
            self._y = 0
        else:
            # check if char would be drawn after end of line
            if self._x >= self._fb.width:
                self._x = self._x % 8
                self._y += 16

            # check if char would be drawn below display
            if self._y >= self._fb.height:
                self._fb.scroll(0, -16)      # scroll up one line
                self._fb.fill_rect(0, self._fb.height-16, self._fb.width, 16, self._bg)
                self._y -= 16

            self.print_chr(chr)
    
    def color(self, fg, bg=None):
        self._fb.palette.fg(fg)
        if bg != None:
            self._fb.palette.bg(bg)
        else:
            # if no bg is wanted we still need to set it 
            # to something else than fg to allow for key'ing       
            self._fb.palette.bg(~fg)

        self._bg = bg

    def print(self, str):
        for chr in str:
            self.print_ctrl(chr)
