import sys, traceback
_DBG = r"D:\Project\DNA_Air_client_win\handler-ran.txt"
open(_DBG, "w").write(f"ran: python={sys.executable} argv={sys.argv!r}\n")
def _hook(*exc):
    open(_DBG, "a").write("".join(traceback.format_exception(*exc)) + "\n")
sys.excepthook = _hook
import base64, getpass, os, shutil, subprocess, sys, traceback
from urllib.parse import parse_qs, urlparse

import requests
from nacl.public import PrivateKey, SealedBox

LOG = os.path.expanduser("D:\Project\DNA_Air_client_win\dnacloud-handler.log")
SERVER = "https://air.dna-server.com"
SERVICE = "dnacloud"

def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w") as f:
        f.write(msg + "\n")



if len(sys.argv) < 2:
    raise SystemExit("usage: client.py <setup | dnacloud://connect?token=... | token>")


arg = sys.argv[1]
token = parse_qs(urlparse(arg).query).get("token", [""])[0] if arg.startswith("dnacloud://") else arg
if not token:
    log("no token found in argument")
    raise SystemExit("no token found in argument")

AUTH_USER = ""            
AUTH_PASSWORD = "" 

try:
    #user, pw = get_credentials()
    key = PrivateKey.generate()
    pub_b64 = base64.b64encode(bytes(key.public_key)).decode()

    resp = requests.post(
        f"{SERVER}/sessions/redeem",
        json={"token": token, "client_public_key": pub_b64},
        #auth=(user, pw),            # HTTP Basic: authentik username + app password
        auth = (AUTH_USER, AUTH_PASSWORD),
        timeout=15,
        allow_redirects=False,      # a redirect here means authentik rejected the login
    )
    if resp.is_redirect:
        log("auth failed: redirected to login (bad credentials or user not allowed)")
        raise SystemExit(1)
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