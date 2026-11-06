import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ACCOUNT = {"first_name": "Joas", "last_name": "Noël", "email": "joas@exemple.com", "student_number": "EN-2024-001", "password": "motdepasse8"}


@pytest.fixture
def registered():
    assert client.post("/api/v1/auth/register", json=ACCOUNT).status_code == 201


def _login(password="motdepasse8"):
    return client.post("/api/v1/auth/login", json={"email": "joas@exemple.com", "password": password})


def test_login_then_me(registered):
    response = _login()
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer" and body["account"]["role"] == "etudiant"
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200 and me.json()["email"] == "joas@exemple.com"


def test_wrong_password_is_401_with_generic_message(registered):
    response = _login("mauvais-mdp")
    assert response.status_code == 401
    assert response.json() == {"detail": "Adresse e-mail ou mot de passe incorrect."}
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_five_failures_lock_with_423(registered):
    codes = [_login("mauvais-mdp").status_code for _ in range(5)]
    assert codes == [401, 401, 401, 401, 423]
    locked = _login()
    assert locked.status_code == 423
    assert "bloqué pour 15 minutes" in locked.json()["detail"]


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer faux"}, {"Authorization": "Basic abc"}])
def test_me_without_valid_token_is_401(headers):
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401
    assert response.json() == {"detail": "Connectez-vous pour continuer."}
