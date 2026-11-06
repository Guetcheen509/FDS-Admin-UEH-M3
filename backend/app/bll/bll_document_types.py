"""Gestion des types de documents par le responsable administratif (US-016, PRD capacité 17).

Règles (epic-004-refinement.md Q4) : jamais de suppression, on désactive ; changer un délai
ne touche pas l'échéance des demandes déjà soumises, figée à la soumission.
"""

from app.bll.bll_access import require_role
from app.core.exceptions import (
    DelayDaysError,
    DocumentTypeLabelError,
    DocumentTypeLabelUsedError,
    DocumentTypeMissingError,
)
from app.dal.dal_document_types import DocumentTypeRepository
from app.entities.ent_reference import (
    DEFAULT_DELAY_DAYS,
    DELAY_DAYS_MAX,
    DELAY_DAYS_MIN,
    DOCUMENT_TYPE_LABEL_MAX,
    DOCUMENT_TYPE_LABEL_MIN,
    Role,
)
from app.entities.ent_request import DocumentType, DocumentTypeChanges, User


def clean_label(label: str) -> str:
    cleaned = " ".join(label.split())
    if not DOCUMENT_TYPE_LABEL_MIN <= len(cleaned) <= DOCUMENT_TYPE_LABEL_MAX:
        raise DocumentTypeLabelError()
    return cleaned


def check_delay(delay_days: int) -> int:
    if isinstance(delay_days, bool) or not DELAY_DAYS_MIN <= delay_days <= DELAY_DAYS_MAX:
        raise DelayDaysError()
    return delay_days


def list_document_types(repo: DocumentTypeRepository, actor: User) -> list[DocumentType]:
    """Tous les types, actifs ou non : réservé au responsable."""
    require_role(actor, Role.RESPONSABLE)
    return repo.list_all()


def create_document_type(
    repo: DocumentTypeRepository,
    actor: User,
    label: str,
    delay_days: int = DEFAULT_DELAY_DAYS,
    requires_study_year: bool = False,
) -> DocumentType:
    require_role(actor, Role.RESPONSABLE)
    cleaned = clean_label(label)
    check_delay(delay_days)
    if repo.label_taken(cleaned):
        raise DocumentTypeLabelUsedError()
    return repo.add(cleaned, delay_days, requires_study_year)


def update_document_type(
    repo: DocumentTypeRepository, actor: User, document_type_id: int, changes: DocumentTypeChanges
) -> DocumentType:
    require_role(actor, Role.RESPONSABLE)
    if repo.get(document_type_id) is None:
        raise DocumentTypeMissingError()
    label = None
    if changes.label is not None:
        label = clean_label(changes.label)
        if repo.label_taken(label, except_id=document_type_id):
            raise DocumentTypeLabelUsedError()
    if changes.delay_days is not None:
        check_delay(changes.delay_days)
    return repo.update(
        document_type_id,
        DocumentTypeChanges(label, changes.delay_days, changes.requires_study_year, changes.active),
    )
