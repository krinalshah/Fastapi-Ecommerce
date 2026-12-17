# Group Messaging with FastAPI WebSockets
## One-to-one, one-to-many, group chats, and multiple devices

This guide explains a company-style messaging architecture for an application similar to WhatsApp or Slack.

## 1. Requirements and the core idea

The system should support:

- One user chatting with one other user.
- One user sending a message to several users.
- Group conversations with multiple members.
- One user signed in on multiple devices (mobile, laptop, tablet).
- Delivery to every active device belonging to a recipient.
- Offline message retrieval when a device reconnects.

**Core principle:** WebSocket connections belong to devices, but messages belong to users or conversations. Do not build a separate messaging system for every device.

## 2. Understand the architecture

A typical architecture contains:

- **FastAPI WebSocket server** — handles live device connections.
- **Connection manager and message router** — tracks connections and routes messages.
- **Redis Pub/Sub** — communicates live events between multiple FastAPI server instances.
- **PostgreSQL** — permanently stores users, devices, conversations, members, and messages.

Keep these concepts separate:

| Concept | Meaning |
|---|---|
| User | A person using the application |
| Device connection | A WebSocket connection from one particular device |
| Room/group | A conversation containing one or more users |

For example, User A may have a mobile, laptop, and tablet WebSocket connection. User B may have a mobile and laptop connection. When A sends a message to B, the server should deliver it to all active devices belonging to B.

## 3. Manage connections by user and device

Use a connection manager with a nested mapping:

```python
active_connections = {
    "user_1": {
        "device_mobile": websocket1,
        "device_laptop": websocket2,
    },
    "user_2": {
        "device_mobile": websocket3,
    },
}
```

This structure makes it possible to:

