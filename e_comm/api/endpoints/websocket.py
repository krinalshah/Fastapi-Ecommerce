
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, APIRouter
from contextlib import asynccontextmanager
import asyncio

from e_comm.websocket.redis_manager import RedisManager
from e_comm.websocket.connection_manager import ConnectionManager


router = APIRouter()
manager = ConnectionManager()
redis_manager = RedisManager()


# Listen for Redis messages and deliver locally
async def redis_listener():

    async for event in redis_manager.listen():

        channel = event["channel"]
        message = event["data"]

        if channel.startswith("user:"):

            user_id = channel.split(":", 1)[1]

            await manager.send_to_user(
                user_id,
                message
            )

        elif channel.startswith("group:"):

            group_id = channel.split(":", 1)[1]

            await manager.send_to_group(
                group_id,
                message
            )


@asynccontextmanager
async def lifespan(app: FastAPI):

    await redis_manager.connect()

    await redis_manager.subscribe("user:*")
    await redis_manager.subscribe("group:*")

    listener_task = asyncio.create_task(redis_listener())

    yield

    listener_task.cancel()

    try:
        await listener_task
    except asyncio.CancelledError:
        pass

    await redis_manager.close()




@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):

    connection_id = await manager.connect(
        user_id,
        websocket
    )

    try:

        while True:

            data = await websocket.receive_json()

            message_type = data.get("type")

            # PRIVATE USER-TO-USER CHAT
            if message_type == "private":

                receiver_id = data["receiver_id"]

                message = {
                    "type": "private",
                    "sender_id": user_id,
                    "receiver_id": receiver_id,
                    "message": data["message"]
                }

                await redis_manager.publish(
                    f"user:{receiver_id}",
                    message
                )

                # Send copy to sender's other devices
                await redis_manager.publish(
                    f"user:{user_id}",
                    message
                )

            # JOIN GROUP
            elif message_type == "join_group":

                group_id = data["group_id"]

                await manager.join_group(
                    group_id,
                    user_id
                )

                await websocket.send_json({
                    "type": "joined_group",
                    "group_id": group_id
                })

            # GROUP MESSAGE
            elif message_type == "group":

                group_id = data["group_id"]

                message = {
                    "type": "group",
                    "group_id": group_id,
                    "sender_id": user_id,
                    "message": data["message"]
                }

                await redis_manager.publish(
                    f"group:{group_id}",
                    message
                )

    except WebSocketDisconnect:

        manager.disconnect(user_id, connection_id)

    except Exception:

        manager.disconnect(user_id, connection_id)

        await websocket.close()


