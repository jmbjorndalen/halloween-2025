#!/usr/bin/env python

# TODO: this one uses software pwm control (which is the default). This quickly gets jittery,
# especially when another process uses the camera and OpenCV.
# Hardware control is better.
# check this one. It might have less jitter. https://pypi.org/project/rpi-hardware-pwm/
# https://www.reddit.com/r/raspberry_pi/comments/114vv4m/raspberry_pi_3b_generates_jittery_pwm/
# https://www.google.com/search?q=raspberry+python+pwm+as+82mg+jittery

import json
import asyncio
from time import sleep
# import pigpio
import RPi.GPIO as GPIO
import aiomqtt
from common import TOPIC_CAM_COG

finished = False            


async def set_angle(angle):
    # The HS-82MG uses a 1500µs neutral pulse. For a 50Hz signal (20ms cycle),
    # this is 1.5ms / 20ms = 7.5% duty cycle.
    # Adjust the range based on your servo's behavior.
    duty = (angle / 180) * 10 + 2.5
    print("Setting angle", angle)
    pwm.ChangeDutyCycle(duty)
    await asyncio.sleep(1) # Give the servo time to move



# TODO: consider yielding the decoded messages to turn it into an async generator. 
async def listener(topic=TOPIC_CAM_COG):
    client = aiomqtt.Client("localhost")
    while True:
        try:
            async with client:
                await client.subscribe(topic)
                async for message in client.messages:
                    try:
                        payload = json.loads(message.payload)
                        # print('msg', payload)
                        yield message.topic, payload
                    except json.JSONDecodeError:
                        print("decode failed for", message.payload)
        except aiomqtt.MqttError:
            print(f"Connection lost, reconnecting")
            await asyncio.sleep(2)


async def msg_updater():
    global angle, cog_update
    async for topic, msg in listener():
        cog_update = msg
        angle = max(1, min(180, int(180 * msg['cx'])))
        print(f"Got angle {angle:3}  msg", topic, msg)
        if finished:
            return

async def servo_ctrl():
    last_msg = cog_update
    try:
        while not finished:
            if cog_update['time'] > last_msg['time'] and abs(cog_update['cx'] - last_msg['cx']) > 0.05:
                last_msg = cog_update
                await set_angle(angle)
            else:
                await asyncio.sleep(0.5)
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        pwm.stop()
        GPIO.cleanup()

    
async def main():
    await asyncio.gather(
        msg_updater(),
        servo_ctrl())

GPIO.setmode(GPIO.BCM)
GPIO.setup(12, GPIO.OUT)

# Set up the PWM on GPIO18 with a 50Hz frequency
pwm = GPIO.PWM(12, 50)

# Start PWM with 0 duty cycle (motor off)
pwm.start(0)
angle = 90
cog_update = {'time' : 0, 'cx' : 0.5}  # fake msg
asyncio.run(main())



