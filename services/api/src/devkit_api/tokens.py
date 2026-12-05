import time

import jwt


def mint_livekit_token(
    *,
    api_key: str,
    api_secret: str,
    room_name: str,
    identity: str,
    ttl_seconds: int,
) -> str:
    now = int(time.time())
    payload = {
        "iss": api_key,
        "sub": identity,
        "nbf": now,
        "exp": now + ttl_seconds,
        "video": {
            "room": room_name,
            "roomJoin": True,
            "canPublish": True,
            "canSubscribe": True,
        },
    }
    return jwt.encode(payload, api_secret, algorithm="HS256")


def mint_gateway_token(
    *,
    secret: str,
    session_id: str,
    ttl_seconds: int = 900,
) -> str:
    now = int(time.time())
    payload = {
        "sub": session_id,
        "scope": ["pty", "fs", "tests"],
        "iat": now,
        "exp": now + ttl_seconds,
    }
    return jwt.encode(payload, secret, algorithm="HS256")
