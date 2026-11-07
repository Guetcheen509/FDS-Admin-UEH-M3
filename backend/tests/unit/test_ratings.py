from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_lifecycle, bll_ratings, bll_requests
from app.core.exceptions import (
    ForbiddenError,
    InvalidScoreError,
    RatingCommentTooLongError,
    RatingNotAllowedError,
    RequestNotFoundError,
)
from app.dal.dal_ratings import RatingRepository
from app.dal.dal_requests import RequestRepository
from app.entities.ent_request import Rating
from app.main import app
from tests.conftest import auth_headers, card_upload

client = TestClient(app)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


@pytest.fixture
def ratings(db_session):
    return RatingRepository(db_session)


def _remise(repo, student, agent, days_ago: int = 0) -> int:
    at = datetime.now(UTC) - timedelta(days=days_ago)
    request_id = bll_requests.submit_request(repo, student, 2, None, now=at, card=card_upload()).id
    for step in ("recue", "en_traitement", "prete", "remise"):
        bll_lifecycle.advance_request(repo, agent, request_id, step, now=at)
    return request_id


def test_student_rates_once(repo, ratings, student, agent):
    request_id = _remise(repo, student, agent)
    rating = bll_ratings.rate_request(repo, ratings, student, request_id, 5, "  Rapide et clair.  ")
    assert (rating.score, rating.comment) == (5, "Rapide et clair.")
    with pytest.raises(RatingNotAllowedError, match="déjà"):
        bll_ratings.rate_request(repo, ratings, student, request_id, 4)
    assert bll_ratings.get_rating(repo, ratings, student, request_id) == (rating, False)


def test_comment_is_optional(repo, ratings, student, agent):
    assert bll_ratings.rate_request(repo, ratings, student, _remise(repo, student, agent), 3, "   ").comment is None


@pytest.mark.parametrize("steps", [[], ["recue"], ["recue", "en_traitement", "prete"]])
def test_only_after_remise(repo, ratings, student, agent, steps):
    request_id = bll_requests.submit_request(repo, student, 2, None, card=card_upload()).id
    for step in steps:
        bll_lifecycle.advance_request(repo, agent, request_id, step)
    with pytest.raises(RatingNotAllowedError, match="remis"):
        bll_ratings.rate_request(repo, ratings, student, request_id, 5)


def test_not_on_an_archive(repo, ratings, student, agent):
    with pytest.raises(RatingNotAllowedError, match="archivée"):
        bll_ratings.rate_request(repo, ratings, student, _remise(repo, student, agent, days_ago=200), 5)


@pytest.mark.parametrize("score", [0, 6, -1, True, "5"])
def test_score_bounds(repo, ratings, student, agent, score):
    with pytest.raises(InvalidScoreError):
        bll_ratings.rate_request(repo, ratings, student, _remise(repo, student, agent), score)


def test_comment_limit(repo, ratings, student, agent):
    with pytest.raises(RatingCommentTooLongError):
        bll_ratings.rate_request(repo, ratings, student, _remise(repo, student, agent), 4, "x" * 501)


def test_rights(repo, ratings, student, other_student, agent, responsable):
    request_id = _remise(repo, student, agent)
    for staff in (agent, responsable):
        with pytest.raises(ForbiddenError):
            bll_ratings.rate_request(repo, ratings, staff, request_id, 5)
    with pytest.raises(RequestNotFoundError):
        bll_ratings.rate_request(repo, ratings, other_student, request_id, 5)
    bll_ratings.rate_request(repo, ratings, student, request_id, 2)
    assert bll_ratings.get_rating(repo, ratings, agent, request_id)[0].score == 2


def test_satisfied_means_4_or_5():
    at = datetime.now(UTC)
    assert [bll_ratings.is_satisfied(Rating(1, s, None, at)) for s in range(1, 6)] == [False, False, False, True, True]


def test_api(repo, student, agent, other_student):
    request_id = _remise(repo, student, agent)
    url = f"/api/v1/requests/{request_id}/rating"
    assert client.get(url, headers=auth_headers(student)).json() == {"rating": None, "can_rate": True}
    assert client.get(url, headers=auth_headers(agent)).json()["can_rate"] is False
    assert client.post(url, json={"score": 9}, headers=auth_headers(student)).status_code == 422
    assert client.post(url, json={"score": 5}, headers=auth_headers(agent)).status_code == 403
    assert client.post(url, json={"score": 5}, headers=auth_headers(other_student)).status_code == 404
    created = client.post(url, json={"score": 4, "comment": "Bien"}, headers=auth_headers(student))
    assert created.status_code == 201 and created.json()["rating"]["score"] == 4 and created.json()["can_rate"] is False
    assert client.post(url, json={"score": 5}, headers=auth_headers(student)).status_code == 409
    assert client.get(url).status_code == 401
