import os
import hmac
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Header, Request
import hashlib
import secrets
import time
import uuid

load_dotenv()

# might need to change logic
ADMIN_GROUP = "dna-air-admins"

def current_user(request: Request) -> dict:
    username = request.headers.get("x-authentik-username")
    if not username:
        raise HTTPException(status_code=401, detail="not authenticated")
    groups = request.headers.get("x-authentik-groups", "")
    return {
        "username": username,
        "email": request.headers.get("x-authentik-email"),
        "groups": [g for g in groups.split("|") if g],
    }

def require_admin(user: dict = Depends(current_user)) -> dict:
    if ADMIN_GROUP not in user["groups"]:
        raise HTTPException(status_code=403, detail="admin only")
    return user


def sha256(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(machine_id, token_ttl: int = 60):
    session_id = uuid.uuid4().hex
    
    session_attr = {
        "id": session_id,
        "machine_id": machine_id,
        "state": "pending",
        "token_expires": time.time() + token_ttl,
    }

    return session_attr
