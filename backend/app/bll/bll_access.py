"""Droits d'accès (US-009) : PRD §5 et §9, SOLUTION_DESIGN.md §7.

L'ordre des contrôles est jeton (401, dans `bll_auth.current_user`), puis rôle
(403, ici), puis propriété (404, dans chaque fonction qui lit une demande).
"""

from app.core.exceptions import ForbiddenError
from app.entities.ent_reference import Role
from app.entities.ent_request import User

STAFF = (Role.AGENT, Role.RESPONSABLE)


def require_role(actor: User, *roles: Role) -> None:
    if actor.role not in roles:
        raise ForbiddenError()
