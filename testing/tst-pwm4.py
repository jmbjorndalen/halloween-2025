#!/usr/bin/env python 

import RPi.GPIO as GPIO
from time import sleep

GPIO.setmode(GPIO.BCM)
GPIO.setup(12, GPIO.OUT)

# Set up the PWM on GPIO18 with a 50Hz frequency
pwm = GPIO.PWM(12, 50)

# Start PWM with 0 duty cycle (motor off)
pwm.start(0)

def set_angle(angle):
    # The HS-82MG uses a 1500µs neutral pulse. For a 50Hz signal (20ms cycle),
    # this is 1.5ms / 20ms = 7.5% duty cycle.
    # Adjust the range based on your servo's behavior.
    duty = (angle / 180) * 10 + 2.5
    pwm.ChangeDutyCycle(duty)
    sleep(1) # Give the servo time to move

try:
    set_angle(0)
    sleep(2)
    set_angle(90)
    sleep(2)
    set_angle(180)
    sleep(2)

except KeyboardInterrupt:
    print("Program stopped.")
finally:
    pwm.stop()
    GPIO.cleanup()

