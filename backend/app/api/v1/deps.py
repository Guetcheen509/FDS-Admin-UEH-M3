"""Fournit à chaque requête les dépôts de la DAL, ouverts sur une session."""

from collections.abc import Iterator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.bll import bll_auth
from app.dal.dal_document_types import DocumentTypeRepository
from app.dal.dal_messages import MessageRepository
from app.dal.dal_ratings import RatingRepository
from app.dal.dal_requests import RequestRepository
from app.dal.dal_users import UserRepository
from app.dal.database import get_db


def get_request_repository(db=Depends(get_db)) -> Iterator[RequestRepository]:
    yield RequestRepository(db)


def get_document_type_repository(db=Depends(get_db)) -> Iterator[DocumentTypeRepository]:
    yield DocumentTypeRepository(db)


def get_message_repository(db=Depends(get_db)) -> Iterator[MessageRepository]:
    yield MessageRepository(db)


def get_rating_repository(db=Depends(get_db)) -> Iterator[RatingRepository]:
    yield RatingRepository(db)


def get_user_repository(db=Depends(get_db)) -> Iterator[UserRepository]:
    yield UserRepository(db)


_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    repo: UserRepository = Depends(get_user_repository),
):
    """Le compte connecté, ou 401 (jeton absent, falsifié, expiré, compte disparu)."""
    return bll_auth.current_user(repo, credentials.credentials if credentials else None)

