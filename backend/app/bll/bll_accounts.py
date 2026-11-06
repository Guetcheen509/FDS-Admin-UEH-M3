"""Règles des comptes (WS-01) : PRD §2, §5, §9 ; NFR § Sécurité."""

import re

from email_validator import EmailNotValidError, validate_email

from app.core.exceptions import (
    DuplicateKeyError,
    EmailAlreadyUsedError,
    InvalidStaffRoleError,
    StaffAccountNotFoundError,
    InvalidEmailError,
    InvalidStudentNumberError,
    MissingNameError,
    PasswordTooShortError,
    StudentNumberAlreadyUsedError,
)
from app.core.security import hash_password
from app.dal.dal_users import UserRepository
from app.entities.ent_reference import Role
from app.entities.ent_request import NewStudent, NewUser, User

MIN_PASSWORD_LENGTH = 8
MAX_NAME_LENGTH = 100
STUDENT_NUMBER_PATTERN = re.compile(r"^[A-Za-z0-9-]{3,50}$")


def normalize_name(value: str) -> str:
    cleaned = " ".join(value.split())
    if not cleaned or len(cleaned) > MAX_NAME_LENGTH:
        raise MissingNameError()
    return cleaned


def normalize_email(value: str) -> str:
    """Adresse en minuscules, sans espaces ; refusée si elle n'est pas valide."""
    try:
        return validate_email(value.strip(), check_deliverability=False).normalized.lower()
    except EmailNotValidError as error:
        raise InvalidEmailError(value) from error


def normalize_student_number(value: str) -> str:
    cleaned = value.strip()
    if not STUDENT_NUMBER_PATTERN.fullmatch(cleaned):
        raise InvalidStudentNumberError(cleaned)
    return cleaned


def check_password(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise PasswordTooShortError()


def register_student(
    repo: UserRepository,
    first_name: str,
    last_name: str,
    email: str,
    student_number: str,
    password: str,
) -> User:
    """Crée un compte étudiant. Le rôle n'est jamais choisi par le client (PRD §9)."""
    first = normalize_name(first_name)
    last = normalize_name(last_name)
    clean_email = normalize_email(email)
    clean_number = normalize_student_number(student_number)
    check_password(password)
    if repo.email_exists(clean_email):
        raise EmailAlreadyUsedError()
    if repo.student_number_exists(clean_number):
        raise StudentNumberAlreadyUsedError()
    new = NewStudent(
        first_name=first,
        last_name=last,
        email=clean_email,
        student_number=clean_number,
        password_hash=hash_password(password),
    )
    try:
        return repo.add_student(new)
    except DuplicateKeyError as error:  # inscription simultanée avec la même adresse
        raise EmailAlreadyUsedError() from error


# --- Comptes du personnel, par l'administrateur du système (US-008, PRD §9) ---

STAFF_ROLES = (Role.AGENT, Role.RESPONSABLE)


def parse_staff_role(value: str) -> Role:
    try:
        role = Role(value.strip().lower())
    except ValueError as error:
        raise InvalidStaffRoleError(value) from error
    if role not in STAFF_ROLES:
        raise InvalidStaffRoleError(value)
    return role


def create_staff(repo: UserRepository, role: str, first_name: str, last_name: str, email: str, password: str) -> User:
    """Crée un compte d'agent ou de responsable. Jamais exposé par l'API."""
    staff_role = parse_staff_role(role)
    first = normalize_name(first_name)
    last = normalize_name(last_name)
    clean_email = normalize_email(email)
    check_password(password)
    if repo.email_exists(clean_email):
        raise EmailAlreadyUsedError()
    new = NewUser(first_name=first, last_name=last, email=clean_email, role=staff_role, password_hash=hash_password(password))
    try:
        return repo.add_user(new)
    except DuplicateKeyError as error:
        raise EmailAlreadyUsedError() from error


def set_staff_password(repo: UserRepository, email: str, password: str) -> User:
    """Change le mot de passe d'un agent ou d'un responsable, et débloque le compte."""
    user = repo.get_user_by_email(normalize_email(email))
    if user is None or user.role not in STAFF_ROLES:
        raise StaffAccountNotFoundError(email)
    check_password(password)
    repo.set_password(user.id, hash_password(password))
    return user

