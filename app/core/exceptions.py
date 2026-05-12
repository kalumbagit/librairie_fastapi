"""
app/core/exceptions.py
======================
Exceptions personnalisées pour une gestion d'erreurs cohérente.

Architecture :
    - Hiérarchie d'exceptions métier héritant de BaseAppException
    - Chaque exception porte son code HTTP et son message
    - Facilite le logging et le debugging

Usage :
    raise UserNotFoundException(user_id=123)
    raise InvalidCredentialsException()
"""

from typing import Any, Optional


class BaseAppException(Exception):
    """
    Exception de base pour toutes les erreurs métier de l'application.
    
    Attributes:
        message: Message d'erreur lisible par l'utilisateur
        status_code: Code HTTP correspondant à l'erreur
        details: Informations supplémentaires pour le debugging
    """
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


# ==============================================================================
# EXCEPTIONS D'AUTHENTIFICATION (4xx)
# ==============================================================================

class AuthenticationException(BaseAppException):
    """Erreur d'authentification générique."""
    
    def __init__(self, message: str = "Échec de l'authentification", **details):
        super().__init__(message=message, status_code=401, details=details)


class InvalidCredentialsException(AuthenticationException):
    """Identifiants invalides (email/username ou mot de passe incorrect)."""
    
    def __init__(self):
        super().__init__(message="Identifiants invalides")


class InvalidTokenException(AuthenticationException):
    """Token JWT invalide ou expiré."""
    
    def __init__(self, reason: str = "Token invalide ou expiré"):
        super().__init__(message=reason)


class SessionExpiredException(AuthenticationException):
    """Session HTTP expirée ou révoquée."""
    
    def __init__(self):
        super().__init__(message="Session expirée, veuillez vous reconnecter")


class SuspiciousSessionException(AuthenticationException):
    """Tentative d'utilisation d'une session depuis une IP/User-Agent différent."""
    
    def __init__(self):
        super().__init__(
            message="Activité suspecte détectée, veuillez vous reconnecter",
            ip_mismatch=True,
        )


# ==============================================================================
# EXCEPTIONS D'AUTORISATION (403)
# ==============================================================================

class AuthorizationException(BaseAppException):
    """Erreur d'autorisation générique."""
    
    def __init__(self, message: str = "Accès refusé", **details):
        super().__init__(message=message, status_code=403, details=details)


class InsufficientPermissionsException(AuthorizationException):
    """L'utilisateur n'a pas les permissions requises."""
    
    def __init__(self, required_role: Optional[str] = None):
        message = "Permissions insuffisantes"
        if required_role:
            message += f" (rôle requis : {required_role})"
        super().__init__(message=message, required_role=required_role)


class AccountInactiveException(AuthorizationException):
    """Compte utilisateur désactivé."""
    
    def __init__(self):
        super().__init__(message="Compte désactivé")


class EmailNotVerifiedException(AuthorizationException):
    """Email non vérifié."""
    
    def __init__(self):
        super().__init__(message="Veuillez vérifier votre adresse email")


# ==============================================================================
# EXCEPTIONS DE RESSOURCES (404, 409)
# ==============================================================================

class ResourceNotFoundException(BaseAppException):
    """Ressource introuvable."""
    
    def __init__(self, resource_type: str, identifier: Any):
        super().__init__(
            message=f"{resource_type} introuvable",
            status_code=404,
            details={"resource_type": resource_type, "identifier": identifier},
        )


class UserNotFoundException(ResourceNotFoundException):
    """Utilisateur introuvable."""
    
    def __init__(self, user_id: Optional[int] = None, identifier: Optional[str] = None):
        super().__init__(
            resource_type="Utilisateur",
            identifier=user_id or identifier or "inconnu",
        )


class ResourceConflictException(BaseAppException):
    """Conflit de ressource (doublon, contrainte unique violée)."""
    
    def __init__(self, message: str, **details):
        super().__init__(message=message, status_code=409, details=details)


class EmailAlreadyExistsException(ResourceConflictException):
    """Adresse email déjà utilisée."""
    
    def __init__(self, email: str):
        super().__init__(
            message="Cette adresse email est déjà utilisée",
            email=email,
        )


class UsernameAlreadyExistsException(ResourceConflictException):
    """Nom d'utilisateur déjà pris."""
    
    def __init__(self, username: str):
        super().__init__(
            message="Ce nom d'utilisateur est déjà pris",
            username=username,
        )


# ==============================================================================
# EXCEPTIONS DE VALIDATION (422)
# ==============================================================================

class ValidationException(BaseAppException):
    """Erreur de validation des données."""
    
    def __init__(self, message: str, field: Optional[str] = None, **details):
        super().__init__(
            message=message,
            status_code=422,
            details={"field": field, **details},
        )


class WeakPasswordException(ValidationException):
    """Mot de passe trop faible."""
    
    def __init__(self, reason: str):
        super().__init__(
            message=f"Mot de passe trop faible : {reason}",
            field="password",
        )


# ==============================================================================
# EXCEPTIONS SYSTÈME (500)
# ==============================================================================

class SystemException(BaseAppException):
    """Erreur système générique."""
    
    def __init__(self, message: str = "Erreur interne du serveur", **details):
        super().__init__(message=message, status_code=500, details=details)


class EmailDeliveryException(SystemException):
    """Échec d'envoi d'email."""
    
    def __init__(self, recipient: str, reason: Optional[str] = None):
        message = f"Impossible d'envoyer l'email à {recipient}"
        if reason:
            message += f" : {reason}"
        super().__init__(message=message, recipient=recipient, reason=reason)


class DatabaseException(SystemException):
    """Erreur de base de données."""
    
    def __init__(self, operation: str, reason: Optional[str] = None):
        message = f"Erreur base de données lors de : {operation}"
        if reason:
            message += f" ({reason})"
        super().__init__(message=message, operation=operation, reason=reason)
