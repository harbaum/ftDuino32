# wifi.py - ftDuino32
import machine, network, time

class Wifi():
    WIFIFILE = "/ftduino32/wifi.txt"

    def __init__(self, status = None, busy = None):
        self._status = status
        self._busy = busy

        self.led = machine.Pin(2, machine.Pin.OUT)
        self.led.off()

        # load wifi information from file
        self.wifi_info = [ ]
        try:
            with open(Wifi.WIFIFILE) as f:
                line = f.readline().strip()
                while line:
                    # skip comments
                    if line[0] != "#":
                        wi = line.split(";")
                        if len(wi) > 1: self.wifi_info.append(wi)
                    line = f.readline().strip()
        except:
            self.wifi_info = None

    def has_config(self):
        return self.wifi_info != None and len(self.wifi_info) > 0
   
    def setup(self):
        if not self.wifi_info:
            return False

        # open an AP
        # self.ap = network.WLAN(network.AP_IF)
        # self.ap.active(True)
        # self.ap.config(essid="ftDuino32")

        # setup WiFi
        self.station = network.WLAN(network.STA_IF)
        self.station.active(True)
        time.sleep(.1)   # bypass stupid race condition ...
        self.station.config(hostname="ftDuino32", dhcp_hostname="ftduino32")

        # only proceed if at least one network was given
        if len(self.wifi_info):
            s = self.connect_to(self.wifi_info[0])
            if s != False:  # successful (True) or cancelled (None)
                return s

            # no connection yet, scan for networks if we have credentials for more ...
            if len(self.wifi_info) > 1:
                self.station.disconnect()
                return self.connect_any(self.station.scan())

        return False

    def show_status(self, msg):
        if self._status:
            self._status(msg)

    def connect_to(self, wi):
        try:
            self.show_status("connecting")
    
            # static config given?
            if len(wi) > 5: self.station.ifconfig( ( wi[2],wi[3],wi[4],wi[5] ) )
            self.station.connect(wi[0], wi[1])

            start = time.ticks_ms()
            interrupt = False
            while self.station.isconnected() == False and time.ticks_ms() - start < 10000 and not interrupt:
                if self._busy: interrupt = self._busy()                

            if interrupt:
                print('Connection interrupted')
                self.show_status( "interrupted" )
                return None                

            if self.station.isconnected():
                print('Connection successful')
                print(self.station.ifconfig())
                self.show_status( self.station.ifconfig()[0] )

                return True
            else:
                print("Connection failed")
                return False

        except Exception as e:
            print("Exception", str(e))
            return False

    def connect_any(self, networks):
        # check if any of the networks detected is in the nw list. Skip 
        # the first one as we already tried that
        for nw in networks:
            print("trying", nw[0].decode())
            wi = [ wi for wi in self.wifi_info if wi[0] == nw[0].decode()]
            if len(wi):
                if self.connect_to(wi[0]):
                    # if we are connected here, then the connection wasn't 
                    # the first one in the list. So rewrite the file with
                    # this one first to speed up next boot:
                    try:
                        with open(Wifi.WIFIFILE, "w") as f:
                            f.write("# "+Wifi.WIFIFILE+"\n")
                            # write successful entry first
                            f.write(";".join(wi[0])+"\n")
                            # write all other entries
                            for w in self.wifi_info:
                                if w[0] != wi[0][0]:
                                    f.write(";".join(w)+"\n")                                                   
                        return True
                    except Exception as e:
                        pass
        return False
