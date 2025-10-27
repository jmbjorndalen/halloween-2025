#!/usr/bin/env python 

# from googles chatbot

from gpiozero import Servo
from time import sleep

# The GPIO pin connected to the servo's signal wire (e.g., GPIO18)
# Use "board" or "BCM" numbering. Here we use BCM numbering.
servo = Servo(12)

try:
    while True:
        print("Move to 0 degrees")
        servo.min()  # Moves to the minimum pulse width
        sleep(2)

        print("Move to 90 degrees")
        servo.mid()  # Moves to the 1.5ms midpoint
        sleep(2)

        print("Move to 180 degrees")
        servo.max()  # Moves to the maximum pulse width
        sleep(2)

except KeyboardInterrupt:
    print("Program stopped.")
finally:
    servo.close()
