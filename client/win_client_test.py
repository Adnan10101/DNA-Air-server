#!/home/dna/main/projects_lin/DNA_Air/.venv python3
import shutil
import subprocess
import sys
from urllib.parse import parse_qs, urlparse
import base64
from nacl.public import PrivateKey, SealedBox
import requests
import os, traceback

LOG = os.path.expanduser("~/.cache/dnacloud-handler.log")

def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(msg + "\n")

SERVER = "http://10.8.0.3:5005"   

if len(sys.argv) < 2:
    raise SystemExit("usage: client.py <dnacloud://connect?token=... | token>")

arg = sys.argv[1]
if arg.startswith("dnacloud://"):
    token = parse_qs(urlparse(arg).query).get("token", [""])[0]
else:
    token = arg                    

if not token:
    log("no token found in argument")
    raise SystemExit("no token found in argument")

try:
    key = PrivateKey.generate()
    pub_b64 = base64.b64encode(bytes(key.public_key)).decode()

    resp = requests.post(
        f"{SERVER}/sessions/redeem",
        json={"token": token, "client_public_key": pub_b64},
        timeout=15,
    )
    if resp.status_code != 200:
        log(f"redeem failed: {resp.status_code} {resp.text}")
        raise SystemExit(1)

    session = resp.json()
    address = session["connection"]["ip_addr"]

    sealed = base64.b64decode(session["res"])
    password = SealedBox(key).decrypt(sealed).decode()

    rustdesk = shutil.which("rustdesk") or r"C:\Users\moham\Downloads\rustdesk-1.5.3-x86_64.exe"
    subprocess.Popen([rustdesk, "--connect", address, "--password", password])
    log("launched rustdesk")
except Exception:
    log(traceback.format_exc())
    raise