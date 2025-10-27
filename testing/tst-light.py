#!/usr/bin/env python

import time
import RPi.GPIO as gpio 

# green, blue, red
LA = 23
LB = 24
LC = 25

gpio.setmode(gpio.BCM)

for p in [LA, LB, LC]:
    print("using pin", p, "high", gpio.HIGH, "low", gpio.LOW)
    gpio.setup(p, gpio.OUT)
    gpio.output(p, gpio.HIGH)
    time.sleep(2)
    gpio.output(p, gpio.LOW)


