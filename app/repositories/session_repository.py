"""
app/repositories/session_repository.py
=======================================
Repository pour la gestion des sessions HTTP utilisateur.

Architecture :
    - Pattern Repository pour l'abstraction de la persistance
    - Gestion du cycle de vie des sessions (création, validation, révocation)
    - Sécurité renforcée avec tracking IP et User-Agent
    - Support du sliding expiration (renouvellement automatique)

Responsabilités :
    - CRUD des sessions en base de données
    - Validation de l'expiration et de la révocation
    - Nettoyage des sessions expirées

Usage :
    session_repo = SessionRepository(db)
    session = session_repo.create_session(user_id=1, session_id="uuid", ...)
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.core.constants import SessionConstants
from app.core.logging_config import get_logger
from app.repositories.models import UserSession

# Logger pour tracer les opérations de session
logger = get_logger(__name__)


class SessionRepository:
    """
    Repository pour les opérations CRUD sur les sessions utilisateur.
    
    Les sessions HTTP sont stockées en base de données pour permettre :
    - La révocation immédiate (déconnexion)
    - Le tracking de sécurité (IP, User-Agent)
    - La gestion multi-device (plusieurs sessions par utilisateur)
    - L'audit des connexions
    
    Attributes:
        db: Session SQLAlchemy pour les opérations de base de données
    """
    
    def __init__(self, db: Session) -> None:
        """
        Initialise le repository avec une session de base de données.
        
        Args:
            db: Session SQLAlchemy active
        """
        self.db = db

    # ==========================================================================
    # CRÉATION DE SESSION
    # ==========================================================================

    def create_session(
        self,
        user_id: int,
        session_id: str,
        ip: str,
        ua: str,
        ttl_seconds: int = SessionConstants.DEFAULT_TTL_SECONDS,
    ) -> UserSession:
        """
        Crée une nouvelle session utilisateur en base de données.
        
        La session est créée avec :
        - Un identifiant unique (UUID)
        - Une date d'expiration calculée (now + ttl)
        - L'IP et le User-Agent pour la sécurité
        - Le statut non-révoqué
        
        Args:
            user_id: Identifiant de l'utilisateur
            session_id: Identifiant unique de la session (UUID)
            ip: Adresse IP du client
            ua: User-Agent du navigateur
            ttl_seconds: Durée de vie de la session en secondes
        
        Returns:
            Session créée et persistée
        
        Raises:
            IntegrityError: Si le session_id existe déjà (collision UUID)
        """
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(seconds=ttl_seconds)
        
        logger.info(
            f"Création session pour user_id={user_id}, "
            f"expire dans {ttl_seconds}s (à {expires_at})"
        )
        
        session = UserSession(
            id=session_id,
            user_id=user_id,
            created_at=now,
            expires_at=expires_at,
            last_activity=now,
            ip_address=ip,
            user_agent=ua,
            is_revoked=False,
        )
        
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        logger.debug(f"Session créée: {session_id}")
        return session

    # ==========================================================================
    # LECTURE ET VALIDATION
    # ==========================================================================

    def get_session(self, session_id: str) -> Optional[UserSession]:
        """
        Récupère une session valide par son identifiant.
        
        Une session est considérée valide si :
        - Elle existe en base de données
        - Elle n'est pas révoquée (is_revoked = False)
        - Elle n'est pas expirée (expires_at > now)
        
        Args:
            session_id: Identifiant unique de la session
        
        Returns:
            Session valide ou None si invalide/expirée/révoquée
        """
        logger.debug(f"Récupération session: {session_id}")
        
        session = self.db.query(UserSession).filter(
            UserSession.id == session_id,
            UserSession.is_revoked == False,  # noqa: E712
            UserSession.expires_at > datetime.now(timezone.utc),
        ).first()
        
        if not session:
            logger.warning(f"Session invalide ou expirée: {session_id}")
        
        return session

    # ==========================================================================
    # MISE À JOUR
    # ==========================================================================

    def update_activity(self, session_id: str) -> None:
        """
        Met à jour le timestamp de dernière activité (sliding expiration).
        
        Appelé à chaque requête authentifiée pour maintenir la session
        active tant que l'utilisateur est actif.
        
        Note: Cette implémentation ne prolonge PAS automatiquement expires_at.
        Pour un vrai sliding expiration, il faudrait aussi mettre à jour
        expires_at = now + ttl.
        
        Args:
            session_id: Identifiant de la session à mettre à jour
        """
        logger.debug(f"Mise à jour activité session: {session_id}")
        
        self.db.query(UserSession).filter(
            UserSession.id == session_id
        ).update(
            {"last_activity": datetime.now(timezone.utc)},
            synchronize_session=False,
        )
        self.db.commit()

    # ==========================================================================
    # RÉVOCATION
    # ==========================================================================

    def revoke_session(self, session_id: str) -> None:
        """
        Révoque une session spécifique (déconnexion).
        
        La session est marquée comme révoquée mais pas supprimée,
        permettant l'audit des connexions passées.
        
        Args:
            session_id: Identifiant de la session à révoquer
        """
        logger.info(f"Révocation session: {session_id}")
        
        self.db.query(UserSession).filter(
            UserSession.id == session_id
        ).update(
            {"is_revoked": True},
            synchronize_session=False,
        )
        self.db.commit()

    def revoke_all_user_sessions(
        self,
        user_id: int,
        keep_current: Optional[str] = None,
    ) -> None:
        """
        Révoque toutes les sessions d'un utilisateur.
        
        Utilisé lors de :
        - Changement de mot de passe (sécurité)
        - Déconnexion de tous les appareils
        - Désactivation du compte
        
        Args:
            user_id: Identifiant de l'utilisateur
            keep_current: ID de session à préserver (optionnel)
        """
        logger.info(
            f"Révocation de toutes les sessions pour user_id={user_id}"
            + (f" (sauf {keep_current})" if keep_current else "")
        )
        
        query = self.db.query(UserSession).filter(
            UserSession.user_id == user_id
        )
        
        if keep_current:
            query = query.filter(UserSession.id != keep_current)
        
        query.update(
            {"is_revoked": True},
            synchronize_session=False,
        )
        self.db.commit()

    # ==========================================================================
    # MAINTENANCE
    # ==========================================================================

    def purge_expired_sessions(self) -> int:
        """
        Supprime physiquement les sessions expirées depuis plus de 7 jours.
        
        Tâche de maintenance à exécuter périodiquement (cron job)
        pour éviter la croissance infinie de la table.
        
        Returns:
            Nombre de sessions supprimées
        """
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=7)
        logger.info(f"Nettoyage des sessions expirées avant {cutoff_date}")
        
        deleted = self.db.query(UserSession).filter(
            UserSession.expires_at < cutoff_date
        ).delete(synchronize_session=False)
        
        self.db.commit()
        logger.info(f"{deleted} sessions expirées supprimées")
        return deleted