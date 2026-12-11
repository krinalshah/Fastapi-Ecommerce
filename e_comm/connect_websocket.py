from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


class ConnectionManager:

    def __init__(self):
        # Store user_id -> WebSocket
        self.active_connections = {}

    async def connect(self, user_id: str, websocket: WebSocket):

        await websocket.accept()

        self.active_connections[user_id] = websocket

        print(f"{user_id} connected")

    def disconnect(self, user_id: str):

        self.active_connections.pop(user_id, None)

        print(f"{user_id} disconnected")

    # Send message to one user
    async def send_personal_message(self, user_id: str, message: str):

        websocket = self.active_connections.get(user_id)

        if websocket:
            await websocket.send_text(message)

    # Send message to selected users
    async def send_group_message(self, user_ids: list, message: str):

        for user_id in user_ids:

            websocket = self.active_connections.get(user_id)

            if websocket:
                await websocket.send_text(message)


