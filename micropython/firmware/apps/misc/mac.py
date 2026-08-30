import machine
import ubinascii

mac = machine.base_mac_addr()
print("Current base MAC", ubinascii.hexlify(mac,':').decode())

# modify mac for LNT vendor 10:45:F8
mac  = b'\x10\x45\xf8' + mac[3:]
print("Setting new base MAC", ubinascii.hexlify(mac,':').decode())

machine.base_mac_addr(mac)
