# Django Channels, WebSockets, and Redis

## Core concepts

-   **WebSocket:** Persistent, two-way connection between a client and
    the server.
-   **Consumer:** Handles a WebSocket connection and its events.
-   **Channel:** An individual message queue used internally by Django
    Channels.
-   **Channel layer:** Routes messages between channels/consumers.
-   **Group:** A named collection of channels used to broadcast events.

A WebSocket connection is not the same as a Channel: the WebSocket
connects the client to the server; the Channel is part of Channels'
internal messaging system.

## Why Redis is used

Django's in-memory channel layer works only within one process. It
cannot pass messages between separate worker processes or servers.

Redis provides a shared channel layer so workers can communicate:

1.  User A connects to Worker 1; User B connects to Worker 2.
2.  A sends a message.
3.  Worker 1 publishes an event through Redis.
4.  Worker 2 receives the event and sends it to B.

  Deployment                              Redis needed?
  --------------------------------------- ---------------
  One server, one worker process          No
  One server, multiple worker processes   Yes
  Multiple servers, multiple workers      Yes

Use Redis (or another shared channel-layer backend) whenever consumers
in different processes or servers must communicate.

## Example: group chat

Users A, B, and C join the Channels group `room_1`. When A sends a
message, the consumer can send an event to `room_1`; all channels in
that group receive it.

## Multiple connections per user

An application may track a user's active WebSocket connections by
device:

``` python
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
