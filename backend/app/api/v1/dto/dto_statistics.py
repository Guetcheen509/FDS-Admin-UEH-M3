from pydantic import BaseModel


class StatisticsResponse(BaseModel):
    total: int
    by_status: dict[str, int]
    average_days_to_ready: float | None
    late: int
    ratings: int
    satisfied_percent: float | None
