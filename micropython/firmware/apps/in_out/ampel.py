# ampel.py - Ampel-Beispiel für ftDuino32

import ftduino32.io.output
import ftduino32.io.input
import time

print("Ampel")

output = ftduino32.io.output.Output()
input = ftduino32.io.input.Input()

# die Ampel läuft endlos, bis der Benutzer sie stoppt
while True:
    # rot an, grün aus
    output.set_o(output.O1, 100, output.HIGH)
    output.set_o(output.O2,   0, output.HIGH)

    # warte auf Tastendruck
    while not input.read(input.I1, input.SWITCH):
        pass

    # rot aus, grün an
    output.set_o(output.O1,   0, output.HIGH)
    output.set_o(output.O2, 100, output.HIGH)

    # 5 Sekunden warten
    time.sleep(5) 
