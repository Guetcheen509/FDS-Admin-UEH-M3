from fastapi import APIRouter, Depends, status

from app.api.v1.deps import get_request_repository
from app.api.v1.dto.dto_requests import DocumentTypeResponse, SubmitRequestBody, SubmittedRequestResponse
from app.bll import bll_requests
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
def post_request(body: SubmitRequestBody, repo: RequestRepository = Depends(get_request_repository)):
    created = bll_requests.submit_request(repo, body.document_type_id, body.study_year)
    return SubmittedRequestResponse(
        id=created.id,
        ticket=created.ticket,
        status=created.status.value,
        study_year=created.study_year,
        submitted_at=created.submitted_at,
    )
