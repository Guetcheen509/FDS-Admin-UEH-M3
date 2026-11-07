from datetime import datetime

from pydantic import BaseModel


class MessageResponse(BaseModel):
    id: int
    author_role: str
    mine: bool
    body: str
    created_at: datetime


class MessagesResponse(BaseModel):
    messages: list[MessageResponse]
    can_write: bool


class PostMessageBody(BaseModel):
    body: str
