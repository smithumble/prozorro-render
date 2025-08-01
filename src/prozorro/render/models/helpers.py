from pydantic import BaseModel


class PingResponse(BaseModel):
    text: str


class VersionResponse(BaseModel):
    api_version: str
