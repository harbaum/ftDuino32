# btreceiver.py - fischertechnik BT Smart implementation
#
# (c) 2022 by Till Harbaum <till@harbaum.org>
#

# This supports the "Bluetooth Control" smartphone app as well
# as the blue physical remote sold by fischertechnik. The later
# is expecting a fixed handle mapping for the characteristics.
# This is unfortunate since micropython/esp-idf starts handle
# counting in a way that's incompatible with this. The services
# have thus been rearranged and a dummy service has been added
# to make sure the ft services use the same handles the blue
# remote controller expects.
#
# This solution is compatiböle with the blue remote controller
# as well as the apps.

import sys
if "ftduino32.io.output" in sys.modules:
    print("unload output")
    del sys.modules["ftduino32.io.output"]

import bluetooth, struct, time, machine, heapq
import ftduino32.io.output

NAME = "BT Control Receiver"

# 1 byte: 00=blue, 01=orange
# this is not really a channel but just the led color
_BTRECEIVER_SERVICE_CHANNEL = (
  bluetooth.UUID("2e582b3a-c5c5-11e6-9d9d-cec0c932ce01"), (
    ( bluetooth.UUID("2e582de2-c5c5-11e6-9d9d-cec0c932ce01"), 0x0e ),  # R/W/WN
  ),
)

# 1 byte: 0=ok, 1=output overload
_BTRECEIVER_SERVICE_ALERT = (
  bluetooth.UUID("2e582f9a-c5c5-11e6-9d9d-cec0c932ce01"), (
    ( bluetooth.UUID("2e58318e-c5c5-11e6-9d9d-cec0c932ce01"), 0x12 ),  # R/N
  ),
)

# 1 byte output voltage, -128..127
_BTRECEIVER_SERVICE_OUTPUT = (
  bluetooth.UUID("2e58327e-c5c5-11e6-9d9d-cec0c932ce01"), (
    ( bluetooth.UUID("2e583378-c5c5-11e6-9d9d-cec0c932ce01"), 0x0e ),  # R/W/WN
    ( bluetooth.UUID("2e58358a-c5c5-11e6-9d9d-cec0c932ce01"), 0x0e ),  # R/W/WN
    ( bluetooth.UUID("2e583666-c5c5-11e6-9d9d-cec0c932ce01"), 0x0e ),  # R/W/WN
    ( bluetooth.UUID("2e5837b0-c5c5-11e6-9d9d-cec0c932ce01"), 0x0e ),  # R/W/WN
  ),
)

_DUMMY_SERVICE = (
  bluetooth.UUID("2e58c0ff-c5c5-11e6-9d9d-cec0c932ce01"), (
    ( bluetooth.UUID("2e58ee42-c5c5-11e6-9d9d-cec0c932ce01"), 0x12 ),  # R/N
  ),
)

_BATT_SERVICE = (
  bluetooth.UUID("0000180f-0000-1000-8000-00805f9b34fb"), (
    ( bluetooth.UUID("00002a19-0000-1000-8000-00805f9b34fb"), 0x12 ),  # R/N
  ),
)

_DEVICE_INFO = (
  bluetooth.UUID("0000180a-0000-1000-8000-00805f9b34fb"), (    # all read only
    ( bluetooth.UUID("00002a29-0000-1000-8000-00805f9b34fb"), 0x02 ), # MFR_NAME
    ( bluetooth.UUID("00002a24-0000-1000-8000-00805f9b34fb"), 0x02 ), # MODEL
    ( bluetooth.UUID("00002a27-0000-1000-8000-00805f9b34fb"), 0x02 ), # HW_REV
    ( bluetooth.UUID("00002a26-0000-1000-8000-00805f9b34fb"), 0x02 ), # FW_REV
    ( bluetooth.UUID("00002a23-0000-1000-8000-00805f9b34fb"), 0x02 ), # SYS_ID
  ),
)

