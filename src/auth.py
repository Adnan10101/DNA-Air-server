import os
import hmac
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Header
import hashlib
import secrets
import time
import uuid

load_dotenv()

# might need to change logic
API_KEY = os.environ.get("DNA_API_KEY") 
if not API_KEY:
    raise SystemExit("Set DNA_API_KEY first.")


def require_key(key: str):
    if not hmac.compare_digest(key, API_KEY):
        raise HTTPException(status_code=401, detail="unauthorized")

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
