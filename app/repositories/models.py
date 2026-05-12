"""
models.py
=========
Modèles SQLAlchemy de l'application Bibliothèque Numérique.

Organisation :
    SECTION 1 — Authentification & Utilisateurs  (actif)
    SECTION 2 — Catalogue documentaire           (à venir)
    SECTION 3 — Tags & Taxonomie                 (à venir)

Chaque section est autonome et peut être activée indépendamment.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey,
    Integer, String, Table, Text,
)
from sqlalchemy.orm import relationship

from app.infrastructure.database import Base


# ==============================================================================
# SECTION 1 — AUTHENTIFICATION & UTILISATEURS
# ==============================================================================

# Table d'association User ↔ Role (many-to-many)
user_role = Table(
    "user_role",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
)


class Role(Base):
    """
    Rôle attribué à un utilisateur (ex: "admin", "editor", "user").
    Un utilisateur peut avoir plusieurs rôles.
    """
    __tablename__ = "roles"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(String(255), nullable=True)

    # Relation inverse vers User
    users = relationship("User", secondary=user_role, back_populates="roles")

    def __repr__(self) -> str:
        return f"<Role name={self.name!r}>"


class User(Base):
    """
    Compte utilisateur de la plateforme.

    Champs notables :
        is_active    → False = compte désactivé (sans suppression)
        is_verified  → True  = email confirmé
        last_login   → mis à jour à chaque connexion réussie
    """
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    email           = Column(String(255), unique=True, index=True, nullable=False)
    username        = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name       = Column(String(200), nullable=True)

    # Statuts
    is_active   = Column(Boolean, default=True,  nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    # Horodatages (timezone-aware)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Rôles
    roles = relationship("Role", secondary=user_role, back_populates="users")

    # dans User
    sessions = relationship("UserSession", back_populates="user")

    def __repr__(self) -> str:
        return f"<User email={self.email!r} active={self.is_active}>"


class TokenBlacklist(Base):
    """
    Tokens JWT révoqués (stockés après déconnexion explicite).

    Le champ `jti` (JWT ID) est l'identifiant unique du token.
    Une tâche de nettoyage périodique peut supprimer les entrées
    dont `expires_at` est dépassé.
    """
    __tablename__ = "token_blacklist"

    id         = Column(Integer, primary_key=True, index=True)
    jti        = Column(String(255), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    def __repr__(self) -> str:
        return f"<TokenBlacklist jti={self.jti!r}>"

class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(String(64), primary_key=True, index=True)   # session_id (UUID)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    last_activity = Column(DateTime(timezone=True), default=datetime.utcnow)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(256), nullable=True)
    is_revoked = Column(Boolean, default=False)

    user = relationship("User", back_populates="sessions")

# ==============================================================================
# SECTION 2 — CATALOGUE DOCUMENTAIRE  (à venir)
# ==============================================================================

# class Collection(Base): ...
# class Author(Base):     ...
# class Document(Base):   ...


# ==============================================================================
# SECTION 3 — TAGS & TAXONOMIE  (à venir)
# ==============================================================================

# class Tag(Base):        ...
# document_tag = Table(...)