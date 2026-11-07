"""Dépôt des demandes : seul endroit qui lit et écrit les tables des demandes."""

from datetime import UTC, datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateKeyError
from app.dal.dal_tables import AttachmentRow, DocumentTypeRow, RequestRow, StatusHistoryRow, UserRow
from app.entities.ent_reference import AttachmentKind, RequestStatus, Role
from app.entities.ent_request import (
    Attachment,
    AttachmentContent,
    DocumentType,
    NewAttachment,
    NewRequest,
    Request,
    RequestView,
    StatusChange,
    User,
)



def as_utc(value: datetime) -> datetime:
    """SQLite rend des dates sans fuseau ; elles sont stockées en UTC."""
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def to_user(row: UserRow) -> User:
    return User(
        id=row.id,
        first_name=row.first_name,
        last_name=row.last_name,
        role=Role(row.role),
        email=row.email,
        student_number=row.student_number,
    )


def _document_type(row: DocumentTypeRow) -> DocumentType:
    return DocumentType(
        id=row.id,
        label=row.label,
        delay_days=row.delay_days,
        requires_study_year=row.requires_study_year,
        active=row.active,
    )


def _request(row: RequestRow) -> Request:
    return Request(
        id=row.id,
        ticket=row.ticket,
        student_id=row.student_id,
        document_type_id=row.document_type_id,
        status=RequestStatus(row.status),
        study_year=row.study_year,
        submitted_at=as_utc(row.submitted_at),
        expected_expiry_at=as_utc(row.expected_expiry_at),
        rejection_reason=row.rejection_reason,
    )


