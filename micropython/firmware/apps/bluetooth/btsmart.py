# btsmart.py - fischertechnik BT Smart implementation
#
# (c) 2022 by Till Harbaum <till@harbaum.org>
#

import bluetooth, struct, machine, time, heapq
import ftduino32.io.output
import ftduino32.io.input

NAME = "BT Smart Controller"

# 1 byte: 00=blue, 01=orange
# this is not really a channel but just the led color
_BTSMART_SERVICE_CHANNEL = (
  bluetooth.UUID("8ae87702-ad7d-11e6-80f5-76304dec7eb7"), (
    ( bluetooth.UUID("8ae87e32-ad7d-11e6-80f5-76304dec7eb7"), 0x0e ),  # R/W/WN
  ),
)

# 1 byte: 0=ok, 1=output overload
_BTSMART_SERVICE_ALERT = (
  bluetooth.UUID("8ae8806c-ad7d-11e6-80f5-76304dec7eb7"), (
    ( bluetooth.UUID("8ae88224-ad7d-11e6-80f5-76304dec7eb7"), 0x12 ),  # R/N
  ),
)

# 1 byte output voltage, -128..127
_BTSMART_SERVICE_OUTPUT = (
  bluetooth.UUID("8ae883b4-ad7d-11e6-80f5-76304dec7eb7"), (
    ( bluetooth.UUID("8ae8860c-ad7d-11e6-80f5-76304dec7eb7"), 0x0e ),  # R/W/WN
    ( bluetooth.UUID("8ae88b84-ad7d-11e6-80f5-76304dec7eb7"), 0x0e ),  # R/W/WN
  ),
)

# 1 byte: input mode 0x0a=voltage, 0x0b=resistance
_BTSMART_SERVICE_INPUT_CFG = (
  bluetooth.UUID("8ae88d6e-ad7d-11e6-80f5-76304dec7eb7"), (
    ( bluetooth.UUID("8ae88efe-ad7d-11e6-80f5-76304dec7eb7"), 0x0a ),  # R/W
    ( bluetooth.UUID("8ae89084-ad7d-11e6-80f5-76304dec7eb7"), 0x0a ),  # R/W
    ( bluetooth.UUID("8ae89200-ad7d-11e6-80f5-76304dec7eb7"), 0x0a ),  # R/W
    ( bluetooth.UUID("8ae89386-ad7d-11e6-80f5-76304dec7eb7"), 0x0a ),  # R/W
  ),
)

