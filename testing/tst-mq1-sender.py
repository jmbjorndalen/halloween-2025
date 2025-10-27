#!/usr/bin/env python

import json
import asyncio
import aiomqtt
from common import TOPIC_CAM_TEST

async def main():
    try:
        async with aiomqtt.Client("localhost") as client:
            for i in range(10):
                # payload must be string, bytearray, int, float or None
                # so maybe just use json for dicts...
                payload = json.dumps(dict(msg='hello', val=i))
                await client.publish(TOPIC_CAM_TEST, payload=payload)
                await asyncio.sleep(1)
    except aiomqtt.MqttError:
        print(f"Connection lost, reconnecting")
        await asyncio.sleep(2)


asyncio.run(main())
