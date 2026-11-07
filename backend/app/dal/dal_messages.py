"""Dépôt des messages sur une demande (US-023)."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dal.dal_requests import as_utc
from app.dal.dal_tables import MessageRow, UserRow
from app.entities.ent_reference import Role
from app.entities.ent_request import Message


class MessageRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_for_request(self, request_id: int) -> list[Message]:
        query = (
            select(MessageRow, UserRow.role)
            .outerjoin(UserRow, UserRow.id == MessageRow.author_id)
            .where(MessageRow.request_id == request_id)
            .order_by(MessageRow.created_at, MessageRow.id)
        )
        return [
            Message(row.id, row.request_id, row.author_id, Role(role) if role else None, row.body, as_utc(row.created_at))
            for row, role in self._session.execute(query)
        ]

    def add(self, request_id: int, author_id: int, body: str, at: datetime) -> None:
        self._session.add(MessageRow(request_id=request_id, author_id=author_id, body=body, created_at=at))
        self._session.commit()
