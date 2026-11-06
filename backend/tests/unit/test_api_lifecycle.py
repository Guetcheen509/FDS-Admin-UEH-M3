import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _submit() -> int:
    return client.post("/api/v1/requests", json={"document_type_id": 2}).json()["id"]


def test_list_and_detail():
    request_id = _submit()
    listed = client.get("/api/v1/requests").json()
    assert listed[0]["id"] == request_id
    assert listed[0]["student_name"] == "Étudiant Démo"
    assert listed[0]["document_type"] == "Attestation"
    assert listed[0]["next_status"] == "recue"
    detail = client.get(f"/api/v1/requests/{request_id}").json()
    assert detail["history"] == [
        {"old_status": None, "new_status": "soumise", "changed_at": detail["history"][0]["changed_at"], "author_role": "etudiant"}
    ]


def test_my_requests():
    request_id = _submit()
    assert [r["id"] for r in client.get("/api/v1/my-requests").json()] == [request_id]


def test_status_filter():
    _submit()
    assert client.get("/api/v1/requests?status=prete").json() == []
    assert client.get("/api/v1/requests?status=termine").status_code == 422


def test_forward_transition_then_409():
    request_id = _submit()
    response = client.patch(f"/api/v1/requests/{request_id}/status", json={"status": "recue"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "recue" and body["next_status"] == "en_traitement"
    assert body["history"][-1]["author_role"] == "agent"

    skip = client.patch(f"/api/v1/requests/{request_id}/status", json={"status": "remise"})
    assert skip.status_code == 409
    assert "une étape à la fois" in skip.json()["detail"]


@pytest.mark.parametrize(
    ("path", "payload", "code"),
    [
        ("/api/v1/requests/9999", None, 404),
        ("/api/v1/requests/9999/status", {"status": "recue"}, 404),
    ],
)
def test_unknown_request_is_404(path, payload, code):
    response = client.patch(path, json=payload) if payload else client.get(path)
    assert response.status_code == code
    assert response.json() == {"detail": "Cette demande n'existe pas."}


def test_unknown_status_in_patch_is_422():
    request_id = _submit()
    assert client.patch(f"/api/v1/requests/{request_id}/status", json={"status": "termine"}).status_code == 422
