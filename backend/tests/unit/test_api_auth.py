import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
BODY = {"first_name": "Joas", "last_name": "Noël", "email": "joas@exemple.com", "student_number": "EN-2024-001", "password": "motdepasse8"}


def test_register_returns_201_without_password():
    response = client.post("/api/v1/auth/register", json=BODY)
    assert response.status_code == 201
    body = response.json()
    assert body["role"] == "etudiant" and body["email"] == "joas@exemple.com"
    assert "password" not in body and "password_hash" not in body


def test_role_sent_by_client_is_ignored():
    response = client.post("/api/v1/auth/register", json={**BODY, "role": "agent"})
    assert response.status_code == 201 and response.json()["role"] == "etudiant"


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"password": "court"}, "Le mot de passe doit compter au moins 8 caractères."),
        ({"email": "invalide"}, "Cette adresse e-mail n'est pas valide."),
        ({"first_name": " "}, "Indiquez votre prénom et votre nom."),
        ({"student_number": "a"}, "Le matricule doit compter de 3 à 50 caractères : lettres, chiffres ou tirets."),
    ],
)
def test_invalid_fields_are_422(override, message):
    response = client.post("/api/v1/auth/register", json={**BODY, **override})
    assert response.status_code == 422
    assert response.json() == {"detail": message}


def test_duplicates_are_409():
    client.post("/api/v1/auth/register", json=BODY)
    same_email = client.post("/api/v1/auth/register", json={**BODY, "student_number": "EN-2024-002"})
    assert same_email.status_code == 409
    assert same_email.json() == {"detail": "Un compte existe déjà avec cette adresse e-mail."}
    same_number = client.post("/api/v1/auth/register", json={**BODY, "email": "autre@exemple.com"})
    assert same_number.status_code == 409
    assert same_number.json() == {"detail": "Ce matricule est déjà utilisé par un compte."}
