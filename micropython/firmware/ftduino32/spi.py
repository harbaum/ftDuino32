# spi.py - a shared SPI

# there's only one physical SPI and the different clients
# may use different setups so we need to coordinate access

import machine

class SPI:
    clients = [ ]       # global list of SPI clients
    cur = None

    def __init__(self, rate, firstbit=machine.SPI.MSB, bits=8, polarity=0, phase=0):
        client = { "rate": rate, "bits": bits, "firstbit": firstbit,
            "polarity": polarity, "phase": phase }       

        self._id = len(SPI.clients)
        SPI.clients.append(client)
        self.spi = None

    def setup(self):
        if SPI.cur != self._id:
            c = SPI.clients[self._id]
            self.spi = machine.SPI(1, c["rate"], bits=c["bits"], firstbit=c["firstbit"], polarity=c["polarity"], phase=c["phase"])
            SPI.cur = self._id
