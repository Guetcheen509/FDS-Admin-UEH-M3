from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, Response, UploadFile, status

from app.api.v1.deps import get_current_user, get_request_repository
from app.api.v1.dto.dto_requests import (
    AttachmentResponse,
    ChangeStatusBody,
    RejectBody,
    DocumentTypeResponse,
    RequestDetailResponse,
    RequestSummaryResponse,
    StatusChangeResponse,
    SubmittedRequestResponse,
)
from app.bll import bll_attachments, bll_lifecycle, bll_notifications, bll_requests, bll_search
from app.dal.dal_email import get_email_sender
from app.dal.dal_requests import RequestRepository

router = APIRouter(tags=["demandes"])


@router.get("/document-types", response_model=list[DocumentTypeResponse])
def get_document_types(repo: RequestRepository = Depends(get_request_repository)):
    return [
        DocumentTypeResponse(
            id=t.id, label=t.label, delay_days=t.delay_days, requires_study_year=t.requires_study_year
        )
        for t in bll_requests.list_document_types(repo)
    ]


@router.get("/study-years", response_model=list[str])
def get_study_years():
    return bll_requests.list_study_years()


def _notify(background: BackgroundTasks, sender, view, new_status, reason: str | None = None) -> None:
    """Confie l'e-mail de suivi à une tâche d'arrière-plan (US-015) : la réponse n'attend pas."""
    email = bll_notifications.status_email(view, new_status, reason)
    if email is not None:
        background.add_task(sender.send, email)


async def _upload(file: UploadFile | None):
    if file is None:
        return None
    # Lecture bornée : un fichier énorme est coupé juste au-dessus de la limite, puis refusé par la BLL.
    return bll_attachments.upload(file.filename or "", await file.read(4 * 1024 * 1024 + 1))


