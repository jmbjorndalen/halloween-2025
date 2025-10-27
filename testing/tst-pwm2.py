#!/usr/bin/env python 

from gpiozero import PWMOutputDevice
from time import sleep

led = PWMOutputDevice(12)

led.value = 1   #LED fully on
sleep(1)
led.value = 0.5  #LED half-brightness
sleep(1)
led.value = 0    #LED fully off
sleep(1)
