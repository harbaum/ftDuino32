# i2c_scanner.py

import machine
i2c = machine.I2C(0, freq=100000)

print('Scan 0x08-0x77 ...')
devices = i2c.scan()

if len(devices) == 0:
  print("No i2c device!")
else:
  for device in devices:  
    print("Device at:",device,"("+hex(device)+")")