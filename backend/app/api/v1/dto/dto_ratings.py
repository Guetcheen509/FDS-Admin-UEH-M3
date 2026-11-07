from datetime import datetime

from pydantic import BaseModel


class RatingResponse(BaseModel):
    score: int
    comment: str | None
    created_at: datetime


class RatingStateResponse(BaseModel):
    rating: RatingResponse | None
    can_rate: bool


class RateBody(BaseModel):
    score: int
    comment: str | None = None
