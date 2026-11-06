import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.conftest import auth_headers, card_files

client = TestClient(app)
API = "/api/v1"


def _submit(student) -> int:
    response = client.post(f"{API}/requests", data={"document_type_id": "2"}, files=card_files(), headers=auth_headers(student))
    assert response.status_code == 201
    return response.json()["id"]


def test_agent_lists_and_reads(student, agent):
    request_id = _submit(student)
    listed = client.get(f"{API}/requests", headers=auth_headers(agent)).json()
    assert listed[0]["id"] == request_id
    assert listed[0]["student_name"] == "Étudiant Test"
    assert listed[0]["next_status"] == "recue"
    detail = client.get(f"{API}/requests/{request_id}", headers=auth_headers(agent)).json()
    assert [h["author_role"] for h in detail["history"]] == ["etudiant"]


def test_student_reads_only_own_requests(student, other_student):
    mine = _submit(student)
    theirs = _submit(other_student)
    assert [r["id"] for r in client.get(f"{API}/my-requests", headers=auth_headers(student)).json()] == [mine]
    own = client.get(f"{API}/requests/{mine}", headers=auth_headers(student))
    assert own.status_code == 200 and own.json()["next_status"] is None
    other = client.get(f"{API}/requests/{theirs}", headers=auth_headers(student))
    assert other.status_code == 404
    assert other.json() == {"detail": "Cette demande n'existe pas."}


def test_status_filter(student, agent):
    _submit(student)
    assert client.get(f"{API}/requests?status=prete", headers=auth_headers(agent)).json() == []
    assert client.get(f"{API}/requests?status=termine", headers=auth_headers(agent)).status_code == 422


def test_agent_transition_then_409(student, agent):
    request_id = _submit(student)
    response = client.patch(f"{API}/requests/{request_id}/status", json={"status": "recue"}, headers=auth_headers(agent))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "recue" and body["next_status"] == "en_traitement"
    assert body["history"][-1]["author_role"] == "agent"
    skip = client.patch(f"{API}/requests/{request_id}/status", json={"status": "remise"}, headers=auth_headers(agent))
    assert skip.status_code == 409
    assert "une étape à la fois" in skip.json()["detail"]


def test_unknown_request_is_404(agent):
    assert client.get(f"{API}/requests/9999", headers=auth_headers(agent)).status_code == 404
    response = client.patch(f"{API}/requests/9999/status", json={"status": "recue"}, headers=auth_headers(agent))
    assert response.status_code == 404


def test_unknown_status_in_patch_is_422(student, agent):
    request_id = _submit(student)
    response = client.patch(f"{API}/requests/{request_id}/status", json={"status": "termine"}, headers=auth_headers(agent))
    assert response.status_code == 422


# --- La matrice des droits (US-009) ---

PRIVATE = [
    ("post", "/requests", None),
    ("get", "/my-requests", None),
    ("get", "/requests", None),
    ("get", "/requests/{id}", None),
    ("patch", "/requests/{id}/status", {"status": "recue"}),
]


def _call(method, path, body, headers, request_id):
    url = f"{API}{path.format(id=request_id)}"
    if body == "form" or (method == "post" and path == "/requests"):
        return client.post(url, data={"document_type_id": "2"}, files=card_files(), headers=headers)
    return client.request(method, url, json=body, headers=headers)


@pytest.mark.parametrize(("method", "path", "body"), PRIVATE)
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer faux"}], ids=["sans-jeton", "jeton-faux"])
def test_visitors_get_401_everywhere(student, method, path, body, headers):
    request_id = _submit(student)
    response = _call(method, path, body, headers, request_id)
    assert response.status_code == 401
    assert response.json() == {"detail": "Connectez-vous pour continuer."}


@pytest.mark.parametrize(
    ("role", "method", "path", "body", "expected"),
    [
        ("etudiant", "post", "/requests", "form", 201),
        ("agent", "post", "/requests", "form", 403),
        ("responsable", "post", "/requests", "form", 403),
        ("etudiant", "get", "/my-requests", None, 200),
        ("agent", "get", "/my-requests", None, 403),
        ("responsable", "get", "/my-requests", None, 403),
        ("etudiant", "get", "/requests", None, 403),
        ("agent", "get", "/requests", None, 200),
        ("responsable", "get", "/requests", None, 200),
        ("etudiant", "get", "/requests/{id}", None, 200),
        ("agent", "get", "/requests/{id}", None, 200),
        ("responsable", "get", "/requests/{id}", None, 200),
        ("etudiant", "patch", "/requests/{id}/status", {"status": "recue"}, 403),
        ("agent", "patch", "/requests/{id}/status", {"status": "recue"}, 200),
        ("responsable", "patch", "/requests/{id}/status", {"status": "recue"}, 403),
    ],
)
def test_role_matrix(student, agent, responsable, role, method, path, body, expected):
    request_id = _submit(student)
    actor = {"etudiant": student, "agent": agent, "responsable": responsable}[role]
    response = _call(method, path, body, auth_headers(actor), request_id)
    assert response.status_code == expected
    if expected == 403:
        assert response.json() == {"detail": "Votre rôle ne permet pas cette action."}


def test_responsable_reads_without_any_action(student, responsable):
    request_id = _submit(student)
    assert client.get(f"{API}/requests", headers=auth_headers(responsable)).json()[0]["next_status"] is None
    assert client.get(f"{API}/requests/{request_id}", headers=auth_headers(responsable)).json()["next_status"] is None
