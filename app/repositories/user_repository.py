"""
app/repositories/user_repository.py
====================================
Repository pour la gestion des utilisateurs.

Architecture :
    - Pattern Repository : abstraction de la couche de persistance
    - Séparation des responsabilités : uniquement des opérations CRUD
    - Aucune logique métier : délégation aux services
    - Optimisation des requêtes avec joinedload pour éviter N+1

Responsabilités :
    - Lecture/écriture des utilisateurs en base de données
    - Gestion des rôles utilisateur
    - Requêtes de recherche optimisées

Usage :
    user_repo = UserRepository(db)
    user = user_repo.get_by_email("user@example.com")
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app.core.logging_config import get_logger
from app.repositories.models import Role, TokenBlacklist, User

# Logger pour tracer les opérations de repository
logger = get_logger(__name__)


class UserRepository:
    """
    Repository pour les opérations CRUD sur les utilisateurs.
    
    Ce repository encapsule toutes les interactions avec la table users,
    offrant une interface propre et testable pour les services métier.
    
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
    # OPÉRATIONS DE LECTURE
    # ==========================================================================

    def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Récupère un utilisateur par son identifiant.
        
        Utilise joinedload pour charger les rôles en une seule requête,
        évitant ainsi le problème N+1.
        
        Args:
            user_id: Identifiant unique de l'utilisateur
        
        Returns:
            Utilisateur trouvé ou None si inexistant
        """
        logger.debug(f"Recherche utilisateur par ID: {user_id}")
        return (
            self.db.query(User)
            .options(joinedload(User.roles))
            .filter(User.id == user_id)
            .first()
        )

    def get_by_email(self, email: str) -> Optional[User]:
        """
        Récupère un utilisateur par son adresse email.
        
        La recherche est insensible à la casse (normalisation en minuscules).
        
        Args:
            email: Adresse email de l'utilisateur
        
        Returns:
            Utilisateur trouvé ou None si inexistant
        """
        normalized_email = email.lower().strip()
        logger.debug(f"Recherche utilisateur par email: {normalized_email}")
        return (
            self.db.query(User)
            .filter(User.email == normalized_email)
            .first()
        )

    def get_by_username(self, username: str) -> Optional[User]:
        """
        Récupère un utilisateur par son nom d'utilisateur.
        
        La recherche est insensible à la casse (normalisation en minuscules).
        
        Args:
            username: Nom d'utilisateur
        
        Returns:
            Utilisateur trouvé ou None si inexistant
        """
        normalized_username = username.lower().strip()
        logger.debug(f"Recherche utilisateur par username: {normalized_username}")
        return (
            self.db.query(User)
            .filter(User.username == normalized_username)
            .first()
        )

    def get_by_email_or_username(self, identifier: str) -> Optional[User]:
        """
        Recherche un utilisateur par email OU nom d'utilisateur.
        
        Utilisé principalement lors de la connexion où l'utilisateur peut
        saisir indifféremment son email ou son username.
        
        Args:
            identifier: Email ou nom d'utilisateur
        
        Returns:
            Utilisateur trouvé ou None si inexistant
        """
        normalized_identifier = identifier.lower().strip()
        logger.debug(f"Recherche utilisateur par identifiant: {normalized_identifier}")
        return (
            self.db.query(User)
            .options(joinedload(User.roles))
            .filter(
                (User.email == normalized_identifier) | 
                (User.username == normalized_identifier)
            )
            .first()
        )

    # ==========================================================================
    # OPÉRATIONS D'ÉCRITURE
    # ==========================================================================

    def create(
        self,
        email: str,
        username: str,
        first_name: str,
        last_name: str,
        hashed_password: str,
        default_role: Optional[Role] = None,
    ) -> User:
        """
        Crée un nouvel utilisateur en base de données.
        
        L'utilisateur est créé avec le statut :
        - is_active = True (compte actif)
        - is_verified = False (email non vérifié)
        
        Args:
            email: Adresse email (sera normalisée en minuscules)
            username: Nom d'utilisateur (sera normalisé en minuscules)
            first_name: Prénom de l'utilisateur
            last_name: Nom de famille de l'utilisateur
            hashed_password: Mot de passe déjà haché (bcrypt)
            default_role: Rôle à attribuer (généralement "user")
        
        Returns:
            Utilisateur créé avec son ID généré
        
        Raises:
            IntegrityError: Si l'email ou le username existe déjà
        """
        logger.info(f"Création d'un nouvel utilisateur: {email}")
        
        user = User(
            email=email.lower().strip(),
            username=username.lower().strip(),
            full_name=f"{first_name.strip()} {last_name.strip()}",
            hashed_password=hashed_password,
            is_active=True,
            is_verified=False,
        )
        
        if default_role:
            user.roles.append(default_role)
            logger.debug(f"Rôle attribué: {default_role.name}")

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        logger.info(f"Utilisateur créé avec succès: ID={user.id}")
        return user

    def update_last_login(self, user: User) -> None:
        """
        Met à jour la date de dernière connexion de l'utilisateur.
        
        Appelé automatiquement lors d'une connexion réussie pour
        tracer l'activité utilisateur.
        
        Args:
            user: Utilisateur à mettre à jour
        """
        logger.debug(f"Mise à jour last_login pour user_id={user.id}")
        user.last_login = datetime.now(timezone.utc)
        self.db.commit()

    def mark_as_verified(self, user: User) -> None:
        """
        Marque l'email de l'utilisateur comme vérifié.
        
        Appelé après validation du token de vérification email.
        
        Args:
            user: Utilisateur à marquer comme vérifié
        """
        logger.info(f"Vérification email pour user_id={user.id}")
        user.is_verified = True
        self.db.commit()

    def update_password(self, user: User, hashed_password: str) -> None:
        """
        Met à jour le mot de passe d'un utilisateur.
        
        Le mot de passe doit déjà être haché avant l'appel à cette méthode.
        Met également à jour le timestamp updated_at.
        
        Args:
            user: Utilisateur dont le mot de passe doit être changé
            hashed_password: Nouveau mot de passe haché
        """
        logger.info(f"Mise à jour mot de passe pour user_id={user.id}")
        user.hashed_password = hashed_password
        user.updated_at = datetime.now(timezone.utc)
        self.db.commit()

    # ==========================================================================
    # GESTION DES RÔLES
    # ==========================================================================

    def get_or_create_role(self, name: str, description: str = "") -> Role:
        """
        Récupère un rôle existant ou le crée s'il n'existe pas.
        
        Pattern "get or create" pour garantir l'existence d'un rôle
        sans risque de doublon.
        
        Args:
            name: Nom du rôle (ex: "user", "admin")
            description: Description optionnelle du rôle
        
        Returns:
            Rôle existant ou nouvellement créé
        """
        role = self.db.query(Role).filter(Role.name == name).first()
        
        if not role:
            logger.info(f"Création du rôle: {name}")
            role = Role(name=name, description=description)
            self.db.add(role)
            self.db.commit()
            self.db.refresh(role)
        else:
            logger.debug(f"Rôle existant trouvé: {name}")
        
        return role

    # ==========================================================================
    # GESTION DE LA BLACKLIST JWT
    # ==========================================================================

    def blacklist_token(self, jti: str, expires_at: datetime) -> None:
        """
        Ajoute un token JWT à la blacklist (révocation).
        
        Utilisé lors de la déconnexion pour invalider immédiatement
        un token avant son expiration naturelle.
        
        Args:
            jti: JWT ID (identifiant unique du token)
            expires_at: Date d'expiration du token
        """
        logger.info(f"Révocation du token: {jti}")
        entry = TokenBlacklist(jti=jti, expires_at=expires_at)
        self.db.add(entry)
        self.db.commit()

    def is_token_blacklisted(self, jti: str) -> bool:
        """
        Vérifie si un token est révoqué.
        
        Args:
            jti: JWT ID à vérifier
        
        Returns:
            True si le token est blacklisté, False sinon
        """
        is_blacklisted = (
            self.db.query(TokenBlacklist)
            .filter(TokenBlacklist.jti == jti)
            .first()
        ) is not None
        
        if is_blacklisted:
            logger.warning(f"Tentative d'utilisation d'un token révoqué: {jti}")
        
        return is_blacklisted

    def purge_expired_tokens(self) -> int:
        """
        Supprime les tokens expirés de la blacklist.
        
        Tâche de maintenance à exécuter périodiquement (cron job)
        pour éviter la croissance infinie de la table.
        
        Returns:
            Nombre de tokens supprimés
        """
        now = datetime.now(timezone.utc)
        logger.info("Nettoyage des tokens expirés")
        
        deleted = (
            self.db.query(TokenBlacklist)
            .filter(TokenBlacklist.expires_at < now)
            .delete()
        )
        self.db.commit()
        
        logger.info(f"{deleted} tokens expirés supprimés")
        return deleted