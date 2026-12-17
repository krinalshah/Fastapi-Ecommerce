from dotenv import load_dotenv
import redis.asyncio as redis

import json

load_dotenv()  # Load environment variables from .env file
class RedisManager:

    def __init__(self):
        self.redis = None
        self.pubsub = None

    async def connect(self):
        self.redis = redis.from_url(
            os.getenv("REDIS_URL", "redis://localhost:6379/0"),
            decode_responses=True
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

            if message["type"] == "message":
                yield {
                    "channel": message["channel"],
                    "data": json.loads(message["data"])
                }

    async def close(self):
        if self.pubsub:
            await self.pubsub.aclose()

        if self.redis:
            await self.redis.aclose()
