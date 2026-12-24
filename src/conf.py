from dotenv import load_dotenv
import os
import json


load_dotenv()

TOKEN_TTL_S = os.getenv("TOKEN_TTL_S", 180)
MACHINES = json.loads(os.environ["MACHINES"])           
AGENT_TOKENS = json.loads(os.environ["AGENT_TOKENS"])   
ADMIN_GROUP = os.getenv("ADMIN_GROUP")

_missing = [m["id"] for m in MACHINES if m["id"] not in AGENT_TOKENS]
if _missing:
    raise SystemExit(f"no agent token for machines: {_missing}")



