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

# Types de documents gérés par le responsable (US-016).
DOCUMENT_TYPE_LABEL_MIN, DOCUMENT_TYPE_LABEL_MAX = 2, 100
DELAY_DAYS_MIN, DELAY_DAYS_MAX = 1, 365


class AttachmentKind(StrEnum):
    """Nature d'un fichier joint (SOLUTION_DESIGN.md §6, entité Piece)."""

    CARTE = "carte"
    JUSTIFICATIF = "justificatif"
    DOCUMENT_FINAL = "document_final"


# Pièces jointes (NFR § Sécurité ; epic-003-refinement.md Q4).
MAX_ATTACHMENT_BYTES = 4 * 1024 * 1024
MAX_ATTACHMENTS_PER_REQUEST = 5


# Statuts finaux (GLOSSARY.md) : la demande ne bouge plus ; ses pièces personnelles
# (carte, justificatifs) sont effacées à l'entrée dans l'un d'eux (ADR-010, US-014).
FINAL_STATUSES = frozenset({RequestStatus.REMISE, RequestStatus.REJETEE, RequestStatus.ANNULEE, RequestStatus.EXPIREE})
PERSONAL_ATTACHMENT_KINDS = frozenset({AttachmentKind.CARTE, AttachmentKind.JUSTIFICATIF})

# Messages sur une demande (US-023, epic-005-refinement.md Q2).
MAX_MESSAGE_LENGTH = 1000

# Évaluation de satisfaction (US-024, epic-005-refinement.md Q3) : « satisfait » = 4 ou 5.
RATING_MIN, RATING_MAX = 1, 5
SATISFIED_FROM = 4
MAX_RATING_COMMENT = 500
