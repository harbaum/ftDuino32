#
# menu.py - simple app selection menu for the ftDuino32
#

#
# Allow the user to select one of the python files in the /apps
# directory. 
#

from ftduino32.display.st7735_fb import TFT
from ftduino32.display.font import Font
import framebuf

from machine import Pin
import sys,os
import math
import time

# font needs framebuffer to have a palette
class PaletteTFT(TFT):
    class Palette(framebuf.FrameBuffer):
        def __init__(self):
            buf = bytearray(4)
            super().__init__(buf, 2, 1, framebuf.RGB565)
    
        def fg(self, color):  # Set foreground color
            self.pixel(1, 0, color)

        def bg(self, color):
            self.pixel(0, 0, color)

    def __init__(self):
        super().__init__()
        self.palette = PaletteTFT.Palette()

class GUI:
    def __init__(self):
        # prepare display
        self.tft = PaletteTFT()
        self.font = Font(self.tft, "font_16x8.fnt")
        self.tft.fill(self.tft.BLACK)

        # handle button
        self.btn_time = False
        self.btn = Pin(0, Pin.IN, Pin.PULL_UP)

        self.title_bg_col = (0,0,0xc0) # TFT.rgb(0x00, 0x00, 0xc0)
        self.title_fg_col = self.tft.YELLOW
        self.content_bg_col = self.tft.BLUE
        self.content_fg_col = self.tft.WHITE

        # by default assume the full display is being used for content
        self.lines = 5
        self.offset = 0
        
    def print_shadow(self, x, y, c, str):
        self.font.color(self.tft.BLACK)
        self.font.cursor(x+2, y+2)
        self.font.print(str)
        self.font.color(c)
        self.font.cursor(x, y)
        self.font.print(str)

    def title(self, str):
        # draw title
        self.lines = 4
        self.offset = 16
        
        # gradient to darker
        cb = self.title_bg_col
        step = (cb[0]/16, cb[1]/16, cb[2]/16) 
        for y in range(16):
            c = TFT.rgb(int(cb[0]), int(cb[1]), int(cb[2]))
            cb = (cb[0]-step[0],cb[1]-step[1],cb[2]-step[2])
            self.tft.hline(0, y, 160, c)
        
        self.tft.fill_rect(0, 16, 160, 64, self.content_bg_col)
        self.print_shadow((160-8*len(str))//2, 0, self.title_fg_col, str)
        self.tft.show()

    def line(self, y, str=None, highlight=False):
        y = self.offset + 16*y   # from text row to pixel row
        if not highlight:
            self.font.color(self.content_fg_col, self.content_bg_col)
            self.tft.fill_rect(0, y, 160, 16, self.content_bg_col)
        else:
            self.font.color(self.content_bg_col, self.content_fg_col)
            self.tft.fill_rect(0, y, 160, 16, self.content_fg_col)

        if str:
            self.font.cursor(0, y)
            label = str["name"][:self.tft.width//8-1]
            if str["type"] == "dir": label = "\x07"+label
            else:                    label = " "+label
            
            self.font.print(label) 

    def list(self, items, active = 0):
        self.btn_time = False
        self.list_items = items
        self.list_active = active
        self.list_show()

    def colors(self, highlight):
        return ( self.content_bg_col, self.content_fg_col ) if highlight else (self.content_fg_col, self.content_bg_col)

    def list_arrow(self, y, type, hl):
        y = self.offset + 16*y
        fg, bg = self.colors(hl)
        self.font.color(fg, bg)
        self.tft.fill_rect(160-8, y, 8, 16, fg)       
        self.font.cursor(160-8, y)
        self.font.print_chr(type)
        
    def list_arrows(self, up, up_hl, down, down_hl):
        if up:   self.list_arrow(0, "\x01", up_hl)
        if down: self.list_arrow(self.lines-1, "\x02", down_hl)

    def list_show(self):
        # determine which entry to start the visible list with
        start = 0
        if len(self.list_items) > self.lines:        
            if self.list_active > self.lines // 2:
                start = self.list_active - self.lines // 2
            if start > len(self.list_items) - self.lines:
                start = len(self.list_items) - self.lines
        
        for i in range(self.lines):
            if i < len(self.list_items):
                self.line(i, self.list_items[i+start], i+start == self.list_active)
            else:
                self.line(i)

        if len(self.list_items) > self.lines:
            self.list_arrows(start > 0, self.list_active == start, 
                             start+self.lines < len(self.list_items),
                             self.list_active == start+self.lines - 1)

        self.tft.show()

    def list_current_item(self):
        return self.list_items[self.list_active]

    # GUI events
    EVT_ITEM_SELECTED = 1

    def list_button_event(self, long):
        if not long:
            # short press: advance selection
            self.list_active += 1
            if self.list_active >= len(self.list_items):
                self.list_active = 0
        
            self.list_show()
            return None
        else:
            # long press: report event
            return self.EVT_ITEM_SELECTED

    def ticks_ms(self):
        if hasattr(time, "ticks_ms"):
            return time.ticks_ms()

        return int(time.time() * 1000)
        
    def event(self):
        evt = None

        # button is "blocked" if btn_time is false. A blocked button may
        # still be pressed and needs to be released first to take any effect

        # handle button
        if self.btn_time:              # button was previously pressed
            if self.btn.value():       # button not pressed anymore
                # check how long button was pressed
                if self.ticks_ms() - self.btn_time > 5:
                    # short press, do internal handling
                    evt = self.list_button_event(False)

                self.btn_time = None
            else:
                if self.ticks_ms() - self.btn_time > 500:
                    evt = self.list_button_event(True)
        else:
            if self.btn_time == False:
                if self.btn.value():
                    self.btn_time = None
            elif not self.btn.value():   # button has just been pressed
                self.btn_time = self.ticks_ms()

        return evt


    def close(self, str = None):
        self.tft.fill(self.tft.BLACK)
        if str != None:
            str = str[:self.tft.width//8]
            self.font.color(self.tft.WHITE)
            self.font.cursor((160-8*len(str))//2, (80-16)//2)
            self.font.print(str)

        self.tft.show()
    
#
# show file selection gui
#

# scan a directory for files
def scan_dir(path = "apps"):
    # list all files. ilistdir does not exist on cpython
    try:
        filelist = sorted(os.ilistdir(path))
    except:
        filelist = [ ]
        for name in sorted(os.listdir(path)):
            filelist.append( ( name, os.stat( path+"/"+name).st_mode ) )    

    files = [ ]
    if "/" in path:
        files.append( { "name": "..", "type": "dir" } )
                
    for file in filelist:
        # treat regular python files directly
        if file[1] & 0x8000 and file[0].endswith(".py"):
            files.append( {"name": file[0], "type": "single" } )
        # directories are special
        if file[1] & 0x4000 and file[0] != "__pycache__":
            # check if there's a python file inside with matching name
            pyname = path + "/" + file[0] + "/" + file[0] + ".py"
            try:
                if os.stat(pyname)[0] & 0x8000:
                    files.append( { "name": file[0], "type": "multi" } )
            except:
                files.append( { "name": file[0], "type": "dir" } )

    return path, files
                
# create file selection dialog
gui = GUI()
path, files = scan_dir()

file = None
while not file or file["type"] == "dir":
    gui.list(files)

    # operate GUI until user has selected an item
    while not gui.event() == GUI.EVT_ITEM_SELECTED:
        pass

    # load selected file
    file = gui.list_current_item()

    if file["type"] == "dir":
        if file["name"] == "..":
            path, files = scan_dir(path.rsplit("/", 1)[0])
        else:
            path, files = scan_dir(path+"/"+file["name"])
    
gui.close(file["name"])

import ftduino32.display.console   # redirect text output to display

# regular single python files are just imported directly
if file["type"] == "single":
    __import__(path.replace("/",".") + "." + file["name"].split(".", 1)[0])
elif file["type"] == "multi":
    # some more magic is used when a whole app is being
    # loaded
    
    # full path to app to be run
    app = path + "/" + file["name"] + "/" + file["name"] + ".py"

    # pythonic dot path and bare appname
    path = app[1:].rsplit(".",1)[0].replace("/", ".")
    appname = app.rsplit("/",1)[1].rsplit(".",1)[0]

    # make sure module is not loaded yet
    if appname in sys.modules:
        del sys.modules[appname]

    # make sure submodules can still be loaded relative to root
    if "/" not in sys.path:
        sys.path.append("/")

    # set working directory to app
    os.chdir(app.rsplit("/",1)[0])

    # import app by bare name only
    __import__(appname)

ftduino32.display.console.done()

