class AppError(Exception):
    """Base de chaque exception de domaine que ce service lève."""


# --- Niveau persistance : levées par la DAL, génériques pour toute entity ---


class NotFoundError(AppError):
    pass


class DuplicateKeyError(AppError):
    pass


# --- Niveau métier : levées par la BLL, spécifiques et porteuses de sens ---
# Chacune est traduite en réponse HTTP dans core/exception_handlers.py, et
# nulle part ailleurs.


class InvalidRequestError(AppError):
    """Une demande refusée pour une règle métier : le message s'adresse à l'étudiant."""

    message = "Demande invalide."

    def __init__(self, detail: object = None) -> None:
        super().__init__(self.message)
        self.detail = detail


class DocumentTypeNotFoundError(InvalidRequestError):
    message = "Ce type de document n'existe pas ou n'est plus proposé."


class StudyYearRequiredError(InvalidRequestError):
    message = "Précisez l'année d'études concernée par ce document."


class InvalidStudyYearError(InvalidRequestError):
    message = "Cette année d'études ne fait pas partie de la liste."


class StudyYearNotAllowedError(InvalidRequestError):
    message = "Ce type de document ne concerne pas une année d'études."


class InvalidStatusFilterError(InvalidRequestError):
    message = "Ce statut n'existe pas."


class RequestNotFoundError(AppError):
    message = "Cette demande n'existe pas."


class TransitionNotAllowedError(AppError):
    """Transition hors de la machine à états, ou demande déjà changée entre-temps."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


# --- Comptes (epic-002) ---


class InvalidAccountError(InvalidRequestError):
    message = "Les informations du compte ne sont pas valides."


class MissingNameError(InvalidAccountError):
    message = "Indiquez votre prénom et votre nom."


class InvalidEmailError(InvalidAccountError):
    message = "Cette adresse e-mail n'est pas valide."


class InvalidStudentNumberError(InvalidAccountError):
    message = "Le matricule doit compter de 3 à 50 caractères : lettres, chiffres ou tirets."


class PasswordTooShortError(InvalidAccountError):
    message = "Le mot de passe doit compter au moins 8 caractères."


class ConflictError(AppError):
    """Une ressource qui existe déjà : traduite en 409."""

    message = "Cette ressource existe déjà."


class EmailAlreadyUsedError(ConflictError):
    message = "Un compte existe déjà avec cette adresse e-mail."


class StudentNumberAlreadyUsedError(ConflictError):
    message = "Ce matricule est déjà utilisé par un compte."


class AuthenticationError(AppError):
    """Pas de session valide : traduite en 401."""

    message = "Connectez-vous pour continuer."


class InvalidCredentialsError(AuthenticationError):
    # Même message pour un e-mail inconnu et un mauvais mot de passe (epic-002 Q5).
    message = "Adresse e-mail ou mot de passe incorrect."


class AccountLockedError(AppError):
    """Trop d'échecs : traduite en 423 avec le temps restant."""

    def __init__(self, minutes_left: int) -> None:
        self.message = (
            "Trop de tentatives : ce compte est bloqué pour 15 minutes. "
            f"Réessayez dans {minutes_left} minute{'s' if minutes_left > 1 else ''}."
        )
        super().__init__(self.message)


# --- Comptes du personnel (US-008) ---


class InvalidStaffRoleError(InvalidAccountError):
    message = "Le rôle d'un compte du personnel est « agent » ou « responsable »."


class StaffAccountNotFoundError(InvalidAccountError):
    message = "Aucun compte d'agent ou de responsable n'a cette adresse e-mail."


# --- Contrôle d'accès (US-009) ---


class ForbiddenError(AppError):
    """Connecté, mais le rôle ne permet pas cette action : traduite en 403."""

    message = "Votre rôle ne permet pas cette action."


# --- Mot de passe oublié (US-010) ---


class InvalidResetTokenError(AppError):
    """Lien inconnu, déjà utilisé ou expiré : traduite en 400."""

    message = "Ce lien n'est plus valable. Demandez-en un nouveau."