class BtReceiver:
    def __init__(self, name=NAME):
        self._ble = bluetooth.BLE()
        self._ble.config(gap_name=name)
        self._ble.active(True)
        self._ble.irq(self._irq)
        self._handle = self._ble.gatts_register_services((
                        _DUMMY_SERVICE, _BATT_SERVICE,
                        _BTRECEIVER_SERVICE_CHANNEL, 
                        _BTRECEIVER_SERVICE_ALERT, 
                        _BTRECEIVER_SERVICE_OUTPUT,
                        _DEVICE_INFO ))
        self._conn_handle = None

        self._led = machine.Pin(2, machine.Pin.OUT)
        self._led.value(0)

        # the ft remote control unit expects the custom services to
        # start with value handle 29 for the channel
        # check this
        if self._handle[2][0] != 29:
            print("WARNING: handle mapping off by", self._handle[2][0] - 29)

        # assemble advertisement data, mainly the device name
        self.adv_payload = bytes()
        self.adv_append(0x01, b'\x06')
        self.adv_append(0x09, name)

        self._ble.gatts_write(self._handle[5][0], b"fischertechnik")
        self._ble.gatts_write(self._handle[5][1], b"161943")
        self._ble.gatts_write(self._handle[5][2], b"1")
        self._ble.gatts_write(self._handle[5][3], b"1.48")
        self._ble.gatts_write(self._handle[5][4], b"\x00\x00\x00\x00\x00\xf8\x45\x10")

        self._ble.gatts_write(self._handle[1][0], bytes([50]))  # battery level in percent

        # channel/led default
        self._ble.gatts_write(self._handle[2][0], b"\x00")

        # no alert
        self._ble.gatts_write(self._handle[3][0], b"\x00")

        # outputs are off
        self._ble.gatts_write(self._handle[4][0], b"\x00")
        self._ble.gatts_write(self._handle[4][1], b"\x00")
        self._ble.gatts_write(self._handle[4][2], b"\x00")
        self._ble.gatts_write(self._handle[4][3], b"\x00")

        self._out = ftduino32.io.output.Output()
        self._motor_state = [ None, None, None, None ]

        # no time consuming stuff should take place in the 
        # interrupt context. This is especially true if the console
        # is being redirected to the display. Thus all text output
        # is queue'd to the main loop
        self._msg_queue = []

        # start advertising
        self._ble.gap_advertise(100000, adv_data=self.adv_payload)

    def adv_append(self, adv_type, value):
        self.adv_payload += struct.pack("BB", len(value) + 1, adv_type) + value

    def _irq(self, event, data):
        if event == 1:    # central connect
            heapq.heappush(self._msg_queue, "Connect")
            self._conn_handle, _, _ = data
            self._led.value(1)
        elif event == 2:  # central disconnect
            heapq.heappush(self._msg_queue, "Disconnect")
            self._led.value(0)
            self._conn_handle = None
            # Start advertising again to allow a new connection.
            self._ble.gap_advertise(100000, adv_data=self.adv_payload)
        elif event == 3:  # gatts write
            conn_handle, value_handle = data
            value = self._ble.gatts_read(value_handle)

            # process outputs
            if value_handle in self._handle[4]:  # M1 - M4
                for i in range(4):
                    if value_handle == self._handle[4][i]:
                        self._motor_state[i] = value[0]

            elif value_handle in self._handle[2]:
                heapq.heappush(self._msg_queue, "set channel {}".format(value[0]))

            else:
                heapq.heappush(self._msg_queue, "GATT write {} {} {}".format(conn_handle, value_handle, value))

        elif event == 4:  # gatts read request
            pass

        elif event == 27:  # connection update
            pass

        elif event == 29 or event == 30:  # get/set secret
            pass

        else:
            heapq.heappush(self._msg_queue, "event {}".format(event))

    def poll(self):
        while len(self._msg_queue):
            print(heapq.heappop(self._msg_queue))

        for i in range(4):
            if self._motor_state[i] != None:
                value = self._motor_state[i]
                self._motor_state[i] = None

                # according to ft the values range from -128 to 127 although only values 
                # as low as -127 have been observed. Thus we map -128..127 to -255..255
                value = (255*value//127) if value <= 127 else ((255*(value-256)//128))
                print("set motor", i, "=", value)
                self._out.set_m(self._out.M1 + i, 
                       abs(value), self._out.CCW if value < 0 else self._out.CW)


    def disconnect(self):
        if self._conn_handle != None:
            print("disconnecting", self._conn_handle)
            self._ble.gap_disconnect(self._conn_handle)

        self._out.deinit()
        self._ble.active(False)
        self._ble.irq(None)

def run():
    p = BtReceiver()
    print("BtReceiver service running")

    try:
        while True:
            p.poll()

            # sleep a moment
            time.sleep_ms(10)
    except Exception as e:
        p.disconnect()
        raise(e)
    except:
        p.disconnect()
    
run()    
