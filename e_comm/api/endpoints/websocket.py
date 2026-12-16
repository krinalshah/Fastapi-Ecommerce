from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi import APIRouter
from connect_websocket import ConnectionManager

router  = APIRouter()

manager = ConnectionManager()


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: str,
    group_id: str
):

    await manager.connect(group_id, user_id, websocket)

    try:

        while True:

            data = await websocket.receive_text()

            print(f"{user_id}: {data}")

    except WebSocketDisconnect:

        manager.disconnect(group_id, user_id, websocket)


# API to send message to selected users
@router.post("/send-group-message")
async def send_group_message(data: dict):

    group_id = data["group_id"]

    message = data["message"]

    await manager.broadcast(group_id, message)

    return {
        "status": "success",
        "recipients": user_ids
    }