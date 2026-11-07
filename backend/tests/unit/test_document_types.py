from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app.bll import bll_document_types, bll_requests
from app.core.exceptions import (
    DelayDaysError,
    DocumentTypeLabelError,
    DocumentTypeLabelUsedError,
    DocumentTypeMissingError,
    DocumentTypeNotFoundError,
    ForbiddenError,
)
from app.dal.dal_document_types import DocumentTypeRepository
from app.dal.dal_requests import RequestRepository
from app.entities.ent_request import DocumentTypeChanges
from app.main import app
from tests.conftest import auth_headers, card_files, card_upload

client = TestClient(app)
URL = "/api/v1/admin/document-types"


@pytest.fixture
def types(db_session):
    return DocumentTypeRepository(db_session)


def test_responsable_lists_all_types_even_inactive(types, responsable):
    bll_document_types.update_document_type(types, responsable, 3, DocumentTypeChanges(active=False))
    listed = bll_document_types.list_document_types(types, responsable)
    assert [(t.id, t.active) for t in listed] == [(1, True), (2, True), (3, False)]


@pytest.mark.parametrize("who", ["agent", "student"])
def test_only_the_responsable_manages_types(types, request, who):
    actor = request.getfixturevalue(who)
    with pytest.raises(ForbiddenError):
        bll_document_types.list_document_types(types, actor)
    with pytest.raises(ForbiddenError):
        bll_document_types.create_document_type(types, actor, "Diplôme")
    with pytest.raises(ForbiddenError):
        bll_document_types.update_document_type(types, actor, 1, DocumentTypeChanges(delay_days=3))


def test_create_with_default_delay_and_cleaned_label(types, responsable):
    created = bll_document_types.create_document_type(types, responsable, "  Copie   de diplôme ")
    assert (created.label, created.delay_days, created.requires_study_year, created.active) == ("Copie de diplôme", 8, False, True)


@pytest.mark.parametrize("label", ["", " ", "x", "y" * 101])
def test_label_length_is_checked(types, responsable, label):
    with pytest.raises(DocumentTypeLabelError):
        bll_document_types.create_document_type(types, responsable, label)


@pytest.mark.parametrize("delay", [0, -1, 366, True])
def test_delay_range_is_checked(types, responsable, delay):
    with pytest.raises(DelayDaysError):
        bll_document_types.create_document_type(types, responsable, "Diplôme", delay)
    with pytest.raises(DelayDaysError):
        bll_document_types.update_document_type(types, responsable, 1, DocumentTypeChanges(delay_days=delay))


def test_label_is_unique_without_case(types, responsable):
    with pytest.raises(DocumentTypeLabelUsedError):
        bll_document_types.create_document_type(types, responsable, "ATTESTATION")
    with pytest.raises(DocumentTypeLabelUsedError):
        bll_document_types.update_document_type(types, responsable, 1, DocumentTypeChanges(label="attestation"))
    renamed = bll_document_types.update_document_type(types, responsable, 2, DocumentTypeChanges(label="attestation"))
    assert renamed.label == "attestation"


def test_unknown_type_is_404(types, responsable):
    with pytest.raises(DocumentTypeMissingError):
        bll_document_types.update_document_type(types, responsable, 999, DocumentTypeChanges(active=False))


def test_disabled_type_leaves_the_form_but_existing_requests_stay(types, responsable, student, db_session):
    repo = RequestRepository(db_session)
    created = bll_requests.submit_request(repo, student, 2, None, card=card_upload())
    bll_document_types.update_document_type(types, responsable, 2, DocumentTypeChanges(active=False))
    assert 2 not in [t.id for t in bll_requests.list_document_types(repo)]
    with pytest.raises(DocumentTypeNotFoundError):
        bll_requests.submit_request(repo, student, 2, None, card=card_upload())
    assert repo.get_view(created.id).document_type_label == "Attestation"


def test_new_delay_does_not_move_existing_deadlines(types, responsable, student, db_session):
    repo = RequestRepository(db_session)
    before = bll_requests.submit_request(repo, student, 2, None, card=card_upload())
    bll_document_types.update_document_type(types, responsable, 2, DocumentTypeChanges(delay_days=30))
    after = bll_requests.submit_request(repo, student, 2, None, card=card_upload())
    first = repo.get_view(before.id).request
    second = repo.get_view(after.id).request
    assert first.expected_expiry_at - first.submitted_at == timedelta(days=8)
    assert second.expected_expiry_at - second.submitted_at == timedelta(days=30)


# --- API ---


def test_api_rights(student, agent):
    assert client.get(URL).status_code == 401
    assert client.get(URL, headers=auth_headers(student)).status_code == 403
    assert client.post(URL, json={"label": "Diplôme"}, headers=auth_headers(agent)).status_code == 403


def test_api_create_update_and_form(responsable, student):
    h = auth_headers(responsable)
    created = client.post(URL, json={"label": "Diplôme", "delay_days": 15, "requires_study_year": False}, headers=h)
    assert created.status_code == 201
    type_id = created.json()["id"]
    assert client.post(URL, json={"label": "diplôme"}, headers=h).status_code == 409
    assert client.post(URL, json={"label": "Autre", "delay_days": 0}, headers=h).status_code == 422
    assert client.patch(f"{URL}/999", json={"active": False}, headers=h).status_code == 404
    form = client.get("/api/v1/document-types").json()
    assert any(t["id"] == type_id for t in form)
    patched = client.patch(f"{URL}/{type_id}", json={"active": False}, headers=h)
    assert patched.status_code == 200 and patched.json()["active"] is False
    assert all(t["id"] != type_id for t in client.get("/api/v1/document-types").json())
    refused = client.post("/api/v1/requests", data={"document_type_id": str(type_id)}, files=card_files(), headers=auth_headers(student))
    assert refused.status_code == 422
    assert len(client.get(URL, headers=h).json()) == 4
