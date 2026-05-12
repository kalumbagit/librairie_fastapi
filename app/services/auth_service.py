"""
app/services/auth_service.py
=============================
Service d'authentification et de gestion des utilisateurs.

Architecture :
    - Pattern Service : encapsulation de la logique métier
    - Séparation des responsabilités : délégation aux repositories
    - Gestion robuste des erreurs avec exceptions personnalisées
    - Sécurité renforcée : sessions HTTP avec tracking IP/UA

Responsabilités :
    - Inscription et activation de compte
    - Authentification (login/logout)
    - Gestion des sessions HTTP
    - Vérification d'email
    - Réinitialisation de mot de passe

Usage :
    auth_service = AuthService(db, request)
    user = auth_service.login(credentials)
"""

import uuid
from datetime import timedelta
from typing import Optional, Tuple

from fastapi import Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.constants import RoleNames, SessionConstants
from app.core.exceptions import (
    AccountInactiveException,
    EmailAlreadyExistsException,
    EmailNotVerifiedException,
    InvalidCredentialsException,
    InvalidTokenException,
    SessionExpiredException,
    SuspiciousSessionException,
    UserNotFoundException,
    UsernameAlreadyExistsException,
)
from app.core.logging_config import get_logger
from app.repositories.models import User
from app.repositories.session_repository import SessionRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    UserLoginRequest,
    UserProfileResponse,
    UserRegisterRequest,
    UserRegisterResponse,
)
from app.security.security_password import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)
from app.services.email_service import EmailService

# Logger pour tracer les opérations d'authentification
logger = get_logger(__name__)


