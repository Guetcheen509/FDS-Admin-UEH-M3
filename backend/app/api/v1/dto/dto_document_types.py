from pydantic import BaseModel


class AdminDocumentTypeResponse(BaseModel):
    id: int
    label: str
    delay_days: int
    requires_study_year: bool
    active: bool


class CreateDocumentTypeBody(BaseModel):
    label: str
    delay_days: int = 8
    requires_study_year: bool = False


class UpdateDocumentTypeBody(BaseModel):
    label: str | None = None
    delay_days: int | None = None
    requires_study_year: bool | None = None
    active: bool | None = None