# 2 bytes: 16 bit input value in millivolts or ohms
_BTSMART_SERVICE_INPUT = (
  bluetooth.UUID("8ae8952a-ad7d-11e6-80f5-76304dec7eb7"), (
    ( bluetooth.UUID("8ae89a2a-ad7d-11e6-80f5-76304dec7eb7"), 0x12 ),  # R/N
    ( bluetooth.UUID("8ae89bec-ad7d-11e6-80f5-76304dec7eb7"), 0x12 ),  # R/N
    ( bluetooth.UUID("8ae89dc2-ad7d-11e6-80f5-76304dec7eb7"), 0x12 ),  # R/N
    ( bluetooth.UUID("8ae89f66-ad7d-11e6-80f5-76304dec7eb7"), 0x12 ),  # R/N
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

class BtSmart:
    def __init__(self, name=NAME):
        self._ble = bluetooth.BLE()
        self._ble.config(gap_name=name)
        self._ble.active(True)
        self._ble.irq(self._irq)
        self._handle = self._ble.gatts_register_services((
                        _DEVICE_INFO, _BATT_SERVICE,
                        _BTSMART_SERVICE_CHANNEL, 
                        _BTSMART_SERVICE_ALERT, _BTSMART_SERVICE_OUTPUT,
                        _BTSMART_SERVICE_INPUT_CFG, _BTSMART_SERVICE_INPUT ))
        self._conn_handle = None

        # assemble advertisement data, mainly the device name
        self.adv_payload = bytes()
        self.adv_append(0x01, b'\x06')
        self.adv_append(0x09, name)

        self._ble.gatts_write(self._handle[0][0], b"fischertechnik")
        self._ble.gatts_write(self._handle[0][1], b"161944")
        self._ble.gatts_write(self._handle[0][2], b"1")
        self._ble.gatts_write(self._handle[0][3], b"1.61")
        self._ble.gatts_write(self._handle[0][4], b"\x00\x00\x00\x00\x00\xf8\x45\x10")

        self._ble.gatts_write(self._handle[1][0], bytes([50]))  # battery info is needed by app

        # channel/led default
        self._ble.gatts_write(self._handle[2][0], b"\x00")

        # no alert
        self._ble.gatts_write(self._handle[3][0], b"\x00")

        # outputs are off
        self._ble.gatts_write(self._handle[4][0], b"\x00")
        self._ble.gatts_write(self._handle[4][1], b"\x00")

        # inputs set to resistance
        self._ble.gatts_write(self._handle[5][0], b"\x0b")
        self._ble.gatts_write(self._handle[5][1], b"\x0b")
        self._ble.gatts_write(self._handle[5][2], b"\x0b")
        self._ble.gatts_write(self._handle[5][3], b"\x0b")

        # inputs are open
        self._ble.gatts_write(self._handle[6][0], struct.pack("<H", 65535))
        self._ble.gatts_write(self._handle[6][1], struct.pack("<H", 65535))
        self._ble.gatts_write(self._handle[6][2], struct.pack("<H", 65535))
        self._ble.gatts_write(self._handle[6][3], struct.pack("<H", 65535))

        self._out = ftduino32.io.output.Output()
        self._inp = ftduino32.io.input.Input()

        self._output_state = [ None, None ]
        self._input_state = [ None, None, None, None ]

        # no time consuming stuff should take place in the 
        # interrupt context. This is especially true if the console
        # is being redirected to the display. This all text output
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
        elif event == 2:  # central disconnect
            heapq.heappush(self._msg_queue, "Disconnect")
            self._conn_handle = None
            # Start advertising again to allow a new connection.
            self._ble.gap_advertise(100000, adv_data=self.adv_payload)
        elif event == 3:  # gatts write
            conn_handle, value_handle = data
            value = self._ble.gatts_read(value_handle)

            if value_handle in self._handle[2]:
                heapq.heappush(self._msg_queue, "set channel {}".format(value[0]))

            elif value_handle in self._handle[5]:
                heapq.heappush(self._msg_queue, "set input mode {}".format(value[0]))

            # process outputs
            elif value_handle in self._handle[4]:  # M1 and M2
                self._output_state[0 if value_handle == self._handle[4][0] else 1] = value[0]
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

    def disconnect(self):
        if self._conn_handle != None:
            print("disconnecting", self._conn_handle)
            self._ble.gap_disconnect(self._conn_handle)

        self._out.deinit()
        self._ble.active(False)
        self._ble.irq(None)

    def poll(self):
        while len(self._msg_queue):
            print(heapq.heappop(self._msg_queue))

        for i in range(2):
            if self._output_state[i] != None:
                value = self._output_state[i]
                self._output_state[i] = None

                # according to ft the values range from -128 to 127 although only values 
                # as low as -127 have been observed. Thus we map -128..127 to -255..255
                value = (255*value//127) if value <= 127 else ((255*(value-256)//128))
                self._out.set_m(self._out.M1 + i, 
                       abs(value), self._out.CCW if value < 0 else self._out.CW)

        # check all four inputs
        for i in range(4):
            state = self._inp.read(self._inp.I1+i, self._inp.RESISTANCE)
            if state == None:
                state = 65535        # open input detected
            else:
                state = int(state)

            if state != self._input_state[i]:
                state_u16 = struct.pack("<H", state)

                self._ble.gatts_write(self._handle[6][i], state_u16)
                if self._conn_handle != None:
                    self._ble.gatts_notify(self._conn_handle, self._handle[6][i], state_u16)

                self._input_state[i] = state


def run():
    p = BtSmart()
    print("BtSmart service running")

    try:
        while True:
            # handle inputs
            p.poll()

            # sleep a moment
            time.sleep_ms(100)
    except Exception as e:
        p.disconnect()
        raise(e)
    except:
        p.disconnect()
    
run()    