# --- Pièces jointes (US-011) ---


class StudentCardRequiredError(InvalidRequestError):
    message = "Joignez une copie de votre carte d'étudiant."


class EmptyFileError(InvalidRequestError):
    message = "Un des fichiers est vide."


class FileTooLargeError(InvalidRequestError):
    message = "Chaque fichier doit faire 4 Mo au plus."


class TooManyFilesError(InvalidRequestError):
    message = "Une demande compte 5 fichiers au plus, carte d'étudiant comprise."


class UnsupportedFileTypeError(InvalidRequestError):
    message = "Seuls les fichiers PDF, JPG et PNG sont acceptés."


class AttachmentNotFoundError(AppError):
    message = "Ce fichier n'existe pas."


class AttachmentDeletedError(AppError):
    """Le fichier a été supprimé à la clôture de la demande (ADR-010) : 410."""

    def __init__(self, deleted_on: str) -> None:
        self.message = f"Cette pièce a été supprimée le {deleted_on}, à la clôture de la demande."
        super().__init__(self.message)


# --- Rejet (US-012) ---


class RejectionReasonRequiredError(InvalidRequestError):
    message = "Indiquez le motif du rejet."


class RejectionReasonTooLongError(InvalidRequestError):
    message = "Le motif du rejet compte 500 caractères au plus."


# --- Modification et annulation (US-013) ---


class RequestLockedError(TransitionNotAllowedError):
    """La demande n'est plus Soumise : l'étudiant ne peut plus la changer (409)."""

    def __init__(self) -> None:
        super().__init__("Une demande ne se modifie ou ne s'annule que tant qu'elle est Soumise.")


# --- Filtres et recherche (US-018) ---


class InvalidDateFilterError(InvalidRequestError):
    message = "Date invalide : utilisez le format AAAA-MM-JJ."


class DateRangeError(InvalidRequestError):
    message = "La date de début doit précéder la date de fin."


# --- Expiration automatique (US-017) ---


class CronTokenInvalidError(AppError):
    """Appel de la tâche planifiée sans le bon jeton : 401."""

    message = "Jeton de la tâche planifiée absent ou invalide."


class CronNotConfiguredError(AppError):
    """CRON_TOKEN n'est pas posé sur ce serveur : la route est fermée (503)."""

    message = "La tâche planifiée n'est pas configurée sur ce serveur."


# --- Document final (US-019) ---


class FinalDocumentNotPdfError(InvalidRequestError):
    message = "Le document final doit être un fichier PDF."


# --- Types de documents (US-016) ---


class DocumentTypeLabelError(InvalidRequestError):
    message = "Le libellé compte de 2 à 100 caractères."


class DelayDaysError(InvalidRequestError):
    message = "Le délai est un nombre entier de jours, de 1 à 365."


class DocumentTypeLabelUsedError(ConflictError):
    message = "Un type de document porte déjà ce libellé."


class DocumentTypeMissingError(AppError):
    """Type inconnu dans la gestion des types : traduite en 404."""

    message = "Ce type de document n'existe pas."


# --- Messages (US-023) ---


class EmptyMessageError(InvalidRequestError):
    message = "Écrivez votre message."


class MessageTooLongError(InvalidRequestError):
    message = "Un message compte 1 000 caractères au plus."


class ArchivedRequestError(TransitionNotAllowedError):
    """Une demande archivée est en lecture seule (US-022) : 409."""

    def __init__(self) -> None:
        super().__init__("Cette demande est archivée : elle ne peut plus être modifiée.")


# --- Évaluation de satisfaction (US-024) ---


class InvalidScoreError(InvalidRequestError):
    message = "La note va de 1 à 5."


class RatingCommentTooLongError(InvalidRequestError):
    message = "Le commentaire compte 500 caractères au plus."


class RatingNotAllowedError(TransitionNotAllowedError):
    """Pas encore remise, archivée, ou déjà évaluée : 409."""