class RequestRepository:
    def __init__(self, session: Session) -> None:
        self._session = session


    def list_active_document_types(self) -> list[DocumentType]:
        rows = self._session.scalars(
            select(DocumentTypeRow).where(DocumentTypeRow.active.is_(True)).order_by(DocumentTypeRow.id)
        )
        return [_document_type(r) for r in rows]

    def get_document_type(self, document_type_id: int) -> DocumentType | None:
        row = self._session.get(DocumentTypeRow, document_type_id)
        return _document_type(row) if row else None

    def count_tickets_of_day(self, day: str) -> int:
        """Nombre de demandes dont le ticket porte ce jour (`AAAAMMJJ`)."""
        return self._session.scalar(
            select(func.count()).select_from(RequestRow).where(RequestRow.ticket.like(f"FDS-%-{day}-%"))
        )

    def add(self, new: NewRequest, author_id: int, attachments: list[NewAttachment] = ()) -> Request:
        """Enregistre la demande, ses fichiers et sa première ligne d'historique, ensemble."""
        row = RequestRow(
            ticket=new.ticket,
            student_id=new.student_id,
            document_type_id=new.document_type_id,
            status=new.status.value,
            study_year=new.study_year,
            submitted_at=new.submitted_at,
            expected_expiry_at=new.expected_expiry_at,
        )
        self._session.add(row)
        try:
            self._session.flush()
            self._session.add(
                StatusHistoryRow(
                    request_id=row.id,
                    old_status=None,
                    new_status=new.status.value,
                    changed_at=new.submitted_at,
                    author_id=author_id,
                )
            )
            for attachment in attachments:
                self._session.add(
                    AttachmentRow(
                        request_id=row.id,
                        kind=attachment.kind.value,
                        filename=attachment.filename,
                        content_type=attachment.content_type,
                        size=len(attachment.content),
                        content=attachment.content,
                        uploaded_at=new.submitted_at,
                    )
                )
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            raise DuplicateKeyError(new.ticket) from error
        return _request(row)

    # --- Lectures et transitions (US-005) ---


    def _views(self, *conditions) -> list[RequestView]:
        query = (
            select(RequestRow, UserRow.first_name, UserRow.last_name, DocumentTypeRow.label, UserRow.email)
            .join(UserRow, UserRow.id == RequestRow.student_id)
            .join(DocumentTypeRow, DocumentTypeRow.id == RequestRow.document_type_id)
            .where(*conditions)
            .order_by(RequestRow.submitted_at.desc(), RequestRow.id.desc())
        )
        return [
            RequestView(
                request=_request(row),
                student_first_name=first_name,
                student_last_name=last_name,
                document_type_label=label,
                student_email=email,
            )
            for row, first_name, last_name, label, email in self._session.execute(query)
        ]

    def list_views(self, status: RequestStatus | None = None) -> list[RequestView]:
        return self._views(*([RequestRow.status == status.value] if status else []))

    def list_views_for_student(self, student_id: int) -> list[RequestView]:
        return self._views(RequestRow.student_id == student_id)

    def get_view(self, request_id: int) -> RequestView | None:
        views = self._views(RequestRow.id == request_id)
        return views[0] if views else None

    def last_changes(self) -> dict[int, datetime]:
        """Pour chaque demande, la date de sa dernière ligne d'historique (US-022)."""
        query = select(StatusHistoryRow.request_id, func.max(StatusHistoryRow.changed_at)).group_by(
            StatusHistoryRow.request_id
        )
        return {request_id: as_utc(at) for request_id, at in self._session.execute(query)}

    def first_entered(self, status: RequestStatus) -> dict[int, datetime]:
        """Pour chaque demande passée par `status`, la date de sa première entrée (US-020)."""
        query = (
            select(StatusHistoryRow.request_id, func.min(StatusHistoryRow.changed_at))
            .where(StatusHistoryRow.new_status == status.value)
            .group_by(StatusHistoryRow.request_id)
        )
        return {request_id: as_utc(at) for request_id, at in self._session.execute(query)}

    def history(self, request_id: int) -> list[StatusChange]:
        query = (
            select(StatusHistoryRow, UserRow.role)
            .outerjoin(UserRow, UserRow.id == StatusHistoryRow.author_id)
            .where(StatusHistoryRow.request_id == request_id)
            .order_by(StatusHistoryRow.changed_at, StatusHistoryRow.id)
        )
        return [
            StatusChange(
                old_status=RequestStatus(row.old_status) if row.old_status else None,
                new_status=RequestStatus(row.new_status),
                changed_at=as_utc(row.changed_at),
                author_id=row.author_id,
                author_role=Role(role) if role else None,
            )
            for row, role in self._session.execute(query)
        ]

    def change_status(
        self,
        request_id: int,
        expected: RequestStatus,
        new: RequestStatus,
        author_id: int,
        at: datetime,
        erase_kinds: frozenset[AttachmentKind] = frozenset(),
        rejection_reason: str | None = None,
    ) -> bool:
        """Change le statut seulement s'il vaut encore `expected`, ajoute la ligne
        d'historique et efface le contenu des fichiers des natures `erase_kinds`
        (la ligne reste, avec `deleted_at`), dans la même transaction.
        Renvoie False si la demande a bougé."""
        result = self._session.execute(
            update(RequestRow)
            .where(RequestRow.id == request_id, RequestRow.status == expected.value)
            .values(status=new.value, **({"rejection_reason": rejection_reason} if rejection_reason else {}))
        )
        if result.rowcount != 1:
            self._session.rollback()
            return False
        self._session.add(
            StatusHistoryRow(
                request_id=request_id,
                old_status=expected.value,
                new_status=new.value,
                changed_at=at,
                author_id=author_id,
            )
        )
        if erase_kinds:
            self._session.execute(
                update(AttachmentRow)
                .where(
                    AttachmentRow.request_id == request_id,
                    AttachmentRow.kind.in_([k.value for k in erase_kinds]),
                    AttachmentRow.deleted_at.is_(None),
                )
                .values(content=None, deleted_at=at)
            )
        self._session.commit()
        return True

    # --- Pièces jointes (US-011) ---

    def list_attachments(self, request_id: int) -> list[Attachment]:
        query = (
            select(
                AttachmentRow.id,
                AttachmentRow.request_id,
                AttachmentRow.kind,
                AttachmentRow.filename,
                AttachmentRow.content_type,
                AttachmentRow.size,
                AttachmentRow.uploaded_at,
                AttachmentRow.deleted_at,
            )
            .where(AttachmentRow.request_id == request_id)
            .order_by(AttachmentRow.id)
        )
        return [_attachment(row) for row in self._session.execute(query)]

    def get_attachment(self, request_id: int, attachment_id: int) -> AttachmentContent | None:
        row = self._session.get(AttachmentRow, attachment_id)
        if row is None or row.request_id != request_id:
            return None
        return AttachmentContent(attachment=_attachment(row), content=row.content)

    # --- Modification (US-013) ---

    def update_submitted(
        self,
        request_id: int,
        document_type_id: int,
        study_year: str | None,
        expected_expiry_at: datetime,
        new_files: list[NewAttachment],
        replace_kinds: set[AttachmentKind],
        author_id: int,
        at: datetime,
    ) -> bool:
        """Modifie une demande **seulement si elle est encore Soumise**, remplace les
        fichiers des natures données et ajoute une ligne « modifiée » à l'historique,
        dans une seule transaction. Renvoie False si la demande a changé de statut."""
        result = self._session.execute(
            update(RequestRow)
            .where(RequestRow.id == request_id, RequestRow.status == RequestStatus.SOUMISE.value)
            .values(document_type_id=document_type_id, study_year=study_year, expected_expiry_at=expected_expiry_at)
        )
        if result.rowcount != 1:
            self._session.rollback()
            return False
        if replace_kinds:
            # Un fichier remplacé est effacé, pas gardé : donnée personnelle inutile (ADR-010).
            self._session.execute(
                delete(AttachmentRow).where(
                    AttachmentRow.request_id == request_id, AttachmentRow.kind.in_([k.value for k in replace_kinds])
                )
            )
        for attachment in new_files:
            self._session.add(
                AttachmentRow(
                    request_id=request_id,
                    kind=attachment.kind.value,
                    filename=attachment.filename,
                    content_type=attachment.content_type,
                    size=len(attachment.content),
                    content=attachment.content,
                    uploaded_at=at,
                )
            )
        self._session.add(
            StatusHistoryRow(
                request_id=request_id,
                old_status=RequestStatus.SOUMISE.value,
                new_status=RequestStatus.SOUMISE.value,
                changed_at=at,
                author_id=author_id,
            )
        )
        self._session.commit()
        return True

    def replace_final_document(self, request_id: int, document: NewAttachment, at: datetime) -> None:
        """Enregistre le document final de la demande, à la place du précédent (US-019)."""
        self._session.execute(
            delete(AttachmentRow).where(
                AttachmentRow.request_id == request_id, AttachmentRow.kind == AttachmentKind.DOCUMENT_FINAL.value
            )
        )
        self._session.add(
            AttachmentRow(
                request_id=request_id,
                kind=AttachmentKind.DOCUMENT_FINAL.value,
                filename=document.filename,
                content_type=document.content_type,
                size=len(document.content),
                content=document.content,
                uploaded_at=at,
            )
        )
        self._session.commit()

    def count_attachments(self, request_id: int, kind: AttachmentKind) -> int:
        return self._session.scalar(
            select(func.count()).where(AttachmentRow.request_id == request_id, AttachmentRow.kind == kind.value)
        )


def _attachment(row) -> Attachment:
    return Attachment(
        id=row.id,
        request_id=row.request_id,
        kind=AttachmentKind(row.kind),
        filename=row.filename,
        content_type=row.content_type,
        size=row.size,
        uploaded_at=as_utc(row.uploaded_at),
        deleted_at=as_utc(row.deleted_at) if row.deleted_at else None,
    )
