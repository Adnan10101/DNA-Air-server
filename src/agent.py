import grpc
from src import agent_pb2, agent_pb2_grpc
import base64

# class Agent:
#     def __init__(self):
#         pass

#     def StartSession(self):
#         pass

#     def EndSession(self):
#         pass


def agent_handler(client_public_key: str):
    pub_bytes = base64.b64decode(client_public_key, validate=True)
    with grpc.insecure_channel("127.0.0.1:9001") as channel:
        meta = (("authorization","Bearer test_token"),)
        stub = agent_pb2_grpc.AgentStub(channel)

        reply = stub.StartSession(agent_pb2.StartSessionReq(client_pubkey = pub_bytes))
        print("inside agent_handler pass:", reply.sealed_pass)
    return reply.sealed_pass

