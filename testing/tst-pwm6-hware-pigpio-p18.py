#!/usr/bin/env python 

import pigpio
import time

PIN = 18

p = pigpio.pi()

# For servo control, the angle is determined by
# the width of the pulse, not the duty cycle itself.
# https://en.wikipedia.org/wiki/Servo_control
# Typically need 40-200Hz freq for a servo,
# so 
def set_angle(pin, angle):
    MAX_DUTY = 1_000_000
    pw_min = 500
    pw_max = 2500
    pw = int(pw_min + (angle / 180.0) * (pw_max - pw_min))
    freq = 50
    duty = int((pw / (MAX_DUTY / freq)) * MAX_DUTY)
    print(f"{angle=} setting {freq=:_} {duty=:_} {pw=:_}")
    p.hardware_PWM(pin, freq, duty)
    


for i in range(11):
    duty = i * 100_000
    freq = 50 + i * 10
    # print(f"setting {freq=:_} {duty=:_}")
    # p.hardware_PWM(PIN, freq, duty)
    # time.sleep(1)


for i in range(2):    
    for a in range(0, 190, 10):
        set_angle(PIN, a)
        time.sleep(1)
    