class AuthService:
    """
    Service d'authentification par sessions HTTP.
    
    Gère le cycle de vie complet de l'authentification :
    - Inscription en 2 étapes (email → mot de passe)
    - Connexion avec création de session
    - Validation de session avec sécurité renforcée
    - Déconnexion avec révocation de session
    
    Attributes:
        db: Session SQLAlchemy
        request: Requête HTTP courante (pour IP/UA)
        user_repo: Repository utilisateurs
        session_repo: Repository sessions
        email_service: Service d'envoi d'emails
    """

    def __init__(self, db: Session, request: Optional[Request] = None) -> None:
        """
        Initialise le service d'authentification.
        
        Args:
            db: Session SQLAlchemy active
            request: Requête HTTP courante (optionnel)
        """
        self.db = db
        self.request = request
        self.user_repo = UserRepository(db)
        self.session_repo = SessionRepository(db)
        self.email_service = EmailService()

    # ==========================================================================
    # MÉTHODES UTILITAIRES - EXTRACTION IP / USER-AGENT
    # ==========================================================================

    def _get_client_ip(self) -> str:
        """
        Extrait l'adresse IP du client depuis la requête HTTP.
        
        Gère les proxys inverses (X-Forwarded-For) pour obtenir
        la vraie IP du client derrière un load balancer.
        
        Returns:
            Adresse IP du client ou "unknown" si indisponible
        """
        if not self.request:
            return "unknown"
        
        # Vérification du header X-Forwarded-For (proxys)
        forwarded = self.request.headers.get("X-Forwarded-For")
        if forwarded:
            # Prend la première IP (client réel)
            ip = forwarded.split(",")[0].strip()
            logger.debug(f"IP extraite de X-Forwarded-For: {ip}")
            return ip
        
        # IP directe
        ip = self.request.client.host if self.request.client else "unknown"
        logger.debug(f"IP directe: {ip}")
        return ip

    def _get_user_agent(self) -> str:
        """
        Extrait le User-Agent du navigateur depuis la requête HTTP.
        
        Returns:
            User-Agent tronqué à 256 caractères ou "unknown"
        """
        if not self.request:
            return "unknown"
        
        ua = self.request.headers.get("User-Agent", "unknown")[:256]
        logger.debug(f"User-Agent: {ua[:50]}...")
        return ua

    # ==========================================================================
    # INSCRIPTION (ÉTAPE 1 : CRÉATION DU COMPTE)
    # ==========================================================================

    def register(self, payload: UserRegisterRequest) -> UserRegisterResponse:
        """
        Crée un nouveau compte utilisateur (étape 1 de l'inscription).
        
        Le compte est créé avec :
        - is_active = True (compte actif)
        - is_verified = False (email non vérifié)
        - Mot de passe temporaire vide (sera défini à l'étape 2)
        
        Un email de vérification est envoyé automatiquement.
        
        Args:
            payload: Données d'inscription (email, username, nom, prénom)
        
        Returns:
            Réponse avec message de confirmation
        
        Raises:
            EmailAlreadyExistsException: Si l'email existe déjà
            UsernameAlreadyExistsException: Si le username existe déjà
            EmailDeliveryException: Si l'envoi d'email échoue
        """
        logger.info(f"Tentative d'inscription: {payload.email}")
        
        # Vérification de l'unicité de l'email
        if self.user_repo.get_by_email(payload.email):
            logger.warning(f"Email déjà utilisé: {payload.email}")
            raise EmailAlreadyExistsException(email=payload.email)
        
        # Vérification de l'unicité du username
        if self.user_repo.get_by_username(payload.username):
            logger.warning(f"Username déjà pris: {payload.username}")
            raise UsernameAlreadyExistsException(username=payload.username)
        
        # Récupération ou création du rôle par défaut
        default_role = self.user_repo.get_or_create_role(
            name=RoleNames.USER.value,
            description="Utilisateur standard",
        )
        
        # Création de l'utilisateur (mot de passe temporaire vide)
        user = self.user_repo.create(
            email=payload.email,
            username=payload.username,
            first_name=payload.first_name,
            last_name=payload.last_name,
            hashed_password=get_password_hash("temporary_password_to_be_replaced"),
            default_role=default_role,
        )
        
        logger.info(f"Utilisateur créé: ID={user.id}, email={user.email}")
        
        # Envoi de l'email de vérification
        self._send_verification_email(user)
        
        return UserRegisterResponse(
            message="Compte créé avec succès. Vérifiez votre email pour l'activer.",
            email=user.email,
            username=user.username,
        )

    # ==========================================================================
    # ACTIVATION DU COMPTE (ÉTAPE 2 : DÉFINITION DU MOT DE PASSE)
    # ==========================================================================

    def activate_account(self, token: str, password: str) -> User:
        """
        Active un compte utilisateur et définit son mot de passe.
        
        Appelé après que l'utilisateur a cliqué sur le lien de vérification
        et saisi son mot de passe.
        
        Args:
            token: Token JWT de vérification email
            password: Mot de passe choisi par l'utilisateur
        
        Returns:
            Utilisateur activé
        
        Raises:
            InvalidTokenException: Si le token est invalide ou expiré
            UserNotFoundException: Si l'utilisateur n'existe pas
        """
        logger.info("Tentative d'activation de compte")
        
        try:
            # Décodage et validation du token
            payload = decode_access_token(token)
        except Exception as e:
            logger.warning(f"Token invalide: {e}")
            raise InvalidTokenException("Lien de vérification invalide ou expiré")
        
        # Vérification du type de token
        if payload.get("type") != "email_verify":
            logger.warning(f"Type de token incorrect: {payload.get('type')}")
            raise InvalidTokenException("Token de mauvais type")
        
        # Récupération de l'utilisateur
        user_id = int(payload.get("sub"))
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            logger.error(f"Utilisateur introuvable: ID={user_id}")
            raise UserNotFoundException(user_id=user_id)
        
        # Activation du compte (si pas déjà fait)
        if not user.is_verified:
            self.user_repo.mark_as_verified(user)
            logger.info(f"Email vérifié pour user_id={user_id}")
        
        # Définition du mot de passe
        user.hashed_password = get_password_hash(password)
        self.user_repo.db.commit()
        
        logger.info(f"Compte activé avec succès: user_id={user_id}")
        return user
    # ==========================================================================
    # CONNEXION (CRÉATION DE SESSION)
    # ==========================================================================

    def login(self, payload: UserLoginRequest) -> Tuple[str, dict]:
        """
        Authentifie un utilisateur et crée une session HTTP.
        
        Processus :
        1. Validation des identifiants (email/username + mot de passe)
        2. Vérification du statut du compte (actif, vérifié)
        3. Révocation des anciennes sessions (sécurité)
        4. Création d'une nouvelle session avec tracking IP/UA
        5. Génération des paramètres du cookie de session
        
        Args:
            payload: Identifiants de connexion
        
        Returns:
            Tuple (session_id, cookie_parameters)
        
        Raises:
            InvalidCredentialsException: Si les identifiants sont invalides
            AccountInactiveException: Si le compte est désactivé
            EmailNotVerifiedException: Si l'email n'est pas vérifié
        """
        logger.info(f"Tentative de connexion: {payload.identifier}")
        
        # Récupération de l'utilisateur
        user = self.user_repo.get_by_email_or_username(payload.identifier)
        
        # Validation des identifiants
        if not user or not verify_password(payload.password, user.hashed_password):
            logger.warning(f"Échec de connexion: identifiants invalides pour {payload.identifier}")
            raise InvalidCredentialsException()
        
        # Vérification du statut du compte
        if not user.is_active:
            logger.warning(f"Tentative de connexion sur compte inactif: user_id={user.id}")
            raise AccountInactiveException()
        
        if not user.is_verified:
            logger.warning(f"Tentative de connexion avec email non vérifié: user_id={user.id}")
            raise EmailNotVerifiedException()
        
        # Mise à jour de la date de dernière connexion
        self.user_repo.update_last_login(user)
        
        # Extraction des informations de sécurité
        ip = self._get_client_ip()
        ua = self._get_user_agent()
        
        # Révocation de toutes les sessions précédentes (sécurité)
        # Alternative : garder les sessions actives pour multi-device
        self.session_repo.revoke_all_user_sessions(user.id)
        logger.info(f"Sessions précédentes révoquées pour user_id={user.id}")
        
        # Création d'une nouvelle session
        session_id = str(uuid.uuid4())
        self.session_repo.create_session(
            user_id=user.id,
            session_id=session_id,
            ip=ip,
            ua=ua,
            ttl_seconds=SessionConstants.DEFAULT_TTL_SECONDS,
        )
        
        logger.info(f"Connexion réussie: user_id={user.id}, session={session_id}")
        
        # Paramètres du cookie de session
        cookie_data = {
            "key": SessionConstants.COOKIE_NAME,
            "value": session_id,
            "httponly": True,  # Protection XSS
            "secure": not settings.app.debug,  # HTTPS uniquement en prod
            "samesite": "lax",  # Protection CSRF
            "max_age": SessionConstants.DEFAULT_TTL_SECONDS,
            "path": "/",
        }
        
        return session_id, cookie_data

    # ==========================================================================
    # VALIDATION DE SESSION (MIDDLEWARE / DÉPENDANCE)
    # ==========================================================================

    def get_current_user_from_session(self, session_id: str) -> User:
        """
        Valide une session et retourne l'utilisateur associé.
        
        Vérifications effectuées :
        1. Existence de la session en base
        2. Non-expiration (expires_at > now)
        3. Non-révocation (is_revoked = False)
        4. Correspondance IP et User-Agent (anti-vol de session)
        5. Compte utilisateur actif
        
        Args:
            session_id: Identifiant de la session à valider
        
        Returns:
            Utilisateur authentifié
        
        Raises:
            SessionExpiredException: Si la session est invalide/expirée
            SuspiciousSessionException: Si IP ou UA ne correspondent pas
            AccountInactiveException: Si le compte est inactif
        """
        logger.debug(f"Validation de session: {session_id}")
        
        # Récupération de la session
        session = self.session_repo.get_session(session_id)
        
        if not session:
            logger.warning(f"Session invalide ou expirée: {session_id}")
            raise SessionExpiredException()
        
        # Vérification de sécurité : IP et User-Agent
        current_ip = self._get_client_ip()
        current_ua = self._get_user_agent()
        
        if session.ip_address != current_ip or session.user_agent != current_ua:
            logger.error(
                f"Tentative de vol de session détectée: {session_id} "
                f"(IP: {session.ip_address} → {current_ip})"
            )
            # Révocation immédiate de la session compromise
            self.session_repo.revoke_session(session_id)
            raise SuspiciousSessionException()
        
        # Mise à jour de l'activité (sliding expiration)
        self.session_repo.update_activity(session_id)
        
        # Récupération de l'utilisateur
        user = self.user_repo.get_by_id(session.user_id)
        
        if not user or not user.is_active:
            logger.warning(f"Utilisateur inactif ou supprimé: user_id={session.user_id}")
            raise AccountInactiveException()
        
        logger.debug(f"Session valide pour user_id={user.id}")
        return user

    # ==========================================================================
    # DÉCONNEXION (RÉVOCATION DE SESSION)
    # ==========================================================================

    def logout(self, session_id: str) -> None:
        """
        Déconnecte un utilisateur en révoquant sa session.
        
        La session est marquée comme révoquée mais pas supprimée,
        permettant l'audit des connexions.
        
        Args:
            session_id: Identifiant de la session à révoquer
        """
        logger.info(f"Déconnexion: révocation de la session {session_id}")
        self.session_repo.revoke_session(session_id)

    def revoke_all_sessions(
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
        logger.info(f"Révocation de toutes les sessions pour user_id={user_id}")
        self.session_repo.revoke_all_user_sessions(user_id, keep_current)

    # ==========================================================================
    # VÉRIFICATION EMAIL
    # ==========================================================================

    def verify_email(self, token: str) -> dict:
        """
        Vérifie l'adresse email d'un utilisateur via un token JWT.
        
        Args:
            token: Token JWT de vérification email
        
        Returns:
            Dictionnaire avec message de confirmation
        
        Raises:
            InvalidTokenException: Si le token est invalide ou expiré
            UserNotFoundException: Si l'utilisateur n'existe pas
        """
        logger.info("Tentative de vérification d'email")
        
        try:
            payload = decode_access_token(token)
        except Exception as e:
            logger.warning(f"Token invalide: {e}")
            raise InvalidTokenException("Lien invalide ou expiré")
        
        # Vérification du type de token
        if payload.get("type") != "email_verify":
            logger.warning(f"Type de token incorrect: {payload.get('type')}")
            raise InvalidTokenException("Token de mauvais type")
        
        # Récupération de l'utilisateur
        user_id = int(payload["sub"])
        user = self.user_repo.get_by_id(user_id)
        
        if not user:
            logger.error(f"Utilisateur introuvable: ID={user_id}")
            raise UserNotFoundException(user_id=user_id)
        
        # Vérification de l'email (si pas déjà fait)
        if not user.is_verified:
            self.user_repo.mark_as_verified(user)
            logger.info(f"Email vérifié avec succès: user_id={user_id}")
        else:
            logger.info(f"Email déjà vérifié: user_id={user_id}")
        
        return {"message": "Email vérifié avec succès"}

    # ==========================================================================
    # PROFIL UTILISATEUR
    # ==========================================================================

    def me(self, user: User) -> UserProfileResponse:
        """
        Retourne le profil de l'utilisateur authentifié.
        
        Args:
            user: Utilisateur authentifié
        
        Returns:
            Profil utilisateur avec toutes les informations publiques
        """
        logger.debug(f"Récupération du profil pour user_id={user.id}")
        
        return UserProfileResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            first_name=user.first_name or "",
            last_name=user.last_name or "",
            full_name=user.full_name or "",
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
            last_login=user.last_login,
            roles=[role.name for role in user.roles],
        )

    # ==========================================================================
    # ENVOI D'EMAIL DE VÉRIFICATION (MÉTHODE PRIVÉE)
    # ==========================================================================

    def _send_verification_email(self, user: User) -> None:
        """
        Génère un token JWT et envoie un email de vérification.
        
        Le token contient :
        - sub: user_id
        - type: "email_verify"
        - jti: UUID unique (pour révocation éventuelle)
        - exp: expiration (24h par défaut)
        
        Args:
            user: Utilisateur destinataire
        
        Raises:
            EmailDeliveryException: Si l'envoi échoue
        """
        logger.info(f"Génération du token de vérification pour user_id={user.id}")
        
        # Génération du token JWT
        verification_token = create_access_token(
            data={
                "sub": str(user.id),
                "type": "email_verify",
                "jti": str(uuid.uuid4()),
            },
            expires_delta=timedelta(hours=SessionConstants.EMAIL_VERIFICATION_TTL_HOURS),
        )
        
        # Envoi de l'email via le service dédié
        self.email_service.send_verification_email(user, verification_token)
        logger.info(f"Email de vérification envoyé à {user.email}")