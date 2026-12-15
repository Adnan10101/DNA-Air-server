from pydantic import BaseModel

class ReedemToken(BaseModel):
    token: str
    client_public_key: str

