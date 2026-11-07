"""Évaluation de satisfaction (US-024)."""

from fastapi import APIRouter, Depends, status

from app.api.v1.deps import get_current_user, get_rating_repository, get_request_repository
from app.api.v1.dto.dto_ratings import RateBody, RatingResponse, RatingStateResponse
from app.bll import bll_ratings
from app.dal.dal_ratings import RatingRepository
from app.dal.dal_requests import RequestRepository

router = APIRouter(tags=["satisfaction"])


def _state(repo, ratings, user, request_id) -> RatingStateResponse:
    rating, can_rate = bll_ratings.get_rating(repo, ratings, user, request_id)
    return RatingStateResponse(
        rating=RatingResponse(score=rating.score, comment=rating.comment, created_at=rating.created_at) if rating else None,
        can_rate=can_rate,
    )


@router.get("/requests/{request_id}/rating", response_model=RatingStateResponse)
def get_rating(
    request_id: int,
    repo: RequestRepository = Depends(get_request_repository),
    ratings: RatingRepository = Depends(get_rating_repository),
    user=Depends(get_current_user),
):
    return _state(repo, ratings, user, request_id)


@router.post("/requests/{request_id}/rating", response_model=RatingStateResponse, status_code=status.HTTP_201_CREATED)
def post_rating(
    request_id: int,
    body: RateBody,
    repo: RequestRepository = Depends(get_request_repository),
    ratings: RatingRepository = Depends(get_rating_repository),
    user=Depends(get_current_user),
):
    bll_ratings.rate_request(repo, ratings, user, request_id, body.score, body.comment)
    return _state(repo, ratings, user, request_id)
