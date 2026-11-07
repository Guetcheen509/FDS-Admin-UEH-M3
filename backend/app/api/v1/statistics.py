"""Statistiques et rapport CSV du responsable (US-025)."""

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Response

from app.api.v1.deps import get_current_user, get_rating_repository, get_request_repository
from app.api.v1.dto.dto_statistics import StatisticsResponse
from app.api.v1.requests import expire_and_notify
from app.bll import bll_search, bll_statistics
from app.dal.dal_email import get_email_sender
from app.dal.dal_ratings import RatingRepository
from app.dal.dal_requests import RequestRepository

router = APIRouter(tags=["statistiques"])


def _compute(background, sender, repo, ratings, user, type, start, end):
    bll_statistics.require_access(user)  # 403 avant toute écriture
    filters = bll_search.build_filters(repo, type, None, start, end)
    expire_and_notify(background, sender, repo)
    return bll_statistics.build_statistics(repo, ratings, user, filters)


@router.get("/statistics", response_model=StatisticsResponse)
def get_statistics(
    background: BackgroundTasks,
    type: int | None = None,
    start: str | None = Query(default=None, alias="from"),
    end: str | None = Query(default=None, alias="to"),
    repo: RequestRepository = Depends(get_request_repository),
    ratings: RatingRepository = Depends(get_rating_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    stats = _compute(background, sender, repo, ratings, user, type, start, end)
    return StatisticsResponse(
        total=stats.total,
        by_status={s.value: n for s, n in stats.by_status.items()},
        average_days_to_ready=stats.average_days_to_ready,
        late=stats.late,
        ratings=stats.ratings,
        satisfied_percent=stats.satisfied_percent,
    )


@router.get("/statistics.csv")
def get_statistics_csv(
    background: BackgroundTasks,
    type: int | None = None,
    start: str | None = Query(default=None, alias="from"),
    end: str | None = Query(default=None, alias="to"),
    repo: RequestRepository = Depends(get_request_repository),
    ratings: RatingRepository = Depends(get_rating_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    stats = _compute(background, sender, repo, ratings, user, type, start, end)
    name = f"statistiques-fds-admin-{start or 'debut'}-{end or 'aujourdhui'}.csv"
    return Response(
        content=bll_statistics.to_csv(stats),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"},
    )
