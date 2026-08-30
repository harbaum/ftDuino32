# a LED on O1 should not flash ...
import ftduino32.io.output

dev = ftduino32.io.output.Output()
for i in range(200):
    dev.set_o(dev.O1, 0, dev.HIGH)
    dev.set_o(dev.O1, 255, dev.LOW)
