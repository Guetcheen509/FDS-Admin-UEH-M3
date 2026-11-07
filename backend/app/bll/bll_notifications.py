"""E-mails de suivi (US-015, PRD §6 capacité 11) : un accusé de réception à la
soumission, puis un e-mail à chaque changement de statut.

Enrichis (US-021, capacité 12) : un lien vers la demande elle-même ; « faire une
nouvelle demande » après un rejet ou une expiration ; un e-mail quand le document
final est déposé, avec le lien pour le télécharger.

La BLL prépare le message (`OutgoingEmail`) ; la route le confie à une tâche
d'arrière-plan et à `dal_email` (Brevo). Aucun contenu de pièce, aucun mot de
passe, aucun jeton dans un e-mail.
"""

from app.core.config import settings
from app.entities.ent_reference import RequestStatus
from app.entities.ent_request import OutgoingEmail, RequestView

SIGNATURE = "Faculté des Sciences — FDS Admin"

STATUS_TEXT = {
    RequestStatus.SOUMISE: "a bien été enregistrée",
    RequestStatus.RECUE: "a été reçue par le secrétariat",
    RequestStatus.EN_TRAITEMENT: "est en cours de traitement",
    RequestStatus.PRETE: "est prête",
    RequestStatus.REMISE: "vous a été remise : le dossier est clos",
    RequestStatus.REJETEE: "a été rejetée",
    RequestStatus.ANNULEE: "a été annulée",
    RequestStatus.EXPIREE: "a expiré sans avoir été traitée",
}

STATUS_LABEL = {
    RequestStatus.SOUMISE: "Soumise",
    RequestStatus.RECUE: "Reçue",
    RequestStatus.EN_TRAITEMENT: "En traitement",
    RequestStatus.PRETE: "Prête",
    RequestStatus.REMISE: "Remise",
    RequestStatus.REJETEE: "Rejetée",
    RequestStatus.ANNULEE: "Annulée",
    RequestStatus.EXPIREE: "Expirée",
}


def _base() -> str:
    return settings.frontend_url.rstrip("/")


def request_link(request_id: int) -> str:
    """Ouvre « Mes demandes » sur cette demande (après connexion si besoin)."""
    return f"{_base()}/mes-demandes?demande={request_id}"


def new_request_link() -> str:
    return f"{_base()}/nouvelle-demande"


def _details(status: RequestStatus, reason: str | None, ticket: str) -> str:
    if status is RequestStatus.SOUMISE:
        return "Conservez votre numéro de ticket : il vous sera demandé au secrétariat.\n"
    if status is RequestStatus.PRETE:
        return (
            "Votre document est prêt. Présentez-vous au secrétariat de la Faculté avec votre numéro "
            f"de ticket ({ticket}) et votre carte d'étudiant pour le retirer.\n"
        )
    if status is RequestStatus.REJETEE:
        return (
            f"Motif : {reason or 'non précisé'}\n"
            f"Vous pouvez déposer une nouvelle demande corrigée : {new_request_link()}\n"
        )
    if status is RequestStatus.EXPIREE:
        return (
            "Aucun agent ne l'a prise en charge dans le délai prévu ; votre carte et vos pièces ont été effacées.\n"
            f"Vous pouvez déposer une nouvelle demande : {new_request_link()}\n"
        )
    return ""


def status_email(view: RequestView, status: RequestStatus, reason: str | None = None) -> OutgoingEmail | None:
    """L'e-mail à envoyer à l'étudiant quand sa demande prend le statut `status`.

    None si l'étudiant n'a pas d'adresse (cas impossible pour un compte réel).
    """
    if not view.student_email:
        return None
    ticket = view.request.ticket
    body = (
        f"Bonjour {view.student_first_name},\n\n"
        f"Votre demande « {view.document_type_label} » (ticket {ticket}) {STATUS_TEXT[status]}.\n"
        f"Statut : {STATUS_LABEL[status]}.\n\n"
        f"{_details(status, reason, ticket)}"
        f"Voir votre demande : {request_link(view.request.id)}\n\n"
        f"{SIGNATURE}"
    )
    return OutgoingEmail(to=view.student_email, subject=f"FDS Admin — {ticket} : {STATUS_LABEL[status]}", body=body)


def final_document_email(view: RequestView) -> OutgoingEmail | None:
    """Le document final vient d'être déposé (US-019) : où le télécharger (US-021)."""
    if not view.student_email:
        return None
    ticket = view.request.ticket
    body = (
        f"Bonjour {view.student_first_name},\n\n"
        f"Le document final de votre demande « {view.document_type_label} » (ticket {ticket}) est disponible.\n"
        "Ouvrez votre demande, après connexion, et cliquez sur « Télécharger le document final » : "
        f"{request_link(view.request.id)}\n\n"
        "Le secrétariat enregistrera la remise quand vous retirerez l'original, avec votre ticket et votre carte "
        "d'étudiant.\n\n"
        f"{SIGNATURE}"
    )
    return OutgoingEmail(to=view.student_email, subject=f"FDS Admin — {ticket} : document final disponible", body=body)


def new_message_email(view: RequestView) -> OutgoingEmail | None:
    """L'agent a écrit sur la demande (US-023) : le lien, jamais le texte du message."""
    if not view.student_email:
        return None
    ticket = view.request.ticket
    body = (
        f"Bonjour {view.student_first_name},\n\n"
        f"Le secrétariat vous a écrit au sujet de votre demande « {view.document_type_label} » (ticket {ticket}).\n"
        f"Lisez le message et répondez, après connexion : {request_link(view.request.id)}\n\n"
        f"{SIGNATURE}"
    )
    return OutgoingEmail(to=view.student_email, subject=f"FDS Admin — {ticket} : nouveau message", body=body)
