"""Dépôt des types de documents (US-016) : liste complète et écriture, pour le responsable.

La lecture des seuls types actifs, au formulaire, reste dans `RequestRepository`.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.dal.dal_tables import DocumentTypeRow
from app.entities.ent_request import DocumentType, DocumentTypeChanges


def _to_entity(row: DocumentTypeRow) -> DocumentType:
    return DocumentType(
        id=row.id,
        label=row.label,
        delay_days=row.delay_days,
        requires_study_year=row.requires_study_year,
        active=row.active,
    )


class DocumentTypeRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_all(self) -> list[DocumentType]:
        return [_to_entity(r) for r in self._session.scalars(select(DocumentTypeRow).order_by(DocumentTypeRow.id))]

    def get(self, document_type_id: int) -> DocumentType | None:
        row = self._session.get(DocumentTypeRow, document_type_id)
        return _to_entity(row) if row else None

    def label_taken(self, label: str, except_id: int | None = None) -> bool:
        query = select(func.count()).where(func.lower(DocumentTypeRow.label) == label.lower())
        if except_id is not None:
            query = query.where(DocumentTypeRow.id != except_id)
        return self._session.scalar(query) > 0

    def add(self, label: str, delay_days: int, requires_study_year: bool) -> DocumentType:
        row = DocumentTypeRow(label=label, delay_days=delay_days, requires_study_year=requires_study_year, active=True)
        self._session.add(row)
        self._session.commit()
        return _to_entity(row)

    def update(self, document_type_id: int, changes: DocumentTypeChanges) -> DocumentType:
        row = self._session.get(DocumentTypeRow, document_type_id)
        for field in ("label", "delay_days", "requires_study_year", "active"):
            value = getattr(changes, field)
            if value is not None:
                setattr(row, field, value)
        self._session.commit()
        return _to_entity(row)
