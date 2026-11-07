"""Dépôt des évaluations de satisfaction (US-024)."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateKeyError
from app.dal.dal_requests import as_utc
from app.dal.dal_tables import RatingRow
from app.entities.ent_request import Rating


def _to_entity(row: RatingRow) -> Rating:
    return Rating(row.request_id, row.score, row.comment, as_utc(row.created_at))


class RatingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, request_id: int) -> Rating | None:
        row = self._session.scalar(select(RatingRow).where(RatingRow.request_id == request_id))
        return _to_entity(row) if row else None

    def all(self) -> list[Rating]:
        return [_to_entity(r) for r in self._session.scalars(select(RatingRow))]

    def add(self, request_id: int, score: int, comment: str | None, at: datetime) -> Rating:
        row = RatingRow(request_id=request_id, score=score, comment=comment, created_at=at)
        self._session.add(row)
        try:
            self._session.commit()
        except IntegrityError as error:  # deux envois au même instant : la contrainte UNIQUE tranche
            self._session.rollback()
            raise DuplicateKeyError(request_id) from error
        return _to_entity(row)
