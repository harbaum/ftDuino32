import time
from machine import I2C

class Lcd():
    # PCF8574 pin definitions
    MASK_RS    = 0x01       # P0
    MASK_RW    = 0x02       # P1
    MASK_E     = 0x04       # P2
    BACKLIGHT  = 0x08       # P3

    LCD_CLR = 0x01              # DB0: clear display
    LCD_HOME = 0x02             # DB1: return to home position

    LCD_ENTRY_MODE = 0x04       # DB2: set entry mode
    LCD_ENTRY_INC = 0x02        # --DB1: increment
    LCD_ENTRY_SHIFT = 0x01      # --DB0: shift

    LCD_ON_CTRL = 0x08          # DB3: turn lcd/cursor on
    LCD_ON_DISPLAY = 0x04       # --DB2: turn display on
    LCD_ON_CURSOR = 0x02        # --DB1: turn cursor on
    LCD_ON_BLINK = 0x01         # --DB0: blinking cursor

    LCD_MOVE = 0x10             # DB4: move cursor/display
    LCD_MOVE_DISP = 0x08        # --DB3: move display (0-> move cursor)
    LCD_MOVE_RIGHT = 0x04       # --DB2: move right (0-> left)

    LCD_FUNCTION = 0x20         # DB5: function set
    LCD_FUNCTION_8BIT = 0x10    # --DB4: set 8BIT mode (0->4BIT mode)
    LCD_FUNCTION_2LINES = 0x08  # --DB3: two lines (0->one line)
    LCD_FUNCTION_10DOTS = 0x04  # --DB2: 5x10 font (0->5x7 font)
    LCD_FUNCTION_RESET = 0x30   # See "Initializing by Instruction" section

    LCD_CGRAM = 0x40            # DB6: set CG RAM address
    LCD_DDRAM = 0x80            # DB7: set DD RAM address

    LCD_RS_CMD = 0
    LCD_RS_DATA = 1

    LCD_RW_WRITE = 0
    LCD_RW_READ = 1

    def __init__(self, i2c, num_lines=2, num_columns=16, i2c_addr = 0x27):
        self.i2c = i2c
        self.num_lines = num_lines
        self.num_columns = num_columns
        self.i2c_addr = i2c_addr

        self.i2c.writeto(self.i2c_addr, bytes([0]))
        time.sleep_ms(20)   # Allow LCD time to powerup
        for i in [ 5,1,1 ]: # Send reset 3 times
            self.hal_write_init_nibble(self.LCD_FUNCTION_RESET)
            time.sleep_ms(i)

        # Put LCD into 4-bit mode
        self.hal_write_init_nibble(self.LCD_FUNCTION)
        time.sleep_ms(1)

        cmd = self.LCD_FUNCTION | (self.LCD_FUNCTION_2LINES if num_lines > 1 else 0)
        self.hal_write_command(cmd)

        self.cursor_x = 0
        self.cursor_y = 0
        self.implied_newline = False
        self.hal_write_command(self.LCD_ON_CTRL)
        self.clear()
        self.hal_write_command(self.LCD_ENTRY_MODE | self.LCD_ENTRY_INC)
        self.cursor(False)

    def clear(self):
        self.hal_write_command(self.LCD_CLR)
        self.hal_write_command(self.LCD_HOME)
        self.cursor_x = 0
        self.cursor_y = 0

    def cursor(self, on=True, blink=False):
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY |
                (self.LCD_ON_CURSOR if on else 0) | (self.LCD_ON_BLINK if blink else 0) )

    def move_to(self, cursor_x, cursor_y):
        """Moves the cursor position to the indicated position. The cursor
        position is zero based (i.e. cursor_x == 0 indicates first column).
        """
        self.cursor_x = cursor_x
        self.cursor_y = cursor_y
        addr = cursor_x & 0x3f
        if cursor_y & 1:
            addr += 0x40    # Lines 1 & 3 add 0x40
        if cursor_y & 2:    # Lines 2 & 3 add number of columns
            addr += self.num_columns
        self.hal_write_command(self.LCD_DDRAM | addr)

    def putchar(self, char):
        """Writes the indicated character to the LCD at the current cursor
        position, and advances the cursor by one position.
        """
        if char == '\n':
            if self.implied_newline:
                # self.implied_newline means we advanced due to a wraparound,
                # so if we get a newline right after that we ignore it.
                self.implied_newline = False
            else:
                self.cursor_x = self.num_columns
        else:
            self.hal_write_data(ord(char))
            self.cursor_x += 1
        if self.cursor_x >= self.num_columns:
            self.cursor_x = 0
            self.cursor_y += 1
            self.implied_newline = (char != '\n')
        if self.cursor_y >= self.num_lines:
            self.cursor_y = 0
        self.move_to(self.cursor_x, self.cursor_y)

    def putstr(self, string):
        for char in string:
            self.putchar(char)

    def custom_char(self, location, charmap):
        location &= 0x7
        self.hal_write_command(self.LCD_CGRAM | (location << 3))
        self.hal_sleep_us(40)
        for i in range(8):
            self.hal_write_data(charmap[i])
            self.hal_sleep_us(40)
        self.move_to(self.cursor_x, self.cursor_y)

    def hal_write_init_nibble(self, nibble):
        byte = nibble & 0xf0
        self.i2c.writeto(self.i2c_addr, bytes([byte | Lcd.MASK_E]))
        self.i2c.writeto(self.i2c_addr, bytes([byte]))
        
    def hal_write_command(self, cmd):
        # Write a command to the LCD. Data is latched on the falling edge of E.
        byte = Lcd.BACKLIGHT | (cmd & 0xf0)
        self.i2c.writeto(self.i2c_addr, bytes([byte | Lcd.MASK_E]))
        self.i2c.writeto(self.i2c_addr, bytes([byte]))
        byte = Lcd.BACKLIGHT | (cmd & 0x0f) << 4
        self.i2c.writeto(self.i2c_addr, bytes([byte | Lcd.MASK_E]))
        self.i2c.writeto(self.i2c_addr, bytes([byte]))
        # The home and clear commands require a worst case delay of 4.1 msec
        if cmd <= 3: time.sleep_ms(5)

    def hal_write_data(self, data):
        # Write data to the LCD. Data is latched on the falling edge of E.
        byte = Lcd.BACKLIGHT | Lcd.MASK_RS | (data & 0xf0)
        self.i2c.writeto(self.i2c_addr, bytes([byte | Lcd.MASK_E]))
        self.i2c.writeto(self.i2c_addr, bytes([byte]))
        byte = Lcd.BACKLIGHT | Lcd.MASK_RS | ((data & 0x0f) << 4)      
        self.i2c.writeto(self.i2c_addr, bytes([byte | Lcd.MASK_E]))
        self.i2c.writeto(self.i2c_addr, bytes([byte]))

print("Watch the LCD ...")
try:
    lcd = Lcd(I2C(0, freq=400000), 2, 16)
    lcd.clear()
    lcd.putstr("ftDuino32 LCD")

    i = 0
    while True:
        lcd.move_to(0, 1)
        lcd.putstr("Counter: " + str(i) + "\n")
        i = i + 1        
except Exception as e:
    print(str(e))