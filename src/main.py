from fastapi import Depends, FastAPI, HTTPException, Header
import uvicorn
import base64
import secrets
import time
from src.auth import (
    require_key,
    create_session,
    sha256,
)
from src.agent import (
    agent_handler,
)
from src.schema import (
    ReedemToken
)


app = FastAPI(title="DNA Air")


# hardcoded stuff, will change later
MACHINES = [
    {"id": "1234", "name": "laptop non gpu","ip":"10.8.0.2","engine":"terminal"}, 
    {"id": "4567", "name": "laptop gpu","ip":"10.8.0.3","engine":"rustdesk"}
]

TOKEN_TTL_S = 180
sessions = {} 

# sessions = {
#     "sess1": {
#         "id": "sess1",
#         "machine_id": "4567",
#         "state": "pending",
#         "token_expires": time.time() + 3600,   # valid for an hour from server start
#     }
# }



pending_tokens = {} 
#pending_tokens = {sha256("aaa"): "sess1"}

@app.get("/workstation")
def get_machines():
    return MACHINES

@app.post("/workstation/{machine_id}/sessions")
def create_session_for_machine(machine_id: str, x_api_key: str = Header(default="")):
    require_key(x_api_key)
    
    machine = next((m for m in MACHINES if m["id"] == machine_id), None)

    curr_session_attr = create_session(machine_id, TOKEN_TTL_S)
    token = secrets.token_urlsafe(32)
    hashed = sha256(token)

    sessions[curr_session_attr["id"]] = curr_session_attr
    pending_tokens[hashed] = curr_session_attr["id"]
    
    return {
        # "session_id": curr_session_attr["id"],
        # "machine_id": machine["id"],
        # "expires_in": TOKEN_TTL_S,
        "url": f"dnacloud://connect?token={token}",
    }

@app.post("/sessions/redeem")
def redeem_token(body: ReedemToken):
    session_id = pending_tokens.pop(sha256(body.token), None)
    s = sessions.get(session_id) if session_id else None
    
    if s is None:
        raise HTTPException(status_code=401, detail = 'No active session')

    if s['state'] != 'pending' or s['token_expires'] < time.time():
        raise HTTPException(status_code=401, details = 'invalid or expire token')

    s["state"] = "active"
    machine = next((m for m in MACHINES if m["id"] == s['machine_id']), None)
    
    res = agent_handler(body.client_public_key)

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
if __name__ == "__main__":
    uvicorn.run(app, host='10.8.0.3', port=5005)