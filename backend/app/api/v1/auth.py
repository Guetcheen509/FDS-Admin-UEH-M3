from fastapi import APIRouter, BackgroundTasks, Depends, status

from app.api.v1.deps import get_current_user, get_user_repository
from app.api.v1.dto.dto_auth import (
    AccountResponse,
    ForgotPasswordBody,
    LoginBody,
    LoginResponse,
    MessageResponse,
    RegisterBody,
    ResetPasswordBody,
)
from app.bll import bll_accounts, bll_auth, bll_password_reset
from app.dal.dal_email import get_email_sender
from app.dal.dal_users import UserRepository

router = APIRouter(prefix="/auth", tags=["comptes"])


def _account(user) -> AccountResponse:
    return AccountResponse(
        id=user.id,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        student_number=user.student_number,
        role=user.role.value,
    )


@router.post("/register", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterBody, repo: UserRepository = Depends(get_user_repository)):
    user = bll_accounts.register_student(
        repo, body.first_name, body.last_name, body.email, body.student_number, body.password
    )
    return _account(user)


@router.post("/login", response_model=LoginResponse)
def login(body: LoginBody, repo: UserRepository = Depends(get_user_repository)):
    session = bll_auth.authenticate(repo, body.email, body.password)
    return LoginResponse(access_token=session.access_token, expires_at=session.expires_at, account=_account(session.user))


@router.get("/me", response_model=AccountResponse)
def me(user=Depends(get_current_user)):
    return _account(user)


FORGOT_MESSAGE = (
    "Si un compte existe avec cette adresse, un e-mail vient d'être envoyé avec un lien "
    "pour choisir un nouveau mot de passe. Il est valable 1 heure."
)


@router.post("/forgot-password", response_model=MessageResponse, status_code=status.HTTP_202_ACCEPTED)
def forgot_password(
    body: ForgotPasswordBody,
    background: BackgroundTasks,
    repo: UserRepository = Depends(get_user_repository),
    sender=Depends(get_email_sender),
):
    email = bll_password_reset.request_password_reset(repo, body.email)
    if email is not None:
        background.add_task(sender.send, email)
    return MessageResponse(detail=FORGOT_MESSAGE)


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(body: ResetPasswordBody, repo: UserRepository = Depends(get_user_repository)):
    bll_password_reset.reset_password(repo, body.token, body.password)
    return MessageResponse(detail="Votre mot de passe a été changé. Vous pouvez vous connecter.")
