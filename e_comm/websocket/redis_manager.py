from dotenv import load_dotenv
import redis.asyncio as redis
import os
import json

load_dotenv()  # Load environment variables from .env file
class RedisManager:

    def __init__(self):
        self.redis = None
        self.pubsub = None

    async def connect(self):
        REDIS_URL = os.getenv("REDIS_URL")
        self.redis = redis.from_url(
            REDIS_URL,
            decode_responses=True   # Convert bytes to string automatically
        )

        self.pubsub = self.redis.pubsub()

    async def publish(self, channel, message):
        await self.redis.publish(
            channel,
            json.dumps(message)
        )

    async def subscribe(self, *channel):
        await self.pubsub.psubscribe(*channel) 
            

    async def listen(self):
        async for message in self.pubsub.listen():

            if message["type"] in ("message", "pmessage"):
                yield {
                    "channel": message["channel"],
                    "data": json.loads(message["data"])
                }

    async def close(self):
        if self.pubsub:
            await self.pubsub.aclose()

        if self.redis:
            await self.redis.aclose()
