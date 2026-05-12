"""
app/core/constants.py
=====================
Constantes globales de l'application.

Architecture :
    - Valeurs immuables utilisées dans toute l'application
    - Regroupement par domaine fonctionnel
    - Facilite la maintenance et évite la duplication

Usage :
    from app.core.constants import SessionConstants
    
    ttl = SessionConstants.DEFAULT_TTL_SECONDS
"""

from enum import Enum


# ==============================================================================
# AUTHENTIFICATION & SESSIONS
# ==============================================================================

class SessionConstants:
    """Constantes liées aux sessions HTTP."""
    
    # Durée de vie par défaut d'une session (1 heure)
    DEFAULT_TTL_SECONDS: int = 3600
    
    # Durée de vie maximale d'une session (7 jours)
    MAX_TTL_SECONDS: int = 7 * 24 * 3600
    
    # Nom du cookie de session
    COOKIE_NAME: str = "session_id"
    
    # Durée avant expiration du token de vérification email (24h)
    EMAIL_VERIFICATION_TTL_HOURS: int = 24
    
    # Durée avant expiration du token de reset password (1h)
    PASSWORD_RESET_TTL_HOURS: int = 1


class PasswordConstants:
    """Constantes liées aux mots de passe."""
    
    # Longueur minimale du mot de passe
    MIN_LENGTH: int = 8
    
    # Longueur maximale du mot de passe
    MAX_LENGTH: int = 128
    
    # Coût bcrypt (nombre de rounds) - augmenter en production
    BCRYPT_ROUNDS: int = 12


class RoleNames(str, Enum):
    """
    Énumération des rôles disponibles dans l'application.
    
    Utiliser une Enum garantit la cohérence et évite les typos.
    """
    
    USER = "user"
    EDITOR = "editor"
    ADMIN = "admin"
    
    @classmethod
    def get_default(cls) -> "RoleNames":
        """Retourne le rôle par défaut pour les nouveaux utilisateurs."""
        return cls.USER


# ==============================================================================
# VALIDATION
# ==============================================================================

class ValidationPatterns:
    """Expressions régulières pour la validation."""
    
    # Username : lettres, chiffres, tirets et underscores uniquement
    USERNAME_PATTERN: str = r"^[a-zA-Z0-9_-]+$"
    
    # Mot de passe fort : au moins 1 majuscule, 1 minuscule, 1 chiffre
    PASSWORD_STRONG_PATTERN: str = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).+$"


# ==============================================================================
# PAGINATION
# ==============================================================================

class PaginationConstants:
    """Constantes pour la pagination des résultats."""
    
    # Nombre d'éléments par page par défaut
    DEFAULT_PAGE_SIZE: int = 20
    
    # Nombre maximum d'éléments par page
    MAX_PAGE_SIZE: int = 100
    
    # Page par défaut
    DEFAULT_PAGE: int = 1


# ==============================================================================
# CACHE
# ==============================================================================

class CacheConstants:
    """Constantes pour le système de cache."""
    
    # TTL par défaut du cache (5 minutes)
    DEFAULT_TTL_SECONDS: int = 300
    
    # Préfixes de clés de cache
    USER_CACHE_PREFIX: str = "user:"
    SESSION_CACHE_PREFIX: str = "session:"
    DOCUMENT_CACHE_PREFIX: str = "document:"


# ==============================================================================
# LIMITES DE TAUX (RATE LIMITING)
# ==============================================================================

class RateLimitConstants:
    """Constantes pour le rate limiting."""
    
    # Nombre maximum de tentatives de connexion par IP (par heure)
    LOGIN_ATTEMPTS_PER_HOUR: int = 5
    
    # Nombre maximum de requêtes API par utilisateur (par minute)
    API_REQUESTS_PER_MINUTE: int = 60
    
    # Durée du blocage après dépassement (en secondes)
    BLOCK_DURATION_SECONDS: int = 3600


# ==============================================================================
# MESSAGES SYSTÈME
# ==============================================================================

class SystemMessages:
    """Messages système standardisés."""
    
    # Succès
    ACCOUNT_CREATED: str = "Compte créé avec succès. Vérifiez votre email."
    EMAIL_VERIFIED: str = "Email vérifié avec succès."
    PASSWORD_UPDATED: str = "Mot de passe mis à jour avec succès."
    LOGOUT_SUCCESS: str = "Déconnexion réussie."
    
    # Erreurs
    INVALID_CREDENTIALS: str = "Identifiants invalides."
    ACCOUNT_INACTIVE: str = "Compte désactivé."
    EMAIL_NOT_VERIFIED: str = "Veuillez vérifier votre adresse email."
    SESSION_EXPIRED: str = "Session expirée, veuillez vous reconnecter."
    SUSPICIOUS_ACTIVITY: str = "Activité suspecte détectée."
