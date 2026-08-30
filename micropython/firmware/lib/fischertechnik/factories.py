MOD = "fischertechnik.factories"

# make sure modules can be loaded from root
import sys
if "/" not in sys.path:
    sys.path.append("/")

# load ftduino32 io module
import ftduino32.io.input, ftduino32.io.output

def init():
    print(MOD+".init()")

def init_input_factory():
    print(MOD+".init_input_factory()")

def init_output_factory():
    print(MOD+".init_output_factory()")

def initialized():
    print(MOD+".initialized()")

class controller:
    def __init__(self):
        print("controller init")

        self.input = ftduino32.io.input.Input()
        self.output = ftduino32.io.output.Output()

    class led:
        def __init__(self, controller):
            print(MOD+".controller.led.__init__({0})".format(controller))
            self.controller = controller

        def set_brightness(self, v):
            print(MOD+".controller.led.set_brightness()", self, v)            
            self.controller.output.set_o(self.controller.output.O1, v, self.controller.output.HIGH)

class controller_factory:
    def create_graphical_controller():
        print(MOD+".controller_factory.create_graphical_controller()")
        return controller()

class input_factory:
    def create_mini_switch(controller, a):
        print(MOD+".input_factory.create_mini_switch()", controller, a)

class output_factory:     
    def create_led(controller, a):
        print(MOD+".output_factory.create_led()", controller, a)
        return controller.led(controller)
