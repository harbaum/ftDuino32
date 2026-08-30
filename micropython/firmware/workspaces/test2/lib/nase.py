import math

x = None
abc = None


def machwas(x):
    global abc
    print(abc)
    abc = 42
    return math.pow(x, 2)
