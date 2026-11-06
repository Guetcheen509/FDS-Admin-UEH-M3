"""Valeurs fermées du domaine (GLOSSARY.md, SOLUTION_DESIGN.md §6).

Une seule définition : la base (contraintes CHECK), la BLL et l'API lisent
toutes ces listes ici.
"""

from enum import StrEnum


class RequestStatus(StrEnum):
    """Statut d'une demande. Les valeurs sont celles stockées en base."""

    SOUMISE = "soumise"
    RECUE = "recue"
    EN_TRAITEMENT = "en_traitement"
    PRETE = "prete"
    REMISE = "remise"
    REJETEE = "rejetee"
    ANNULEE = "annulee"
    EXPIREE = "expiree"


class Role(StrEnum):
    ETUDIANT = "etudiant"
    AGENT = "agent"
    RESPONSABLE = "responsable"


# Années d'études, dans l'ordre du GLOSSARY.md.
STUDY_YEARS: tuple[str, ...] = (
    "MPC-I", "MPC-II",
    "EN-I", "EN-II", "EN-III",
    "EM-I", "EM-II", "EM-III",
    "GC-I", "GC-II", "GC-III",
    "AR-I", "AR-II", "AR-III",
    "LC-I", "LC-II", "LC-III", "LC-IV",
    "TOPO-I", "TOPO-II",
)

DEFAULT_DELAY_DAYS = 8
