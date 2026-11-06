"""Fournit à chaque requête les dépôts de la DAL, ouverts sur une session."""

from collections.abc import Iterator

from fastapi import Depends

from app.dal.dal_requests import RequestRepository
from app.dal.dal_users import UserRepository
from app.dal.database import get_db


def get_request_repository(db=Depends(get_db)) -> Iterator[RequestRepository]:
    yield RequestRepository(db)


def get_user_repository(db=Depends(get_db)) -> Iterator[UserRepository]:
    yield UserRepository(db)
