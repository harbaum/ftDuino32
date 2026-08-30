# ft_bt_client.py

import binascii
import bluetooth
from micropython import const
import time

_IRQ_SCAN_RESULT = const(5)
_IRQ_SCAN_DONE = const(6)
_IRQ_PERIPHERAL_CONNECT = const(7)
_IRQ_GATTC_SERVICE_RESULT = const(9)
_IRQ_GATTC_SERVICE_DONE = const(10)
_IRQ_GATTC_CHARACTERISTIC_RESULT = const(11)
_IRQ_GATTC_CHARACTERISTIC_DONE = const(12)
_IRQ_GET_SECRET = const(29)
_IRQ_SET_SECRET = const(30)

class FtBtClient:
    # name of device to search for
    FT_NAMES = { "BT Smart Controller": 0, "BT Control Receiver": 1 }
    # service uuids of outputs
    FT_SRVS =  [ bluetooth.UUID("8ae883b4-ad7d-11e6-80f5-76304dec7eb7"),
                 bluetooth.UUID("2e58327e-c5c5-11e6-9d9d-cec0c932ce01") ]
    # characteristic uuids of output #1
    FT_CHARS = [ [ bluetooth.UUID("8ae8860c-ad7d-11e6-80f5-76304dec7eb7"), 
                   bluetooth.UUID("8ae88b84-ad7d-11e6-80f5-76304dec7eb7") ],
                 [ bluetooth.UUID("2e583378-c5c5-11e6-9d9d-cec0c932ce01"),
                   bluetooth.UUID("2e58358a-c5c5-11e6-9d9d-cec0c932ce01"),
                   bluetooth.UUID("2e583666-c5c5-11e6-9d9d-cec0c932ce01"),
                   bluetooth.UUID("2e5837b0-c5c5-11e6-9d9d-cec0c932ce01") ] ]
    # index of output to use (0=O1,1=O2,...)
    OUTPUT = [ 0, 0 ]

    def __init__(self):
        self._ble = bluetooth.BLE()
        self._ble.active(True)
        self._ble.irq(self._irq)

        print("Scanning for fischertechnik Bluetooth Controller ...")
        self._ble.gap_scan(0, 55_000, 25_250)  # scan often & indefinitely

        self._conn_handle = None
        self._value_handle = None

    def _irq(self, ev, data):
        if ev == _IRQ_SCAN_RESULT:
            addr = binascii.hexlify(data[1], ":").decode()
            self._controller = self.parse_adv_data(data[4])
            if self._controller != None:
                print("Found BT Smart Controller at {0}. Connecting ...".format(addr))

                # stop scanning and connect
                self._ble.gap_scan(None) 
                self._ble.gap_connect(data[0], data[1]) 

        elif ev == _IRQ_SCAN_DONE:
            print("Scan done.")

        elif ev == _IRQ_PERIPHERAL_CONNECT:
            self._conn_handle, addr_type, addr = data 
            print("Connected with handle {0}, requesting service ...".format(self._conn_handle))
            self._ble.gattc_discover_services(self._conn_handle, self.FT_SRVS[self._controller])

        elif ev == _IRQ_GATTC_SERVICE_RESULT:
            conn_handle, self._start_handle, self._end_handle, uuid = data
            print("Service found:", uuid)

        elif ev == _IRQ_GATTC_SERVICE_DONE:
            conn_handle, status = data
            print("Service done, status: {0}. Requesting characteristic ...".format(status))
            self._ble.gattc_discover_characteristics(self._conn_handle, self._start_handle, self._end_handle, self.FT_CHARS[self._controller][self.OUTPUT[self._controller]])

        elif ev == _IRQ_GATTC_CHARACTERISTIC_RESULT:
            # Called for each characteristic found by gattc_discover_services().
            conn_handle, end_handle, self._value_handle, properties, uuid = data
            print("Characteristic, value_handle = ", self._value_handle)

        elif ev == _IRQ_GATTC_CHARACTERISTIC_DONE:
            # Called once service discovery is complete.
            # Note: Status will be zero on success, implementation-specific value otherwise.
            conn_handle, status = data
            print("Charactertic done, status: {0}".format(status))

        elif ev == _IRQ_GET_SECRET:
            return True
        elif ev == _IRQ_SET_SECRET:
            pass  

        else:
            print("Unexpected event: {0}".format(ev))

    def stop(self):
        self._ble.gap_scan(None) 

        if self._conn_handle != None:
            print("disconnect from", self._conn_handle)
            r = self._ble.gap_disconnect(self._conn_handle) 

        self._ble.active(False)
        self._ble.irq(None)

    def o(self, on):
        if self._value_handle != None:
            value = bytearray( [0 if not on else 127] )
            print("Sending", value)
            self._ble.gattc_write(self._conn_handle, self._value_handle, value)

    def parse_adv_data(self, adv_data):
        start = 0
        while start < len(adv_data):
            l = adv_data[start]    # length of element
            t = adv_data[start+1]  # type of element

            # the fischertechnik devices don't advertise a service. So we
            # have to live with the name
            if t == 0x09:  # device name
                name = bytearray(adv_data[start+2:start+2+l]).decode()
                if name in self.FT_NAMES:
                    return self.FT_NAMES[name]

            start += l+1

        return None


def run():
    ftbt = FtBtClient()

    try:
        while True:
            ftbt.o(True)
            time.sleep_ms(500)
            ftbt.o(False)
            time.sleep_ms(500)

    except Exception as e:
        ftbt.stop()
        raise(e)
    except:
        ftbt.stop()
    
run()    
