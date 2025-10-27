#!/usr/bin/env python

import time
from rpi_hardware_pwm import HardwarePWM

pwm = HardwarePWM(pwm_channel=0, hz=50, chip=0)
pwm.start(100) # full duty cycle
time.sleep(1)
for i in range(10):
    print("i = ", i)
    pwm.change_duty_cycle(10 + 10 * i)
    # pwm.change_frequency(25_000 + 10_000 * i)
    time.sleep(1)

pwm.stop()
