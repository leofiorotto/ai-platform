from pydantic import BaseModel


class SessionResponse(BaseModel):
    session_id: str
    messages: list[dict]
    message_count: int


class SessionDeleteResponse(BaseModel):
    session_id: str
    cleared: bool
