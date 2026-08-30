import machine, ubinascii

try:
    # the mac base address cannot be read at this time (as it
    # hasn't been set), bit the unique_id is available which
    # _is_ the base address

    # modify mac for LNT vendor 10:45:F8 
    # mac = machine.base_mac_addr() # this fails
    mac = machine.unique_id()
    machine.base_mac_addr(b'\x10\x45\xf8' + mac[3:])
except Exception as e:
    print("EX", e)

machine.Pin(2, machine.Pin.OUT).value(1)
machine.freq(240000000)     # set the CPU frequency to 240 MHz
