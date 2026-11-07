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


class RequestSummaryResponse(BaseModel):
    id: int
    ticket: str
    student_name: str
    document_type: str
    status: str
    study_year: str | None
    submitted_at: datetime
    next_status: str | None
    can_reject: bool = False
    rejection_reason: str | None = None
    can_edit: bool = False
    can_upload_final: bool = False
    archived: bool = False


class StatusChangeResponse(BaseModel):
    old_status: str | None
    new_status: str
    changed_at: datetime
    # "etudiant", "agent", "responsable", ou "systeme" pour un changement automatique.
    author_role: str


class AttachmentResponse(BaseModel):
    id: int
    kind: str
    filename: str
    content_type: str
    size: int
    uploaded_at: datetime
    deleted_at: datetime | None


class RequestDetailResponse(RequestSummaryResponse):
    history: list[StatusChangeResponse]
    attachments: list[AttachmentResponse]


class ChangeStatusBody(BaseModel):
    status: str = Field(max_length=20)


class RejectBody(BaseModel):
    reason: str = Field(max_length=2000)
