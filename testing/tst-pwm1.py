#!/usr/bin/env python 

import time
import random
import RPi.GPIO as gpio 


gpio.setmode(gpio.BCM)
gpio.setup(12, gpio.OUT)

s = gpio.PWM(12, 100)
s.start(50)

for i in range(10):
    print("N ", i)
    # s.ChangeFrequency(i * 10 + 2)
    s.ChangeDutyCycle(i * 10 + 2)
    time.sleep(1)

s.stop()
gpio.cleanup()
time.sleep(1)
