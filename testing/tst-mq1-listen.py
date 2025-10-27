#!/usr/bin/env python

import json
import asyncio
import aiomqtt
from common import TOPIC_CAM_BASE


# TODO: consider yielding the decoded messages to turn it into an async generator. 
async def listener():
    client = aiomqtt.Client("localhost")
    while True:
        try:
            async with client:
                await client.subscribe(TOPIC_CAM_BASE + "#")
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


async def main():
    async for topic, msg in listener():
        print("Got msg", topic, msg)


asyncio.run(main())
