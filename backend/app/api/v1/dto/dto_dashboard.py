from datetime import datetime

from pydantic import BaseModel


class DashboardItemResponse(BaseModel):
    id: int
    ticket: str
    student_name: str
    document_type: str
    status: str
    submitted_at: datetime
    expected_expiry_at: datetime


class DashboardResponse(BaseModel):
    total: int
    by_status: dict[str, int]
    last_7_days: int
    last_30_days: int
    average_days_to_ready: float | None
    blocked: list[DashboardItemResponse]
    to_take: list[DashboardItemResponse]
