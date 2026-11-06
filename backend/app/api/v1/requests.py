from fastapi import APIRouter, Depends, status

from app.api.v1.deps import get_current_user, get_request_repository
from app.api.v1.dto.dto_requests import (
    ChangeStatusBody,
    DocumentTypeResponse,
    RequestDetailResponse,
    RequestSummaryResponse,
    StatusChangeResponse,
    SubmitRequestBody,
    SubmittedRequestResponse,
)
from app.bll import bll_lifecycle, bll_requests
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


@router.post("/requests", response_model=SubmittedRequestResponse, status_code=status.HTTP_201_CREATED)
def post_request(
    body: SubmitRequestBody, repo: RequestRepository = Depends(get_request_repository), user=Depends(get_current_user)
):
    created = bll_requests.submit_request(repo, user, body.document_type_id, body.study_year)
    return SubmittedRequestResponse(
        id=created.id,
        ticket=created.ticket,
        status=created.status.value,
        study_year=created.study_year,
        submitted_at=created.submitted_at,
    )


# --- Traitement et suivi (US-005) ---


def _summary(view, actor) -> RequestSummaryResponse:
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
    )


def _detail(detail, actor) -> RequestDetailResponse:
    return RequestDetailResponse(
        **_summary(detail.view, actor).model_dump(),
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


@router.get("/requests", response_model=list[RequestSummaryResponse])
def get_requests(
    status: str | None = None, repo: RequestRepository = Depends(get_request_repository), user=Depends(get_current_user)
):
    return [_summary(v, user) for v in bll_lifecycle.list_requests(repo, user, status)]


@router.get("/my-requests", response_model=list[RequestSummaryResponse])
def get_my_requests(repo: RequestRepository = Depends(get_request_repository), user=Depends(get_current_user)):
    return [_summary(v, user) for v in bll_lifecycle.list_my_requests(repo, user)]


@router.get("/requests/{request_id}", response_model=RequestDetailResponse)
def get_request(request_id: int, repo: RequestRepository = Depends(get_request_repository), user=Depends(get_current_user)):
    return _detail(bll_lifecycle.get_request_detail(repo, user, request_id), user)


@router.patch("/requests/{request_id}/status", response_model=RequestDetailResponse)
def patch_request_status(
    request_id: int,
    body: ChangeStatusBody,
    repo: RequestRepository = Depends(get_request_repository),
    user=Depends(get_current_user),
):
    return _detail(bll_lifecycle.advance_request(repo, user, request_id, body.status), user)

