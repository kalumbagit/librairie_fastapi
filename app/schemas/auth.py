"""
schemas/auth.py
===============
Schémas Pydantic pour l'authentification et la gestion des utilisateurs.
Inscription en 2 étapes :
  1. Infos + email  →  envoi lien de confirmation
  2. Clic lien      →  formulaire mot de passe  →  connexion automatique
"""

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


# ==============================================================================
# SECTION 1 — INSCRIPTION (étape 1 : infos sans mot de passe)
# ==============================================================================

class UserRegisterRequest(BaseModel):
    """
    Étape 1 — l'utilisateur saisit prénom, nom, username, email.
    Pas de mot de passe à ce stade.
    """

    email:      EmailStr = Field(..., description="Adresse email unique")
    username:   str      = Field(..., min_length=3, max_length=50)
    first_name: str      = Field(..., min_length=2, max_length=100)
    last_name:  str      = Field(..., min_length=2, max_length=100)

    # Mot de passe volontairement absent — défini en étape 2
    password:         str = Field(default="", description="Défini à l'étape 2")
    confirm_password: str = Field(default="")

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not re.match(r"^[a-zA-Z0-9_-]+$", v):
            raise ValueError(
                "Le nom d'utilisateur ne peut contenir que lettres, chiffres, - et _"
            )
        return v.lower()


class UserRegisterResponse(BaseModel):
    """Réponse après inscription réussie (étape 1)."""

    message:  str
    email:    EmailStr
    username: str

    model_config = {"from_attributes": True}


# ==============================================================================
# SECTION 2 — DÉFINITION DU MOT DE PASSE (étape 2, après vérification email)
# ==============================================================================

class SetPasswordRequest(BaseModel):
    """
    Étape 2 — l'utilisateur définit son mot de passe après avoir cliqué
    sur le lien de confirmation.
    """

    token:            str = Field(..., description="Token de vérification email")
    password:         str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Le mot de passe doit contenir au moins une majuscule")
        if not re.search(r"[a-z]", v):
            raise ValueError("Le mot de passe doit contenir au moins une minuscule")
        if not re.search(r"\d", v):
            raise ValueError("Le mot de passe doit contenir au moins un chiffre")
        return v

    @model_validator(mode="after")
    def passwords_match(self) -> "SetPasswordRequest":
        if self.password != self.confirm_password:
            raise ValueError("Les mots de passe ne correspondent pas")
        return self


# ==============================================================================
# SECTION 3 — CONNEXION
# ==============================================================================

class UserLoginRequest(BaseModel):
    """Payload de connexion — accepte email ou username."""

    identifier: str = Field(..., description="Email ou nom d'utilisateur")
    password:   str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    """Réponse JWT après connexion réussie (API)."""

    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"
    expires_in:    int = Field(..., description="Durée de validité en secondes")


class RefreshTokenRequest(BaseModel):
    """Payload pour le renouvellement du token."""
    refresh_token: str


# ==============================================================================
# SECTION 4 — PROFIL UTILISATEUR
# ==============================================================================

class UserProfileResponse(BaseModel):
    """Profil utilisateur exposé dans les réponses API."""

    id:          int
    email:       EmailStr
    username:    str
    first_name:  str
    last_name:   str
    full_name:   str
    is_active:   bool
    is_verified: bool
    created_at:  datetime
    last_login:  Optional[datetime]
    roles:       list[str]

    model_config = {"from_attributes": True}


# ==============================================================================
# SECTION 5 — VÉRIFICATION EMAIL / RESET MOT DE PASSE
# ==============================================================================

class EmailVerificationRequest(BaseModel):
    """Token de vérification reçu par email."""
    token: str


class PasswordResetRequest(BaseModel):
    """Demande de réinitialisation de mot de passe."""
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Confirmation avec nouveau mot de passe."""

    token:            str
    new_password:     str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @model_validator(mode="after")
    def passwords_match(self) -> "PasswordResetConfirm":
        if self.new_password != self.confirm_password:
            raise ValueError("Les mots de passe ne correspondent pas")
        return self