"""Messages sur une demande (US-023)."""

from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.api.v1.deps import get_current_user, get_message_repository, get_request_repository
from app.api.v1.dto.dto_messages import MessageResponse, MessagesResponse, PostMessageBody
from app.bll import bll_lifecycle, bll_messages, bll_notifications
from app.dal.dal_email import get_email_sender
from app.dal.dal_messages import MessageRepository
from app.dal.dal_requests import RequestRepository

router = APIRouter(tags=["messages"])


def _thread(repo, messages, user, request_id) -> MessagesResponse:
    found = bll_messages.list_messages(repo, messages, user, request_id)
    archived = bll_lifecycle.get_request_detail(repo, user, request_id).archived
    return MessagesResponse(
        messages=[
            MessageResponse(
                id=m.id,
                author_role=m.author_role.value if m.author_role else "systeme",
                mine=m.author_id == user.id,
                body=m.body,
                created_at=m.created_at,
            )
            for m in found
        ],
        can_write=bll_messages.can_write(user, archived),
    )


@router.get("/requests/{request_id}/messages", response_model=MessagesResponse)
def get_messages(
    request_id: int,
    repo: RequestRepository = Depends(get_request_repository),
    messages: MessageRepository = Depends(get_message_repository),
    user=Depends(get_current_user),
):
    return _thread(repo, messages, user, request_id)


@router.post("/requests/{request_id}/messages", response_model=MessagesResponse, status_code=status.HTTP_201_CREATED)
def post_message(
    request_id: int,
    body: PostMessageBody,
    background: BackgroundTasks,
    repo: RequestRepository = Depends(get_request_repository),
    messages: MessageRepository = Depends(get_message_repository),
    user=Depends(get_current_user),
    sender=Depends(get_email_sender),
):
    to_notify = bll_messages.post_message(repo, messages, user, request_id, body.body)
    if to_notify is not None:
        email = bll_notifications.new_message_email(to_notify)
        if email is not None:
            background.add_task(sender.send, email)
    return _thread(repo, messages, user, request_id)
