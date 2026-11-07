from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_lifecycle, bll_messages, bll_notifications, bll_requests
from app.core.exceptions import (
    ArchivedRequestError,
    EmptyMessageError,
    ForbiddenError,
    MessageTooLongError,
    RequestNotFoundError,
)
from app.dal.dal_messages import MessageRepository
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import Role
from app.main import app
from tests.conftest import auth_headers, card_upload
from tests.unit.test_notifications import capture  # noqa: F401 — fixture partagée

client = TestClient(app)


@pytest.fixture
def repo(db_session):
    return RequestRepository(db_session)


@pytest.fixture
def messages(db_session):
    return MessageRepository(db_session)


@pytest.fixture
def request_id(repo, student):
    return bll_requests.submit_request(repo, student, 2, None, card=card_upload()).id


def test_student_and_agent_write_in_order(repo, messages, student, agent, request_id):
    t0 = datetime(2026, 11, 7, 12, tzinfo=UTC)
    assert bll_messages.post_message(repo, messages, student, request_id, "  Bonjour ?  ", now=t0) is None
    notified = bll_messages.post_message(repo, messages, agent, request_id, "Votre carte est floue.", now=t0 + timedelta(minutes=5))
    assert notified.request.id == request_id
    thread = bll_messages.list_messages(repo, messages, student, request_id)
    assert [(m.author_role, m.body) for m in thread] == [(Role.ETUDIANT, "Bonjour ?"), (Role.AGENT, "Votre carte est floue.")]


def test_responsable_reads_but_does_not_write(repo, messages, student, responsable, request_id):
    bll_messages.post_message(repo, messages, student, request_id, "Question")
    assert len(bll_messages.list_messages(repo, messages, responsable, request_id)) == 1
    with pytest.raises(ForbiddenError):
        bll_messages.post_message(repo, messages, responsable, request_id, "Non")


def test_other_student_neither_reads_nor_writes(repo, messages, other_student, request_id):
    with pytest.raises(RequestNotFoundError):
        bll_messages.list_messages(repo, messages, other_student, request_id)
    with pytest.raises(RequestNotFoundError):
        bll_messages.post_message(repo, messages, other_student, request_id, "Coucou")


@pytest.mark.parametrize("body, error", [("", EmptyMessageError), ("   ", EmptyMessageError), (None, EmptyMessageError), ("x" * 1001, MessageTooLongError)])
def test_body_rules(repo, messages, student, request_id, body, error):
    with pytest.raises(error):
        bll_messages.post_message(repo, messages, student, request_id, body)


def test_exactly_1000_characters_is_fine(repo, messages, student, request_id):
    bll_messages.post_message(repo, messages, student, request_id, "x" * 1000)


def test_final_request_still_open_but_archive_is_closed(repo, messages, student, agent):
    at = datetime.now(UTC) - timedelta(days=200)
    old = bll_requests.submit_request(repo, student, 2, None, now=at, card=card_upload()).id
    bll_lifecycle.advance_request(repo, agent, old, "recue", now=at)
    bll_lifecycle.reject_request(repo, agent, old, "Carte illisible", now=at)
    with pytest.raises(ArchivedRequestError):
        bll_messages.post_message(repo, messages, student, old, "Et maintenant ?")
    recent = bll_requests.submit_request(repo, student, 2, None, card=card_upload()).id
    bll_lifecycle.advance_request(repo, agent, recent, "recue")
    bll_lifecycle.reject_request(repo, agent, recent, "Carte illisible")
    bll_messages.post_message(repo, messages, student, recent, "Je renvoie une carte lisible.")


def test_can_write(student, agent, responsable):
    assert bll_messages.can_write(student, False) and bll_messages.can_write(agent, False)
    assert not bll_messages.can_write(responsable, False)
    assert not bll_messages.can_write(agent, True)


def test_email_never_contains_the_message():
    from tests.unit.test_rich_emails import _view

    email = bll_notifications.new_message_email(_view())
    assert email.subject.endswith(": nouveau message")
    assert "/mes-demandes?demande=42" in email.body
    assert bll_notifications.new_message_email(_view(email="")) is None


# --- API ---


def test_api_thread_and_emails(student, agent, responsable, request_id, capture):  # noqa: F811
    url = f"/api/v1/requests/{request_id}/messages"
    capture.sent.clear()
    first = client.post(url, json={"body": "Où en est ma demande ?"}, headers=auth_headers(student))
    assert first.status_code == 201 and capture.sent == []
    second = client.post(url, json={"body": "Secret : votre carte est floue"}, headers=auth_headers(agent))
    assert second.status_code == 201
    assert [e.subject.rsplit(" : ", 1)[1] for e in capture.sent] == ["nouveau message"]
    assert "floue" not in capture.sent[0].body
    thread = client.get(url, headers=auth_headers(student)).json()
    assert [(m["author_role"], m["mine"]) for m in thread["messages"]] == [("etudiant", True), ("agent", False)]
    assert thread["can_write"] is True
    assert client.get(url, headers=auth_headers(responsable)).json()["can_write"] is False


def test_api_errors(student, other_student, responsable, request_id):
    url = f"/api/v1/requests/{request_id}/messages"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=auth_headers(other_student)).status_code == 404
    assert client.post(url, json={"body": "x"}, headers=auth_headers(responsable)).status_code == 403
    assert client.post(url, json={"body": " "}, headers=auth_headers(student)).status_code == 422
    assert client.post(url, json={"body": "x" * 1001}, headers=auth_headers(student)).status_code == 422