@router.post("/requests", response_model=SubmittedRequestResponse, status_code=status.HTTP_201_CREATED)
async def post_request(
    background: BackgroundTasks,
    document_type_id: int = Form(...),
    study_year: str | None = Form(default=None, max_length=10),
    card: UploadFile | None = File(default=None),
    attachments: list[UploadFile] | None = File(default=None),
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    others = [await _upload(f) for f in (attachments or [])]
    created = bll_requests.submit_request(
        repo, user, document_type_id, study_year or None, card=await _upload(card), attachments=others
    )
    _notify(background, sender, bll_lifecycle.get_request_detail(repo, user, created.id).view, created.status)
    return SubmittedRequestResponse(
        id=created.id,
        ticket=created.ticket,
        status=created.status.value,
        study_year=created.study_year,
        submitted_at=created.submitted_at,
    )


# --- Traitement et suivi (US-005) ---


def _summary(view, actor, archived: bool = False) -> RequestSummaryResponse:
    request = view.request
    next_status = bll_lifecycle.next_status_for(actor, request.status)
    return RequestSummaryResponse(
        id=request.id,
        ticket=request.ticket,
        student_name=f"{view.student_first_name} {view.student_last_name}",
        document_type=view.document_type_label,
        status=request.status.value,
        study_year=request.study_year,
        submitted_at=request.submitted_at,
        next_status=next_status.value if next_status else None,
        can_reject=bll_lifecycle.can_reject(actor, request.status),
        rejection_reason=request.rejection_reason,


        can_edit=bll_requests.can_edit(actor, request.student_id, request.status),
        can_upload_final=bll_attachments.can_upload_final(actor, request.status),
        archived=archived,
    )


def _detail(detail, actor) -> RequestDetailResponse:
    return RequestDetailResponse(
        **_summary(detail.view, actor, detail.archived).model_dump(),
        attachments=[
            AttachmentResponse(
                id=a.id,
                kind=a.kind.value,
                filename=a.filename,
                content_type=a.content_type,
                size=a.size,
                uploaded_at=a.uploaded_at,
                deleted_at=a.deleted_at,
            )
            for a in detail.attachments
        ],
        history=[
            StatusChangeResponse(
                old_status=change.old_status.value if change.old_status else None,
                new_status=change.new_status.value,
                changed_at=change.changed_at,
                author_role=change.author_role.value if change.author_role else "systeme",
            )
            for change in detail.history
        ],
    )


def expire_and_notify(background: BackgroundTasks, sender, repo: RequestRepository) -> int:
    """Expire les demandes en retard et prévient chaque étudiant (US-017).

    Appelée avant chaque lecture (affichage juste, ADR-007) et par la tâche quotidienne.
    """
    expired = bll_lifecycle.expire_overdue(repo)
    for view in expired:
        _notify(background, sender, view, view.request.status)
    return len(expired)


@router.get("/requests", response_model=list[RequestSummaryResponse])
def get_requests(
    background: BackgroundTasks,
    status: str | None = None,
    type: int | None = None,
    q: str | None = Query(default=None, max_length=100),
    start: str | None = Query(default=None, alias="from"),
    end: str | None = Query(default=None, alias="to"),
    archived: bool = False,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    """La file, filtrée par statut, type, texte (ticket ou étudiant) et dates de soumission (US-018) ;
    les demandes en retard sont expirées avant (US-017)."""
    filters = bll_search.build_filters(repo, type, q, start, end)
    expire_and_notify(background, sender, repo)
    return [_summary(v, user, archived) for v in bll_lifecycle.list_requests(repo, user, status, filters, archived)]


@router.get("/my-requests", response_model=list[RequestSummaryResponse])
def get_my_requests(
    background: BackgroundTasks,
    archived: bool = False,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    expire_and_notify(background, sender, repo)
    return [_summary(v, user, archived) for v in bll_lifecycle.list_my_requests(repo, user, archived)]


@router.get("/requests/{request_id}", response_model=RequestDetailResponse)
def get_request(
    request_id: int,
    background: BackgroundTasks,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    expire_and_notify(background, sender, repo)
    return _detail(bll_lifecycle.get_request_detail(repo, user, request_id), user)


@router.patch("/requests/{request_id}/status", response_model=RequestDetailResponse)
def patch_request_status(
    request_id: int,
    body: ChangeStatusBody,
    background: BackgroundTasks,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    detail = bll_lifecycle.advance_request(repo, user, request_id, body.status)
    _notify(background, sender, detail.view, detail.view.request.status)
    return _detail(detail, user)


@router.get("/requests/{request_id}/attachments/{attachment_id}")
def get_attachment(
    request_id: int,
    attachment_id: int,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
):
    """Le contenu d'une pièce, avec les mêmes droits que la demande ; jamais mis en cache."""
    found = bll_attachments.read_attachment(repo, user, request_id, attachment_id)
    safe_name = found.attachment.filename.replace('"', "")
    return Response(
        content=found.content,
        media_type=found.attachment.content_type,
        headers={
            "Content-Disposition": f'inline; filename="{safe_name}"',
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post("/requests/{request_id}/reject", response_model=RequestDetailResponse)
def reject_request(
    request_id: int,
    body: RejectBody,
    background: BackgroundTasks,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    """L'agent rejette avec un motif ; l'étudiant le reçoit aussi par e-mail (US-012, US-015)."""
    detail = bll_lifecycle.reject_request(repo, user, request_id, body.reason)
    _notify(background, sender, detail.view, detail.view.request.status, detail.view.request.rejection_reason)
    return _detail(detail, user)


@router.patch("/requests/{request_id}", response_model=RequestDetailResponse)
async def patch_request(
    request_id: int,
    document_type_id: int = Form(...),
    study_year: str | None = Form(default=None, max_length=10),
    card: UploadFile | None = File(default=None),
    attachments: list[UploadFile] | None = File(default=None),
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
):
    """L'étudiant modifie sa demande tant qu'elle est Soumise (US-013)."""
    others = [await _upload(f) for f in (attachments or [])]
    bll_requests.modify_request(
        repo, user, request_id, document_type_id, study_year or None, card=await _upload(card), attachments=others
    )
    return _detail(bll_lifecycle.get_request_detail(repo, user, request_id), user)


@router.post("/requests/{request_id}/cancel", response_model=RequestDetailResponse)
def cancel_request(
    request_id: int,
    background: BackgroundTasks,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    """L'étudiant annule sa demande tant qu'elle est Soumise (US-013) ; e-mail de confirmation (US-015)."""
    bll_requests.cancel_request(repo, user, request_id)
    detail = bll_lifecycle.get_request_detail(repo, user, request_id)
    _notify(background, sender, detail.view, detail.view.request.status)
    return _detail(detail, user)


@router.post(
    "/requests/{request_id}/final-document", response_model=RequestDetailResponse, status_code=status.HTTP_201_CREATED
)
async def post_final_document(
    request_id: int,
    background: BackgroundTasks,
    file: UploadFile | None = File(default=None),
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    """L'agent dépose le document final d'une demande Prête (US-019) ; l'étudiant reçoit le lien (US-021)."""
    bll_attachments.upload_final_document(repo, user, request_id, await _upload(file))
    detail = bll_lifecycle.get_request_detail(repo, user, request_id)
    email = bll_notifications.final_document_email(detail.view)
    if email is not None:
        background.add_task(sender.send, email)
    return _detail(detail, user)

