"""Comptes du personnel administratif — réservé à l'administrateur du système (PRD §9).

Aucun écran de l'application ne crée un agent ou un responsable : ce script le
fait, depuis le poste de l'administrateur du système, sur la base désignée par
DATABASE_URL (backend/.env ou variable du terminal).

Depuis backend/ :
    python -m tools.manage_staff create --role agent --first-name Marie --last-name Pierre --email marie@exemple.com
    python -m tools.manage_staff set-password --email marie@exemple.com

Le mot de passe est toujours saisi au clavier, deux fois, sans écho : jamais en
argument (il resterait dans l'historique du terminal), jamais affiché.
"""

import argparse
import getpass
import sys
from collections.abc import Callable

from app.bll import bll_accounts
from app.core.exceptions import AppError
from app.dal.dal_users import UserRepository
from app.dal.database import SessionLocal

ROLE_LABELS = {"agent": "agent administratif", "responsable": "responsable administratif"}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m tools.manage_staff", description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create", help="créer un compte d'agent ou de responsable")
    create.add_argument("--role", required=True, help="agent ou responsable")
    create.add_argument("--first-name", required=True)
    create.add_argument("--last-name", required=True)
    create.add_argument("--email", required=True)

    reset = commands.add_parser("set-password", help="changer le mot de passe d'un agent ou d'un responsable")
    reset.add_argument("--email", required=True)
    return parser


def _ask_password(prompt: Callable[[str], str]) -> str | None:
    first = prompt("Mot de passe (8 caractères minimum) : ")
    second = prompt("Confirmez le mot de passe : ")
    return first if first == second else None


def main(
    argv: list[str] | None = None,
    prompt: Callable[[str], str] = getpass.getpass,
    out: Callable[[str], None] = print,
    session_factory=SessionLocal,
) -> int:
    args = _parser().parse_args(argv)
    password = _ask_password(prompt)
    if password is None:
        out("Erreur : les deux mots de passe ne sont pas identiques. Rien n'a été modifié.")
        return 1

    session = session_factory()
    try:
        repo = UserRepository(session)
        if args.command == "create":
            user = bll_accounts.create_staff(repo, args.role, args.first_name, args.last_name, args.email, password)
            out(f"Compte {ROLE_LABELS[user.role.value]} créé : {user.first_name} {user.last_name} <{user.email}>.")
        else:
            user = bll_accounts.set_staff_password(repo, args.email, password)
            out(f"Mot de passe changé pour {user.email} ; le compte est débloqué.")
        return 0
    except AppError as error:
        out(f"Erreur : {getattr(error, 'message', str(error))} Rien n'a été modifié.")
        return 1
    finally:
        session.close()


if __name__ == "__main__":
    # Accents lisibles dans tous les terminaux Windows (PowerShell, Git Bash).
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
