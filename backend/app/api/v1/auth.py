from fastapi import APIRouter, Depends, status

from app.api.v1.deps import get_user_repository
from app.api.v1.dto.dto_auth import AccountResponse, RegisterBody
from app.bll import bll_accounts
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
