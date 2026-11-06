"""Pièces jointes (US-011) : carte obligatoire, formats, tailles, droits de lecture.

Le type d'un fichier est reconnu à sa **signature** (ses premiers octets), jamais
à son nom ni au type annoncé par le navigateur.
"""

from datetime import UTC, datetime
from pathlib import PurePath

from app.bll import bll_lifecycle
from app.bll.bll_access import require_role
from app.core.exceptions import (
    AttachmentDeletedError,
    AttachmentNotFoundError,
    EmptyFileError,
    FileTooLargeError,
    FinalDocumentNotPdfError,
    RequestNotFoundError,
    StudentCardRequiredError,
    TooManyFilesError,
    TransitionNotAllowedError,
    UnsupportedFileTypeError,
)
from app.dal.dal_requests import RequestRepository
from app.entities.ent_reference import MAX_ATTACHMENT_BYTES, MAX_ATTACHMENTS_PER_REQUEST, AttachmentKind, RequestStatus, Role
from app.entities.ent_request import AttachmentContent, NewAttachment, Upload, User

SIGNATURES = (
    (b"%PDF-", "application/pdf"),
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
)
MAX_FILENAME = 200


def upload(filename: str, content: bytes) -> Upload:
    """Ce que la route a reçu, avant tout contrôle."""
    return Upload(filename=filename, content=content)


def detect_content_type(content: bytes) -> str:
    for signature, content_type in SIGNATURES:
        if content.startswith(signature):
            return content_type
    raise UnsupportedFileTypeError()


def clean_filename(filename: str) -> str:
    """Le nom seul, sans chemin, sans caractère de contrôle, borné."""
    name = PurePath((filename or "").replace("\\", "/")).name
    name = "".join(c for c in name if c.isprintable()).strip()
    return (name or "fichier")[:MAX_FILENAME]


def check_upload(upload: Upload, kind: AttachmentKind) -> NewAttachment:
    if not upload.content:
        raise EmptyFileError()
    if len(upload.content) > MAX_ATTACHMENT_BYTES:
        raise FileTooLargeError()
    return NewAttachment(
        kind=kind,
        filename=clean_filename(upload.filename),
        content_type=detect_content_type(upload.content),
        content=upload.content,
    )


def check_uploads(card: Upload | None, others: list[Upload]) -> list[NewAttachment]:
    """La carte est obligatoire ; 5 fichiers au plus en tout."""
    if card is None:
        raise StudentCardRequiredError()
    if 1 + len(others) > MAX_ATTACHMENTS_PER_REQUEST:
        raise TooManyFilesError()
    return [check_upload(card, AttachmentKind.CARTE)] + [check_upload(o, AttachmentKind.JUSTIFICATIF) for o in others]


def read_attachment(repo: RequestRepository, actor: User, request_id: int, attachment_id: int) -> AttachmentContent:
    """Mêmes droits que la demande : 401 / 403 / 404 par `get_request_detail` ; 410 si supprimé."""
    bll_lifecycle.get_request_detail(repo, actor, request_id)
    found = repo.get_attachment(request_id, attachment_id)
    if found is None:
        raise AttachmentNotFoundError(attachment_id)
    if found.content is None or found.attachment.deleted_at is not None:
        deleted = found.attachment.deleted_at
        raise AttachmentDeletedError(deleted.strftime("%d/%m/%Y") if deleted else "—")
    return found


# --- Document final (US-019, PRD capacité 16 ; epic-004-refinement.md Q5) ---


def can_upload_final(actor: User, status: RequestStatus) -> bool:
    """Seul l'agent dépose le document final, et seulement sur une demande Prête."""
    return actor.role is Role.AGENT and status is RequestStatus.PRETE


def upload_final_document(
    repo: RequestRepository, actor: User, request_id: int, file: Upload | None, now: datetime | None = None
) -> None:
    """Dépôt facultatif d'un PDF par l'agent ; il remplace le précédent.

    Ne change pas le statut : l'agent enregistre toujours la Remise lui-même (Q5).
    Le document final n'est jamais effacé à un statut final (ADR-010).
    """
    require_role(actor, Role.AGENT)
    view = repo.get_view(request_id)
    if view is None:
        raise RequestNotFoundError(request_id)
    if view.request.status is not RequestStatus.PRETE:
        raise TransitionNotAllowedError("Le document final se dépose quand la demande est Prête.")
    if file is None:
        raise EmptyFileError()
    document = check_upload(file, AttachmentKind.DOCUMENT_FINAL)
    if document.content_type != "application/pdf":
        raise FinalDocumentNotPdfError()
    repo.replace_final_document(request_id, document, (now or datetime.now(UTC)).astimezone(UTC))

