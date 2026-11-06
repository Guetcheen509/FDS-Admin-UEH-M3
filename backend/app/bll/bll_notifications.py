"""E-mails de suivi (US-015, PRD §6 capacité 11) : un accusé de réception à la
soumission, puis un e-mail à chaque changement de statut.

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
            "Vous pouvez déposer une nouvelle demande corrigée depuis l'application.\n"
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
        f"Suivre votre demande : {settings.frontend_url.rstrip('/')}/mes-demandes\n\n"
        f"{SIGNATURE}"
    )
    return OutgoingEmail(to=view.student_email, subject=f"FDS Admin — {ticket} : {STATUS_LABEL[status]}", body=body)
