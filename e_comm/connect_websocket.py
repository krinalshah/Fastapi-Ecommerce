class ConnectionManager:

    def __init__(self):
        self.groups = {}

    # Connect user
    async def connect(self, group_id, user_id, websocket):

        await websocket.accept()

        if group_id not in self.groups:
            self.groups[group_id] = {}

        if user_id not in self.groups[group_id]:
            self.groups[group_id][user_id] = set()

        # Add device connection
        self.groups[group_id][user_id].add(websocket)

        print(f"{user_id} joined {group_id}")

    # Disconnect user device
    def disconnect(self, group_id, user_id, websocket):

        if group_id in self.groups:

            if user_id in self.groups[group_id]:

                self.groups[group_id][user_id].discard(websocket)

                # Remove user if no devices remain in this group
                if not self.groups[group_id][user_id]:
                    del self.groups[group_id][user_id]

            # Remove empty group
            if not self.groups[group_id]:
                del self.groups[group_id]

    # Send message to group
    async def broadcast(self, group_id, message):

        if group_id not in self.groups:
            return

        for user_id, connections in self.groups[group_id].items():

            for websocket in list(connections):

                await websocket.send_text(message)