- Send to one user (all of that user's active devices).
- Send to multiple users.
- Send to all members of a group.
- Remove one disconnected device without disconnecting the user's other devices.

## 4. Database structure

Use a common conversation model for private and group chats rather than creating separate message tables.

### Suggested tables

**users**
- `id`
- `name`
- `email`

**devices**
- `id`
- `user_id`
- `device_name`
- `last_seen`

**conversations**
- `id`
- `type` (`private` or `group`)
- `name`
- `created_at`

**conversation_members**
- `id`
- `conversation_id`
- `user_id`

**messages**
- `id`
- `conversation_id`
- `sender_id`
- `message`
- `created_at`

Example conversations:

| Conversation ID | Type | Members |
|---:|---|---|
| 101 | private | User A, User B |
| 102 | group | User A, B, C |
| 103 | group | User A, B, C, D |

The same `conversations` and `messages` tables support both private and group messaging.

## 5. FastAPI connection manager

The following is the central logic from the source material. It is an illustrative excerpt; the source text omitted some surrounding class and method lines, so this is not a complete, directly runnable application.

```python
# Store connections as:
# self.connections[user_id][device_id] = websocket

def disconnect(self, user_id: str, device_id: str):
    devices = self.connections.get(user_id)

    if devices:
        devices.pop(device_id, None)

        if not devices:
            self.connections.pop(user_id, None)

async def send_to_user(self, user_id: str, message: dict):
    devices = self.connections.get(user_id, {})

    for websocket in list(devices.values()):
        try:
            await websocket.send_json(message)
        except Exception:
            # Production code should log and clean up failed connections.
            pass

async def send_to_users(self, user_ids: list, message: dict):
    for user_id in user_ids:
        await self.send_to_user(user_id, message)

async def send_to_conversation(
    self,
    member_ids: list,
    sender_id: str,
    message: dict,
):
    for user_id in member_ids:
        if user_id != sender_id:
            await self.send_to_user(user_id, message)
```

A basic WebSocket endpoint follows this pattern:

```python
@app.websocket("/ws/{user_id}/{device_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: str,
    device_id: str,
):
    await manager.connect(user_id, device_id, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            # Validate and route the received message.
            print(data)
    except WebSocketDisconnect:
        manager.disconnect(user_id, device_id)
```

**Important production note:** authenticate the connection and derive the user identity from the verified token. Do not trust a client-supplied `user_id`.

## 6. Three messaging scenarios

### A. One-to-one messaging

User A sends a message to User B. The connection manager looks up B's active connections and sends to every device:

```python
await manager.send_to_user(
    "user_B",
    {
        "type": "new_message",
        "sender_id": "user_A",
        "message": "Hello User B!",
    },
)
```

One call reaches all connected devices belonging to User B.

### B. One-to-many messaging

User A sends a notification to Users B, C, and D:

```python
await manager.send_to_users(
    ["user_B", "user_C", "user_D"],
    {
        "type": "notification",
        "sender_id": "user_A",
        "message": "Company announcement!",
    },
)
```

Each recipient receives the message on all of their connected devices.

### C. Group messaging

Suppose conversation/group `101` contains Users A, B, C, and D. First fetch the member IDs from the database:

```python
member_ids = ["user_A", "user_B", "user_C", "user_D"]
```

Then broadcast to the members other than the sender:

```python
await manager.send_to_conversation(
    member_ids=member_ids,
    sender_id="user_A",
    message={
        "type": "group_message",
        "conversation_id": 101,
        "sender_id": "user_A",
        "message": "Hello everyone!",
    },
)
```

B, C, and D receive the message on all their active devices. The application may also send the message to A's other devices to keep the sender's sessions synchronized.

## 7. Use a common JSON message format

The frontend can send a consistent JSON envelope with a `type` and `conversation_id`.

Private message:

```json
{
  "type": "private_message",
  "conversation_id": 101,
  "message": "Hello"
}
```

Group message:

```json
{
  "type": "group_message",
  "conversation_id": 102,
  "message": "Hello everyone"
}
```

Company-wide notification:

```json
{
  "type": "broadcast",
  "message": "Company meeting at 5 PM"
}
```

The server should process each message in this order:

1. Receive JSON over WebSocket.
2. Validate the message type and payload.
3. Check the authenticated user's permission.
4. Fetch the conversation members.
5. Save the message in the database.
6. Deliver it to active devices.
7. Send a delivery acknowledgement.

## 8. Offline users and devices

Example: User B has a mobile device online and a laptop offline when User A sends a message.

The system should:

1. Save the message in PostgreSQL.
2. Deliver it immediately to B's online mobile device.
3. Keep the message in storage for the offline laptop.
4. When the laptop reconnects, fetch messages it has not yet received.

**WebSocket is for real-time delivery, not permanent storage.** Use PostgreSQL (or another persistent database) for message history and offline synchronization.

## 9. Multiple FastAPI servers and Redis

With multiple server instances, a user's WebSocket may be connected to a different process from the sender's connection.

For example:

- User A is connected to FastAPI Server 1.
- User B is connected to FastAPI Server 2.
- Server 1 cannot directly access Server 2's in-memory connection dictionary.

Redis Pub/Sub can carry an event between the servers:

1. Server 1 publishes the message event to Redis.
2. Server 2 receives the event.
3. Server 2 sends the message to B's connected devices.

Recommended roles:

| Technology | Responsibility |
|---|---|
| FastAPI WebSocket | Maintains real-time device connections |
| Connection manager | Tracks user-to-device connections within a server |
| Redis Pub/Sub | Relays live events between server instances |
| PostgreSQL | Stores users, groups, messages, and history |
| SQLAlchemy | Handles database operations |

FastAPI's in-memory connection-manager pattern works only within a single process. Redis helps coordinate multiple processes or servers.

**Reliability caveat:** Redis Pub/Sub is not a durable message queue. Persist the message first. For stronger delivery guarantees, consider an outbox pattern or a durable broker.

## 10. Production checklist

| Requirement | Recommended solution |
|---|---|
| Multiple devices | Map `user_id` → `device_id` → WebSocket |
| Private messaging | Use a conversation ID |
| Group messaging | Use a conversation-members table |
| Message history | Store messages in PostgreSQL |
| Offline messages | Synchronize from the database on reconnect |
| Multiple servers | Use Redis Pub/Sub for live event distribution |
| Authentication | Validate JWT during WebSocket connection |
| Duplicate messages | Assign a unique message ID |
| Delivery status | Track `sent`, `delivered`, and `read` |
| Disconnections | Remove only the disconnected device |
| Security | Verify conversation membership before sending |

Additional safeguards:

- Never trust `sender_id` from the frontend; derive it from the authenticated JWT.
- Verify that the sender is a member of the conversation.
- Use HTTPS/WSS in production.
- Persist messages before attempting live delivery.
- Remember that Redis Pub/Sub is not durable; use an outbox or durable broker if reliable event delivery is required.
- Add heartbeat/ping-pong and reconnect handling.
- Handle simultaneous connections and cleanup safely.

## 11. Suggested project structure

```text
app/
├── main.py
├── websocket/
│   ├── endpoint.py
│   ├── connection_manager.py
│   ├── message_handler.py
│   └── redis_manager.py
├── models/
│   ├── user.py
│   ├── device.py
│   ├── conversation.py
│   └── message.py
├── services/
│   ├── chat_service.py
│   ├── notification_service.py
│   └── message_service.py
├── repositories/
│   ├── user_repository.py
│   ├── conversation_repository.py
│   └── message_repository.py
└── database/
    └── session.py
```

## 12. Final mental model and implementation path

- **FastAPI WebSocket:** keeps real-time connections open with devices.
- **Connection manager:** knows which devices are connected for each user.
- **Redis:** communicates live events between multiple servers.
- **PostgreSQL:** stores users, groups, messages, and history.

A sensible implementation path is:

1. Start with FastAPI, a connection manager, and PostgreSQL.
2. Implement authenticated private messaging and multi-device delivery.
3. Add group conversations using the shared conversation model.
4. Add offline synchronization and delivery states.
5. Add Redis when deploying multiple FastAPI server instances.

The source material proposes a next implementation step: build a complete project with JWT authentication, SQLAlchemy, PostgreSQL, Redis, multiple devices, private chats, and group chats. The database choice was left open: PostgreSQL with SQLAlchemy or MongoDB with FastAPI.
