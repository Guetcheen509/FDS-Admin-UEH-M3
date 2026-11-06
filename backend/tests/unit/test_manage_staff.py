import pytest

from app.bll import bll_accounts, bll_auth
from app.core.exceptions import (
    EmailAlreadyUsedError,
    InvalidCredentialsError,
    InvalidStaffRoleError,
    PasswordTooShortError,
    StaffAccountNotFoundError,
)
from app.dal.dal_users import UserRepository
from app.dal.database import SessionLocal
from app.entities.ent_reference import Role
from tools import manage_staff

CREATE = ["create", "--role", "agent", "--first-name", "Marie", "--last-name", "Pierre", "--email", "marie@exemple.com"]


def run(argv, *passwords):
    answers = iter(passwords)
    lines: list[str] = []
    code = manage_staff.main(argv, prompt=lambda _: next(answers), out=lines.append, session_factory=SessionLocal)
    return code, "\n".join(lines)


@pytest.fixture
def repo(db_session):
    return UserRepository(db_session)


# --- BLL ---


@pytest.mark.parametrize("role", ["agent", "responsable", " Agent "])
def test_create_staff_with_each_role(repo, role):
    user = bll_accounts.create_staff(repo, role, "Marie", "Pierre", f"{role.strip().lower()}@exemple.com", "motdepasse8")
    assert user.role in (Role.AGENT, Role.RESPONSABLE)
    assert user.student_number is None


@pytest.mark.parametrize("role", ["etudiant", "admin", ""])
def test_create_staff_refuses_other_roles(repo, role):
    with pytest.raises(InvalidStaffRoleError):
        bll_accounts.create_staff(repo, role, "Marie", "Pierre", "marie@exemple.com", "motdepasse8")


def test_create_staff_refuses_a_used_email_and_short_password(repo):
    bll_accounts.create_staff(repo, "agent", "Marie", "Pierre", "marie@exemple.com", "motdepasse8")
    with pytest.raises(EmailAlreadyUsedError):
        bll_accounts.create_staff(repo, "responsable", "Autre", "Nom", "MARIE@exemple.com", "motdepasse8")
    with pytest.raises(PasswordTooShortError):
        bll_accounts.create_staff(repo, "agent", "Paul", "Jean", "paul@exemple.com", "court")


def test_set_staff_password_changes_it_and_unlocks(repo):
    from datetime import UTC, datetime, timedelta

    agent = bll_accounts.create_staff(repo, "agent", "Marie", "Pierre", "marie@exemple.com", "ancien-mdp")
    repo.record_login_failure(agent.id, 0, datetime.now(UTC) + timedelta(minutes=15))
    bll_accounts.set_staff_password(repo, "Marie@Exemple.com", "nouveau-mdp")
    with pytest.raises(InvalidCredentialsError):
        bll_auth.authenticate(repo, "marie@exemple.com", "ancien-mdp")
    assert bll_auth.authenticate(repo, "marie@exemple.com", "nouveau-mdp").user.role is Role.AGENT


def test_set_staff_password_refuses_students_and_unknown(repo):
    bll_accounts.register_student(repo, "Joas", "Noël", "joas@exemple.com", "EN-2024-001", "motdepasse8")
    for email in ("joas@exemple.com", "inconnu@exemple.com"):
        with pytest.raises(StaffAccountNotFoundError):
            bll_accounts.set_staff_password(repo, email, "nouveau-mdp")


# --- Script ---


def test_script_creates_an_agent_who_can_log_in(repo):
    code, output = run(CREATE, "motdepasse8", "motdepasse8")
    assert code == 0
    assert output == "Compte agent administratif créé : Marie Pierre <marie@exemple.com>."
    assert "motdepasse8" not in output
    assert bll_auth.authenticate(repo, "marie@exemple.com", "motdepasse8").user.role is Role.AGENT


def test_script_refuses_two_different_passwords():
    code, output = run(CREATE, "motdepasse8", "motdepasse9")
    assert code == 1
    assert "ne sont pas identiques" in output


def test_script_reports_business_errors():
    code, output = run([*CREATE[:2], "etudiant", *CREATE[3:]], "motdepasse8", "motdepasse8")
    assert code == 1
    assert output == "Erreur : Le rôle d'un compte du personnel est « agent » ou « responsable ». Rien n'a été modifié."


def test_script_set_password():
    run(CREATE, "motdepasse8", "motdepasse8")
    code, output = run(["set-password", "--email", "marie@exemple.com"], "nouveau-mdp", "nouveau-mdp")
    assert code == 0
    assert output == "Mot de passe changé pour marie@exemple.com ; le compte est débloqué."


def test_script_has_no_password_argument():
    with pytest.raises(SystemExit):
        manage_staff.main([*CREATE, "--password", "motdepasse8"], prompt=lambda _: "x", out=lambda _: None)
