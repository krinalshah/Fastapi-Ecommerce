
from collections import defaultdict
from fastapi import WebSocket
import uuid


class ConnectionManager:

    def __init__(self):

        # user_id -> connection_id -> websocket
        self.active_connections = defaultdict(dict)

        # group_id -> set of user_ids
        self.groups = defaultdict(set)

    async def connect(self, user_id, websocket):

        await websocket.accept()

        connection_id = str(uuid.uuid4())

        self.active_connections[user_id][connection_id] = websocket

        return connection_id

    def disconnect(self, user_id, connection_id):

        if user_id in self.active_connections:

            self.active_connections[user_id].pop(
                connection_id, None
            )

            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_to_user(self, user_id, message):

        connections = self.active_connections.get(user_id, {})

        disconnected = []

        for connection_id, websocket in list(connections.items()):

            try:
                await websocket.send_json(message)

            except Exception:
                disconnected.append(connection_id)

        for connection_id in disconnected:
            self.disconnect(user_id, connection_id)

    async def join_group(self, group_id, user_id):

        self.groups[group_id].add(user_id)

    def leave_group(self, group_id, user_id):

        self.groups[group_id].discard(user_id)

        if not self.groups[group_id]:
            self.groups.pop(group_id, None)

    async def send_to_group(self, group_id, message):

        users = self.groups.get(group_id, set())

        for user_id in list(users):

            await self.send_to_user(user_id, message)
