# ftDuino32 MicroPython

The ftDuino32 can be used like any other ESP32 based development board and can
be flashed with any firmware using the standard ESP32 SDK and the regular tools
used to upload code to it.

But it was designed with MicroPython in mind and it has only been tested and
used with micropython. 

## Micropython core

This MicroPython core for the ftDuino32 is a regular micropython implementation
for the ESP32 with a few tweaks or patches for the some special ESP32 hardware
which micropython does not support by default at the time of this writing. Things
may have changed since then.

The files here are also used by
[uPIDE](http://github.com/harbaum/upide) when flashing a ftDuino32 from within uPIDE.

### [ftduino32-20230504-v1.20.0.bin](ftduino32-20230504-v1.20.0.bin)

- MicroPython v1.20.0
- [esp32_machine_counter branch](https://github.com/jonathanhogg/micropython/tree/esp32_machine_counter)
- [MAC address patch applied](modmachine_mac_addr.patch)
- Built with ESP-IDF 4.4.4

After flashing these files the ftDuino32 will act like any other Micropython based
devices and will be usable through all the typical IDEs and development tools used
with other (ESP32 based) Micropython devices as well.

## Micropython Firmware files

The [firmware](firmware) contains a special set of Micropython files which can
be used with an Micropython equipped ftDuino32. This is not necessary and you can
use your own custom Micropython files as you wish. However, the files presented here
allow some stand-alone usage of the ftDuino32.

These firmware files do and include a few things that may be handy:

  - The display is initialized at startup and WiFi is enabled
     - A fancy splash screen is shown together with the IP address if WiFi works
     - WiFi setup in [wifi.txt](firmware/ftduino32/wifi.txt)
  - Simple menu using the single button left of the display
     - Short press leaves splash and enters menu
     - Short press advances through current file list
     - Long press selects current file
       - enters sub directories
       - launches programs
  - Hardware driver library
     - There are drivers for all/most onboard hardware in [firmware/ftduino32](firmware/ftduino32)
     - There are drivers for some 3rd party hardware in [firmware/libs](firmware/libs)
     - There are example apps in [firmware/apps](firmware/apps) for
       - [Bluetooth](firmware/apps/bluetooth) e.g. emulating existing ft controllers
       - [Counters](firmware/apps/counters) for the C1-C4 ports using the integrated ESP32 PCNT hardware
       - [Graphics](firmware/apps/graphics) demonstating the built-in tft screen
       - [I²C](firmware/apps/i2c) demonstrating the use of external i2c devices incl. the OLED of a regular ftDuino
       - [Internet](firmware/apps/internet) demos showing how to use online capabilites
       - and more ...

