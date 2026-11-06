from datetime import datetime

from pydantic import BaseModel, Field


class DocumentTypeResponse(BaseModel):
    id: int
    label: str
    delay_days: int
    requires_study_year: bool


class SubmitRequestBody(BaseModel):
    document_type_id: int
    study_year: str | None = Field(default=None, max_length=10)


class SubmittedRequestResponse(BaseModel):
    id: int
    ticket: str
    status: str
    study_year: str | None
    submitted_at: datetime
