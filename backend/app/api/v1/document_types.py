"""Gestion des types de documents par le responsable (US-016)."""

from fastapi import APIRouter, Depends, status

from app.api.v1.deps import get_current_user, get_document_type_repository
from app.api.v1.dto.dto_document_types import (
    AdminDocumentTypeResponse,
    CreateDocumentTypeBody,
    UpdateDocumentTypeBody,
)
from app.bll import bll_document_types
from app.dal.dal_document_types import DocumentTypeRepository

router = APIRouter(prefix="/admin/document-types", tags=["types de documents"])


def _response(t) -> AdminDocumentTypeResponse:
    return AdminDocumentTypeResponse(
        id=t.id, label=t.label, delay_days=t.delay_days, requires_study_year=t.requires_study_year, active=t.active
    )


@router.get("", response_model=list[AdminDocumentTypeResponse])
def list_document_types(repo: DocumentTypeRepository = Depends(get_document_type_repository), user=Depends(get_current_user)):
    return [_response(t) for t in bll_document_types.list_document_types(repo, user)]


@router.post("", response_model=AdminDocumentTypeResponse, status_code=status.HTTP_201_CREATED)
def create_document_type(
    body: CreateDocumentTypeBody,
    repo: DocumentTypeRepository = Depends(get_document_type_repository),
    user=Depends(get_current_user),
):
    created = bll_document_types.create_document_type(repo, user, body.label, body.delay_days, body.requires_study_year)
    return _response(created)


@router.patch("/{document_type_id}", response_model=AdminDocumentTypeResponse)
def update_document_type(
    document_type_id: int,
    body: UpdateDocumentTypeBody,
    repo: DocumentTypeRepository = Depends(get_document_type_repository),
    user=Depends(get_current_user),
):
    changes = bll_document_types.DocumentTypeChanges(
        body.label, body.delay_days, body.requires_study_year, body.active
    )
    return _response(bll_document_types.update_document_type(repo, user, document_type_id, changes))
