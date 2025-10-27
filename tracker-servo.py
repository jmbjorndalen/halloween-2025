#!/usr/bin/env python 

import json
import asyncio
from time import sleep
import pigpio
import aiomqtt
from common import TOPIC_CAM_COG

finished = False            


def map_to_range(fraction, rmin, rmax):
    return max(rmin, min(rmax, int(rmin  + fraction * (rmax - rmin))))


async def set_angle_old(pin, angle):
    # The HS-82MG uses a 1500µs neutral pulse. For a 50Hz signal (20ms cycle),
    # this is 1.5ms / 20ms = 7.5% duty cycle.
    # Adjust the range based on your servo's behavior.
    duty = (angle / 180) * 10 + 2.5
    print("Setting angle", angle, duty)
    pwm.hardware_PWM(pin, 50, int(duty))
    await asyncio.sleep(1) # Give the servo time to move


# For servo control, the angle is determined by
# the width of the pulse, not the duty cycle itself.
# https://en.wikipedia.org/wiki/Servo_control
# Typically need 40-200Hz freq for a servo,
# so 
async def set_angle(pin, angle):
    MAX_DUTY = 1_000_000
    pw_min = 500
    pw_max = 2500
    pw = map_to_range(angle / 180.0, pw_min, pw_max)
    freq = 50
    duty = int((pw / (MAX_DUTY / freq)) * MAX_DUTY)
    print(f"{angle=} setting {freq=:_} {duty=:_} {pw=:_}")
    pwm.hardware_PWM(pin, freq, duty)
    await asyncio.sleep(1)

    
# Yielding the decoded messages, turning it into an async generator. 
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
        angle = 180 * msg['cx']
        print(f"Got angle {angle:3}  msg", topic, msg)
        if finished:
            return

async def servo_ctrl():
    last_msg = cog_update
    try:
        while not finished:
            if cog_update['time'] > last_msg['time'] and abs(cog_update['cx'] - last_msg['cx']) > 0.05:
                last_msg = cog_update
                await set_angle(12, angle)
            else:
                await asyncio.sleep(0.5)
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        # pwm.stop()
        ...

    
async def main():
    await asyncio.gather(
        msg_updater(),
        servo_ctrl())


pwm = pigpio.pi()
angle = 90
cog_update = {'time' : 0, 'cx' : 0.5}  # fake msg
asyncio.run(main())



