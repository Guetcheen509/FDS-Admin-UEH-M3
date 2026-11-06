import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.conftest import auth_headers, card_files

client = TestClient(app)


def test_document_types_are_public():
    response = client.get("/api/v1/document-types")
    assert response.status_code == 200
    assert response.json()[0] == {"id": 1, "label": "Relevé de notes", "delay_days": 8, "requires_study_year": True}


def test_study_years_are_public():
    response = client.get("/api/v1/study-years")
    assert response.status_code == 200
    assert response.json()[:2] == ["MPC-I", "MPC-II"] and len(response.json()) == 20


def test_submit_transcript_returns_201_and_ticket(student):
    response = client.post(
        "/api/v1/requests", data={"document_type_id": "1", "study_year": "MPC-II"}, files=card_files(), headers=auth_headers(student)
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "soumise"
    assert body["study_year"] == "MPC-II"
    assert body["ticket"].startswith("FDS-ET-") and body["ticket"].endswith("-001")


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ({"document_type_id": 42}, "Ce type de document n'existe pas ou n'est plus proposé."),
        ({"document_type_id": 1}, "Précisez l'année d'études concernée par ce document."),
        ({"document_type_id": 1, "study_year": "MPC-III"}, "Cette année d'études ne fait pas partie de la liste."),
        ({"document_type_id": 2, "study_year": "MPC-I"}, "Ce type de document ne concerne pas une année d'études."),
    ],
)
def test_business_errors_are_422_with_french_message(student, payload, message):
    form = {key: str(value) for key, value in payload.items()}
    response = client.post("/api/v1/requests", data=form, files=card_files(), headers=auth_headers(student))
    assert response.status_code == 422
    assert response.json() == {"detail": message}


def test_malformed_body_is_422(student):
    response = client.post("/api/v1/requests", data={"document_type_id": "abc"}, files=card_files(), headers=auth_headers(student))
    assert response.status_code == 422
