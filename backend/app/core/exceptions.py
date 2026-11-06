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


class DemoStudentMissingError(AppError):
    """L'étudiant émulé du squelette n'est pas en base : migration non appliquée."""


class InvalidStatusFilterError(InvalidRequestError):
    message = "Ce statut n'existe pas."


class RequestNotFoundError(AppError):
    message = "Cette demande n'existe pas."


class TransitionNotAllowedError(AppError):
    """Transition hors de la machine à états, ou demande déjà changée entre-temps."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class DemoAgentMissingError(AppError):
    """L'agent émulé du squelette n'est pas en base : migration 0002 non appliquée."""
