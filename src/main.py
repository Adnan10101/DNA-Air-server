from fastapi import Depends, FastAPI, HTTPException, Header
import base64
import secrets
import grpc
import time
from src.auth import (
    create_session,
    sha256,
    current_user,
    require_admin
)
from src.agent import (
    agent_handler,
)
from src.schema import (
    ReedemToken
)


app = FastAPI(title="DNA Air", dependencies=[Depends(current_user)])


# hardcoded stuff, will change later
MACHINES = [
    {"id": "1234", "name": "laptop non gpu","ip":"10.8.0.2","engine":"terminal"}, 
    {"id": "4567", "name": "laptop gpu","ip":"10.8.0.3","engine":"rustdesk"}
]

# will change later
TOKEN_TTL_S = 180
sessions = {} 
pending_tokens = {} 


@app.get("/curr_user")
def current_user_info(user: dict = Depends(current_user)):
    return user



@app.get("/workstation")
def get_machines(user: dict = Depends(current_user)):
    return MACHINES

@app.post("/workstation/{machine_id}/sessions")
def create_session_for_machine(machine_id: str, user: dict = Depends(current_user)):
    machine = next((m for m in MACHINES if m["id"] == machine_id), None)
    if machine is None:
        raise HTTPException(status_code=404, detail="unknown machine")

    curr_session_attr = create_session(machine_id, TOKEN_TTL_S)
    curr_session_attr["owner"] = user["username"]
    token = secrets.token_urlsafe(32)
    sessions[curr_session_attr["id"]] = curr_session_attr
    pending_tokens[sha256(token)] = curr_session_attr["id"]
    
    return {
        "url": f"dnacloud://connect?token={token}"
    }

@app.post("/sessions/redeem")
def redeem_token(body: ReedemToken, user: dict = Depends(current_user)):
    hashed = sha256(body.token)
    session_id = pending_tokens.get(hashed)          # peek, don't consume yet
    s = sessions.get(session_id) if session_id else None
    if s is None:
        raise HTTPException(status_code=401, detail="No active session")
    if s["owner"] != user["username"]:
        raise HTTPException(status_code=403, detail="token belongs to another user")
    pending_tokens.pop(hashed, None)                 # consume after the owner check

    if s["state"] != "pending" or s["token_expires"] < time.time():
        raise HTTPException(status_code=401, detail="invalid or expired token")

    s["state"] = "active"
    machine = next((m for m in MACHINES if m["id"] == s['machine_id']), None)

    try:
        res = agent_handler(body.client_public_key, machine["ip"])
    except grpc.RpcError as e:
        print(f"agent call failed: {e.code()} {e.details()}", flush=True)
        raise HTTPException(status_code=502, detail="agent unreachable")

    return {
        "session_id": s,
        "machine_name": machine["name"],
        "connection": {
            "ip_addr":machine["ip"],
            "engine":machine["engine"]
        },
        "res":  base64.b64encode(res).decode(),
    }

# need to change hardcoded stuff 
# import uvicorn
# if __name__ == "__main__":
#     uvicorn.run(app, host='10.8.0.3', port=5005)