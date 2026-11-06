"""Hachage des mots de passe (NFR § Sécurité : bcrypt).

bcrypt ne lit que les 72 premiers octets d'un mot de passe (et la version 5
refuse au-delà). Le mot de passe est donc d'abord condensé en SHA-256, encodé
en base64 (44 octets), puis haché par bcrypt : aucune longueur n'est tronquée
ni refusée. Ne jamais journaliser un mot de passe ni un hachage.
"""

import base64
import hashlib

import bcrypt
import jwt


def _prehash(password: str) -> bytes:
    return base64.b64encode(hashlib.sha256(password.encode("utf-8")).digest())


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_prehash(password), bcrypt.gensalt()).decode("ascii")


def verify_password(password: str, password_hash: str | None) -> bool:
    if not password_hash:
        return False
    try:
        return bcrypt.checkpw(_prehash(password), password_hash.encode("ascii"))
    except ValueError:
        return False


# --- Jetons de connexion (US-007, SOLUTION_DESIGN.md §7, ADR-009) ---

JWT_ALGORITHM = "HS256"


def create_access_token(user_id: int, role: str, issued_at, lifetime, secret: str) -> str:
    """Jeton signé qui ne porte que l'identifiant, le rôle et les dates."""
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": int(issued_at.timestamp()),
        "exp": int((issued_at + lifetime).timestamp()),
    }
    return jwt.encode(payload, secret, algorithm=JWT_ALGORITHM)


def read_access_token(token: str, secret: str) -> dict | None:
    """Le contenu d'un jeton valide, ou None s'il est absent, falsifié ou expiré."""
    try:
        return jwt.decode(token, secret, algorithms=[JWT_ALGORITHM], options={"require": ["sub", "exp", "iat"]})
    except jwt.PyJWTError:
        return None
