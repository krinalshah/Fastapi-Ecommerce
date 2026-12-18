1. .env

2. redis_manager.py
    # methods
    1. connect
        decode_responses=True   # Convert bytes to string automatically
    2. publish
        Publisher only one.
    3. subscribe
        Can one channel have multiple subscribers?
        -> Yes!
        For example:
        - Application A publishes to notifications.
        - Application B subscribes to notifications.
        - Application C also subscribes to notifications.

        Remember:
        - publish(channel, message) → Send data to a channel.
        - subscribe(channel) → Listen to an exact channel.
        - psubscribe(pattern) → Listen to channels matching a pattern.
    4. lisen
    5. close

3. connect_manager.py
    connect
    disconnect
    send_to_user
    join_group
    leave_group
    send_to_group

4. websocket.py
    redis_listener
    lifespan
    websocket_endpoint

5. client.py

    