import grpc
from src import agent_pb2, agent_pb2_grpc
import base64
import os
from src.conf import AGENT_TOKENS



def agent_handler(client_public_key: str, agent_addr: str, agent_port):
    pub_bytes = base64.b64decode(client_public_key, validate=True)
    meta = (("authorization", f"Bearer {AGENT_TOKENS}"),)
    with grpc.insecure_channel(f"{agent_addr}:{agent_port}") as channel:
        stub = agent_pb2_grpc.AgentStub(channel)
        reply = stub.StartSession(
            agent_pb2.StartSessionReq(client_pubkey=pub_bytes),
            metadata=meta,
            timeout=10,
        )
    return reply.sealed_pass