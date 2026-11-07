from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_lifecycle, bll_ratings, bll_requests, bll_search, bll_statistics
from app.core.exceptions import ForbiddenError
from app.dal.dal_ratings import RatingRepository
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import RequestStatus
from app.main import app
from tests.conftest import auth_headers, card_upload

client = TestClient(app)
S = RequestStatus
NOW = datetime(2026, 11, 20, 15, tzinfo=UTC)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


@pytest.fixture
def ratings(db_session):
    return RatingRepository(db_session)


@pytest.fixture
def data(repo, ratings, student, other_student, agent):
    """Cinq demandes du 2 au 18 novembre : deux remises notées 5 et 2, une bloquée, une expirée, une attestation soumise."""
    def submit(who, type_id, year, day):
        return bll_requests.submit_request(repo, who, type_id, year, now=datetime(2026, 11, day, 15, tzinfo=UTC), card=card_upload()).id

    def to(request_id, steps, day):
        for step in steps:
            bll_lifecycle.advance_request(repo, agent, request_id, step, now=datetime(2026, 11, day, 16, tzinfo=UTC))

    a = submit(student, 1, "MPC-II", 2)
    to(a, ["recue", "en_traitement", "prete"], 4)  # prête 2 jours après
    to(a, ["remise"], 5)
    b = submit(other_student, 1, "MPC-I", 3)
    to(b, ["recue", "en_traitement", "prete"], 7)  # prête 4 jours après
    to(b, ["remise"], 8)
    blocked = submit(student, 2, None, 4)
    to(blocked, ["recue"], 5)  # échéance le 12 : bloquée le 20
    expired = submit(other_student, 2, None, 5)
    bll_lifecycle.expire_overdue(repo, NOW)
    recent = submit(student, 2, None, 18)
    bll_ratings.rate_request(repo, ratings, student, a, 5, now=NOW)
    bll_ratings.rate_request(repo, ratings, other_student, b, 2, now=NOW)
    return {"a": a, "b": b, "blocked": blocked, "expired": expired, "recent": recent}


def stats(repo, ratings, actor, **criteria):
    return bll_statistics.build_statistics(repo, ratings, actor, bll_search.build_filters(repo, **criteria), NOW)


def test_whole_period(repo, ratings, responsable, data):
    s = stats(repo, ratings, responsable)
    assert s.total == 5
    assert (s.by_status[S.REMISE], s.by_status[S.RECUE], s.by_status[S.EXPIREE], s.by_status[S.SOUMISE]) == (2, 1, 1, 1)
    assert s.average_days_to_ready == pytest.approx(3.0, abs=0.1)
    assert s.late == 2
    assert (s.ratings, s.satisfied_percent) == (2, 50.0)


def test_by_type_and_period(repo, ratings, responsable, data):
    releves = stats(repo, ratings, responsable, document_type_id=1)
    assert (releves.total, releves.late, releves.satisfied_percent) == (2, 0, 50.0)
    early = stats(repo, ratings, responsable, start_day="2026-11-02", end_day="2026-11-02")
    assert (early.total, early.satisfied_percent) == (1, 100.0)
    late_month = stats(repo, ratings, responsable, start_day="2026-11-10")
    assert (late_month.total, late_month.ratings, late_month.satisfied_percent, late_month.average_days_to_ready) == (1, 0, None, None)


def test_only_the_responsable(repo, ratings, agent, student):
    for who in (agent, student):
        with pytest.raises(ForbiddenError):
            stats(repo, ratings, who)


def test_csv_has_figures_and_no_personal_data(repo, ratings, responsable, data, student):
    text = bll_statistics.to_csv(stats(repo, ratings, responsable))
    assert text.startswith("\ufeffIndicateur;Valeur\r\n")
    assert "Étudiants satisfaits (%);50,0" in text
    assert "Statut : Remise;2" in text
    lines = text.split("\r\n")
    header = lines.index("Ticket;Type de document;Statut;Soumise le;Prête le")
    assert len([l for l in lines[header + 1:] if l]) == 5
    assert student.email not in text and student.last_name not in text.split("Ticket")[1].replace("FDS-", "")
    assert "2026-11-02 10:00" in text  # 15 h UTC = 10 h à Port-au-Prince (heure d'hiver depuis le 1er novembre)


def test_api(repo, responsable, agent, data):
    h = auth_headers(responsable)
    body = client.get("/api/v1/statistics", params={"type": 1}, headers=h).json()
    assert body["total"] == 2 and body["satisfied_percent"] == 50.0
    assert client.get("/api/v1/statistics", headers=auth_headers(agent)).status_code == 403
    assert client.get("/api/v1/statistics", params={"from": "hier"}, headers=h).status_code == 422
    assert client.get("/api/v1/statistics").status_code == 401
    report = client.get("/api/v1/statistics.csv", params={"from": "2026-11-01", "to": "2026-11-30"}, headers=h)
    assert report.status_code == 200
    assert report.headers["content-type"].startswith("text/csv")
    assert 'filename="statistiques-fds-admin-2026-11-01-2026-11-30.csv"' in report.headers["content-disposition"]
    assert client.get("/api/v1/statistics.csv", headers=auth_headers(agent)).status_code == 403
