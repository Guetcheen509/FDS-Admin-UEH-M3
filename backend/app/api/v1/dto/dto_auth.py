from datetime import datetime

from pydantic import BaseModel, Field


class RegisterBody(BaseModel):
    """Aucun champ de rôle : un compte créé par inscription est toujours étudiant."""

    first_name: str = Field(max_length=200)
    last_name: str = Field(max_length=200)
    email: str = Field(max_length=320)
    student_number: str = Field(max_length=100)
    password: str = Field(max_length=200)


class AccountResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    student_number: str | None
    role: str


class LoginBody(BaseModel):
    email: str = Field(max_length=320)
    password: str = Field(max_length=200)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
    account: AccountResponse


class ForgotPasswordBody(BaseModel):
    email: str = Field(max_length=320)


class ResetPasswordBody(BaseModel):
    token: str = Field(max_length=200)
    password: str = Field(max_length=200)


class MessageResponse(BaseModel):
    detail: str
