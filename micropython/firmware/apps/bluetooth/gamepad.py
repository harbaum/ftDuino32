# https://docs.micropython.org/en/latest/library/bluetooth.html
# https://forum.micropython.org/viewtopic.php?t=7221

# This does not work as ESP32/Micropython does not support pairing/bonding
# see https://docs.micropython.org/en/latest/library/bluetooth.html#pairing-and-bonding

import bluetooth, time, struct
from micropython import const

_IRQ_CENTRAL_CONNECT = const(1)
_IRQ_CENTRAL_DISCONNECT = const(2)
_IRQ_GATTS_WRITE = const(3)
_IRQ_GATTS_READ_REQUEST = const(4)
_IRQ_SCAN_RESULT = const(5)
_IRQ_SCAN_DONE = const(6)
_IRQ_PERIPHERAL_CONNECT = const(7)
_IRQ_PERIPHERAL_DISCONNECT = const(8)
_IRQ_GATTC_SERVICE_RESULT = const(9)
_IRQ_GATTC_SERVICE_DONE = const(10)
_IRQ_GATTC_CHARACTERISTIC_RESULT = const(11)
_IRQ_GATTC_CHARACTERISTIC_DONE = const(12)
_IRQ_GATTC_DESCRIPTOR_RESULT = const(13)
_IRQ_GATTC_DESCRIPTOR_DONE = const(14)
_IRQ_GATTC_READ_RESULT = const(15)
_IRQ_GATTC_READ_DONE = const(16)
_IRQ_GATTC_WRITE_DONE = const(17)
_IRQ_GATTC_NOTIFY = const(18)
_IRQ_GATTC_INDICATE = const(19)
_IRQ_GATTS_INDICATE_DONE = const(20)
_IRQ_MTU_EXCHANGED = const(21)
_IRQ_L2CAP_ACCEPT = const(22)
_IRQ_L2CAP_CONNECT = const(23)
_IRQ_L2CAP_DISCONNECT = const(24)
_IRQ_L2CAP_RECV = const(25)
_IRQ_L2CAP_SEND_READY = const(26)
_IRQ_CONNECTION_UPDATE = const(27)
_IRQ_ENCRYPTION_UPDATE = const(28)
_IRQ_GET_SECRET = const(29)
_IRQ_SET_SECRET = const(30)

def myhex(a, sep=',', prefix=''):
    return sep.join("{}{:02x}".format(prefix, x) for x in a)

srv_start_handle = None
srv_end_handle = None
srv_uuid = None
    
def bt_irq(event, data):
    global srv_start_handle, srv_end_handle, srv_uuid

    if event == _IRQ_SCAN_RESULT:
        # A single scan result.
        addr_type, addr, connectable, rssi, adv_data = data
        print("SCAN RESULT", addr_type, myhex(addr, ':'), connectable, rssi)

        # parse adv data
        while len(adv_data) > 2:
            l, t = struct.unpack("BB", adv_data)
            d = adv_data[2:2+l-1]
            if t == 2 or t == 3:
                print(" (in-)complete list of 16 bit UUIDs:", myhex(struct.unpack('H'*(len(d)//2),d), prefix='0x'))
                # 0x1812 is what we are looking for
                if 0x1812 in struct.unpack('H'*(len(d)//2),d):
                    print("HID found, connecting ...")
                    ble.gap_connect(addr_type, addr)

            elif t == 8 or t == 9:
                print(" (short) name:", bytes(d).decode())
            elif t == 0x19:
                print(" appearance:", struct.unpack('H',d)[0])
                # c103 is [961] Keyboard (HID subtype)
            else:
                pass

            adv_data = adv_data[l+1:]

    elif event == _IRQ_SCAN_DONE:
        # Scan duration finished or manually stopped.
        print("SCAN DONE")

    elif event == _IRQ_PERIPHERAL_CONNECT:
        conn_handle, addr_type, addr = data
        print("Connnected. Handle", conn_handle)    
        ble.gattc_discover_services(conn_handle, bluetooth.UUID(0x1812))

    elif event == _IRQ_PERIPHERAL_DISCONNECT:
        conn_handle, addr_type, addr = data
        print("Disconnnected. Handle", conn_handle)    

    elif event == _IRQ_GATTC_SERVICE_RESULT:
        conn_handle, srv_start_handle, srv_end_handle, srv_uuid = data
        print("service scan result", conn_handle, srv_start_handle, srv_end_handle, srv_uuid)       

    elif event == _IRQ_GATTC_SERVICE_DONE:
        conn_handle, status = data
        print("service scan done", conn_handle, status)
        ble.gattc_discover_characteristics(conn_handle, srv_start_handle, srv_end_handle, bluetooth.UUID(0x1812)) # srv_uuid)

    elif event == _IRQ_GATTC_CHARACTERISTIC_RESULT:
        conn_handle, end_handle, value_handle, properties, uuid = data
        print("characteristic scan result", conn_handle, end_handle, value_handle, properties, uuid)

    elif event == _IRQ_GATTC_CHARACTERISTIC_DONE:
        conn_handle, status = data
        print("characteristic scan done", conn_handle, status)

    elif event == _IRQ_ENCRYPTION_UPDATE:
        conn_handle, encrypted, authenticated, bonded, key_size = data
        print("Encyption update. Handle", conn_handle, encrypted, authenticated, bonded, key_size)    

    elif event == _IRQ_GET_SECRET:
        sec_type, index, key = data
        print("get secret", sec_type, index, myhex(key, prefix="0x"))
        return None

    elif event == _IRQ_SET_SECRET:
        sec_type, key, value = data
        print("set secret", sec_type, myhex(key, prefix="0x"), myhex(value, prefix="0x"))
        # secrets[key] = value
        return True

    else:
        print("UNHANDLED", event, data)

ble = bluetooth.BLE()
# ble.config(gap_name=name)
ble.active(True)
ble.irq(bt_irq)

if True:
    print("Connecting ...")
    ble.gap_connect(0, bytes([ 0x20, 0x22, 0x07, 0x22, 0x17, 0x8f ]))
else:
    print("Scanning")
    # # Scan for 10s (at 100% duty cycle)
    # ble.gap_scan(10000, 30000, 30000)
    ble.gap_scan()

try:
    while True:
        time.sleep(30)
except Exception as e:
    print("Interrupted", str(e))
except:
    print("Interrupted")

print("Stopping")
ble.gap_scan(None)

time.sleep(1)

print("done")
