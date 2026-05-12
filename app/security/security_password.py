"""
app/security/security_password.py
===================================
Hachage des mots de passe et gestion des tokens JWT.
Utilise bcrypt directement (passlib abandonné, incompatible bcrypt 4.x).
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import hashlib
import base64
from jose import jwt

from app.core.config import settings


# ==============================================================================
# HACHAGE MOT DE PASSE
# ==============================================================================

# Coût bcrypt — augmenter en production (12-14 recommandé, plus lent mais plus sûr)
_BCRYPT_ROUNDS = 12


def _prepare_password(password: str) -> bytes:
    """
    Pré-hache le mot de passe avec SHA-256 avant bcrypt.

    Pourquoi :
        - bcrypt est limité à 72 bytes — au-delà, les bytes supplémentaires
          sont ignorés, ce qui crée une collision entre deux mots de passe
          partageant les mêmes 72 premiers bytes.
        - SHA-256 produit toujours 32 bytes encodés en base64 (44 bytes),
          bien en dessous de la limite — le mot de passe entier est donc
          toujours pris en compte, quelle que soit sa longueur.
        - Base64 évite les bytes nuls qui tronqueraient le hash bcrypt
          prématurément sur certaines implémentations C.

    Référence : https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
    """
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return base64.b64encode(digest)  # → toujours 44 bytes, jamais de byte nul


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie qu'un mot de passe en clair correspond au hash stocké."""
    return bcrypt.checkpw(
        _prepare_password(plain_password),
        hashed_password.encode("utf-8"),
    )


def get_password_hash(password: str) -> str:
    """Retourne le hash bcrypt d'un mot de passe sous forme de string."""
    salt   = bcrypt.gensalt(rounds=_BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(_prepare_password(password), salt)
    return hashed.decode("utf-8")


# ==============================================================================
# TOKENS JWT
# ==============================================================================

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Crée un JWT signé avec les paramètres de SecuritySettings.

    Args:
        data:          Payload à encoder (doit contenir "sub").
        expires_delta: Durée de validité ; si omise, utilise
                       settings.security.access_token_expire_minutes.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta
        or timedelta(minutes=settings.security.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        settings.security.secret_key,
        algorithm=settings.security.algorithm,
    )


def decode_access_token(token: str) -> dict:
    """
    Décode et valide un JWT.
    Lève jose.JWTError si le token est invalide ou expiré.
    """
    return jwt.decode(
        token,
        settings.security.secret_key,
        algorithms=[settings.security.algorithm],
    )

