"""Dépôt des comptes : seul endroit qui lit et écrit la table `users`."""

from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateKeyError
from app.dal.dal_requests import as_utc, to_user
from app.dal.dal_tables import UserRow
from app.entities.ent_reference import Role
from app.entities.ent_request import Credentials, NewStudent, User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def email_exists(self, email: str) -> bool:
        return self._session.scalar(select(func.count()).where(func.lower(UserRow.email) == email.lower())) > 0

    def student_number_exists(self, student_number: str) -> bool:
        return self._session.scalar(select(func.count()).where(UserRow.student_number == student_number)) > 0

    def add_student(self, new: NewStudent) -> User:
        row = UserRow(
            first_name=new.first_name,
            last_name=new.last_name,
            email=new.email,
            student_number=new.student_number,
            password_hash=new.password_hash,
            role=Role.ETUDIANT.value,
            created_at=datetime.now(UTC),
            failed_login_count=0,
        )
        self._session.add(row)
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            raise DuplicateKeyError(new.email) from error
        return to_user(row)

    def get_password_hash(self, user_id: int) -> str | None:
        return self._session.scalar(select(UserRow.password_hash).where(UserRow.id == user_id))

    # --- Connexion (US-007) ---

    def get_credentials(self, email: str) -> Credentials | None:
        row = self._session.scalar(select(UserRow).where(func.lower(UserRow.email) == email.lower()))
        if row is None:
            return None
        return Credentials(
            user=to_user(row),
            password_hash=row.password_hash,
            failed_login_count=row.failed_login_count or 0,
            locked_until=as_utc(row.locked_until) if row.locked_until else None,
        )

    def get_user(self, user_id: int) -> User | None:
        row = self._session.get(UserRow, user_id)
        return to_user(row) if row else None

    def record_login_failure(self, user_id: int, failed_count: int, locked_until: datetime | None) -> None:
        row = self._session.get(UserRow, user_id)
        row.failed_login_count = failed_count
        row.locked_until = locked_until
        self._session.commit()

    def reset_login_failures(self, user_id: int) -> None:
        row = self._session.get(UserRow, user_id)
        if row.failed_login_count or row.locked_until:
            row.failed_login_count = 0
            row.locked_until = None
            self._session.commit()

