"""
LiveKit token generator — issues access tokens for frontend clients.
"""
import os
import time
from fastapi import APIRouter
from livekit.api import AccessToken, VideoGrants

router = APIRouter(prefix="/api")


@router.post("/token")
def generate_token(room: str = "mechserve-room", identity: str = "customer"):
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")

    token = (
        AccessToken(api_key, api_secret)
        .with_identity(identity)
        .with_name(identity)
        .with_grants(VideoGrants(room_join=True, room=room))
        .to_jwt()
    )

    return {
        "token": token,
        "url": os.getenv("LIVEKIT_URL"),
        "room": room,
    }
