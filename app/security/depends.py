"""
Dépendances FastAPI pour l'authentification par session HTTP.
Le cookie 'session_id' contient l'identifiant de session stocké en base.
La vérification inclut l'adresse IP et le User‑Agent pour contrer le vol de session.
"""

from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging_config import get_logger
from app.infrastructure.database import get_db
from app.repositories.models import User
from app.services.auth_service import AuthService

logger = get_logger(__name__)


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    """
    Extrait le session_id du cookie, le valide auprès du service d'authentification
    et retourne l'utilisateur correspondant.

    La validation vérifie :
        - existence de la session en base
        - non-expiration
        - non-révocation
        - correspondance de l'IP et du User‑Agent avec ceux enregistrés lors de la création

    Lève HTTP 401 si échec (cookie absent, session invalide, IP/UA modifiés, utilisateur inactif).
    """
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=settings.errors.auth_failed,
            headers={"WWW-Authenticate": "Cookie"},
        )

    auth_service = AuthService(db, request)
    try:
        user = auth_service.get_current_user_from_session(session_id)
    except HTTPException as e:
        # On propage l'exception tell quelle (déjà formatée par le service)
        raise e

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Vérifie que l'utilisateur authentifié est actif (non désactivé)."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=settings.errors.user_inactive,
        )
    return current_user


def has_role(required_role: str):
    """
    Factory de dépendance pour le contrôle d'accès basé sur les rôles.

    Usage :
        @router.get("/admin", dependencies=[Depends(has_role("admin"))])
    """
    def role_checker(user: User = Depends(get_current_active_user)) -> User:
        if not any(role.name == required_role for role in user.roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=settings.errors.permission_denied,
            )
        return user
    return role_checker


async def get_current_user_optional(
    request: Request,
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    Variante de get_current_user qui retourne None au lieu de lever une exception
    si l'authentification échoue (cookie absent ou session invalide).

    Utile pour les routes accessibles à la fois aux utilisateurs authentifiés et non-authentifiés.
    """
    session_id = request.cookies.get("session_id")
    
    if not session_id:
        logger.debug("Aucun cookie session_id trouvé")
        return None

    logger.debug(f"Cookie session_id trouvé: {session_id}")
    
    auth_service = AuthService(db, request)
    try:
        user = auth_service.get_current_user_from_session(session_id)
        logger.info(f"Utilisateur authentifié: user_id={user.id}, email={user.email}")
        return user
    except Exception as e:
        logger.warning(f"Échec de récupération de l'utilisateur: {e}")
        return None


