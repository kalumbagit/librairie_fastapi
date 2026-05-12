# 📚 Exemples d'Utilisation

Ce document présente des exemples concrets d'utilisation des nouvelles fonctionnalités.

---

## 🔐 Authentification

### 1. Inscription d'un Utilisateur

```python
from app.services.auth_service import AuthService
from app.schemas.auth import UserRegisterRequest
from app.core.exceptions import EmailAlreadyExistsException

# Dans une route FastAPI
@router.post("/api/auth/register")
async def register(
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
):
    """Inscription d'un nouvel utilisateur."""
    try:
        auth_service = AuthService(db)
        result = auth_service.register(payload)
        
        return {
            "success": True,
            "message": result.message,
            "data": {
                "email": result.email,
                "username": result.username,
            }
        }
    
    except EmailAlreadyExistsException as e:
        raise HTTPException(status_code=409, detail=e.message)
    
    except UsernameAlreadyExistsException as e:
        raise HTTPException(status_code=409, detail=e.message)
```

---

### 2. Connexion avec Gestion d'Erreurs

```python
from app.services.auth_service import AuthService
from app.schemas.auth import UserLoginRequest
from app.core.exceptions import (
    InvalidCredentialsException,
    AccountInactiveException,
    EmailNotVerifiedException,
)

@router.post("/api/auth/login")
async def login(
    payload: UserLoginRequest,
    response: Response,
    request: Request,
    db: Session = Depends(get_db),
):
    """Connexion utilisateur."""
    try:
        auth_service = AuthService(db, request)
        session_id, cookie_params = auth_service.login(payload)
        
        # Définition du cookie de session
        response.set_cookie(**cookie_params)
        
        return {
            "success": True,
            "message": "Connexion réussie",
        }
    
    except InvalidCredentialsException as e:
        raise HTTPException(status_code=401, detail=e.message)
    
    except AccountInactiveException as e:
        raise HTTPException(status_code=403, detail=e.message)
    
    except EmailNotVerifiedException as e:
        raise HTTPException(status_code=403, detail=e.message)
```

---

### 3. Récupération du Profil Utilisateur

```python
from app.security.depends import get_current_user
from app.repositories.models import User

@router.get("/api/auth/me")
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Récupère le profil de l'utilisateur authentifié."""
    auth_service = AuthService(db)
    profile = auth_service.me(current_user)
    
    return {
        "success": True,
        "data": profile.dict(),
    }
```

---

### 4. Déconnexion

```python
@router.post("/api/auth/logout")
async def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    """Déconnexion utilisateur."""
    session_id = request.cookies.get(SessionConstants.COOKIE_NAME)
    
    if session_id:
        auth_service = AuthService(db, request)
        auth_service.logout(session_id)
    
    # Suppression du cookie
    response.delete_cookie(SessionConstants.COOKIE_NAME)
    
    return {
        "success": True,
        "message": "Déconnexion réussie",
    }
```

---

## 📧 Envoi d'Emails

### 1. Email de Vérification

```python
from app.services.email_service import EmailService
from app.repositories.models import User

# Envoi manuel d'un email de vérification
email_service = EmailService()
user = db.query(User).filter(User.id == 1).first()

# Génération du token
token = create_access_token(
    data={"sub": str(user.id), "type": "email_verify"},
    expires_delta=timedelta(hours=24),
)

# Envoi de l'email
try:
    email_service.send_verification_email(user, token)
    print("Email envoyé avec succès")
except EmailDeliveryException as e:
    print(f"Erreur d'envoi: {e.message}")
```

---

### 2. Email de Bienvenue

```python
from app.services.email_service import EmailService

email_service = EmailService()
user = db.query(User).filter(User.id == 1).first()

try:
    email_service.send_welcome_email(user)
    print("Email de bienvenue envoyé")
except EmailDeliveryException as e:
    print(f"Erreur: {e.message}")
```

---

## 🗄️ Repositories

### 1. Recherche d'Utilisateur

```python
from app.repositories.user_repository import UserRepository

user_repo = UserRepository(db)

# Par email
user = user_repo.get_by_email("user@example.com")

# Par username
user = user_repo.get_by_username("johndoe")

# Par email OU username
user = user_repo.get_by_email_or_username("johndoe")

# Par ID
user = user_repo.get_by_id(1)
```

---

### 2. Création d'Utilisateur

```python
from app.repositories.user_repository import UserRepository
from app.security.security_password import get_password_hash

user_repo = UserRepository(db)

# Récupération ou création du rôle
role = user_repo.get_or_create_role(
    name="user",
    description="Utilisateur standard",
)

# Création de l'utilisateur
user = user_repo.create(
    email="newuser@example.com",
    username="newuser",
    first_name="John",
    last_name="Doe",
    hashed_password=get_password_hash("SecurePassword123!"),
    default_role=role,
)

print(f"Utilisateur créé: ID={user.id}")
```

---

### 3. Gestion des Sessions

```python
from app.repositories.session_repository import SessionRepository
import uuid

session_repo = SessionRepository(db)

# Création d'une session
session = session_repo.create_session(
    user_id=1,
    session_id=str(uuid.uuid4()),
    ip="192.168.1.1",
    ua="Mozilla/5.0...",
    ttl_seconds=3600,
)

# Récupération d'une session
session = session_repo.get_session(session.id)

# Mise à jour de l'activité
session_repo.update_activity(session.id)

# Révocation d'une session
session_repo.revoke_session(session.id)

# Révocation de toutes les sessions d'un utilisateur
session_repo.revoke_all_user_sessions(user_id=1)
```

---

## 🚨 Gestion d'Erreurs

### 1. Lever une Exception Personnalisée

```python
from app.core.exceptions import UserNotFoundException

def get_user_or_fail(user_id: int) -> User:
    """Récupère un utilisateur ou lève une exception."""
    user = user_repo.get_by_id(user_id)
    
    if not user:
        raise UserNotFoundException(user_id=user_id)
    
    return user
```

---

### 2. Capturer et Logger une Exception

```python
from app.core.exceptions import EmailDeliveryException
from app.core.logging_config import get_logger

logger = get_logger(__name__)

try:
    email_service.send_verification_email(user, token)
except EmailDeliveryException as e:
    logger.error(
        f"Échec d'envoi d'email: {e.message}",
        extra={
            "recipient": e.details.get("recipient"),
            "reason": e.details.get("reason"),
        }
    )
    # Gestion alternative (ex: mise en file d'attente)
```

---

### 3. Gestionnaire d'Exceptions Global

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.core.exceptions import BaseAppException

app = FastAPI()

@app.exception_handler(BaseAppException)
async def handle_app_exception(request: Request, exc: BaseAppException):
    """Convertit les exceptions métier en réponses HTTP."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "message": exc.message,
                "details": exc.details,
            },
        },
    )
```

---

## 📊 Logging

### 1. Logging Basique

```python
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# Différents niveaux
logger.debug("Détails techniques pour debugging")
logger.info("Événement normal important")
logger.warning("Situation anormale mais gérée")
logger.error("Erreur nécessitant attention")
logger.critical("Erreur critique bloquante")
```

---

### 2. Logging avec Contexte

```python
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# Avec extra pour enrichir les logs
logger.info(
    "Connexion réussie",
    extra={
        "user_id": user.id,
        "session_id": session_id,
        "ip": request.client.host,
    }
)
```

---

### 3. Logging d'Exceptions

```python
from app.core.logging_config import get_logger

logger = get_logger(__name__)

try:
    # Code susceptible de lever une exception
    result = risky_operation()
except Exception as e:
    logger.exception(
        "Erreur lors de l'opération risquée",
        extra={"operation": "risky_operation"}
    )
    # logger.exception() inclut automatiquement la stack trace
```

---

## 🔒 Sécurité

### 1. Vérification de Rôle

```python
from app.security.depends import has_role

@router.get("/admin/users")
async def list_users(
    current_user: User = Depends(has_role("admin")),
    db: Session = Depends(get_db),
):
    """Liste tous les utilisateurs (admin uniquement)."""
    users = db.query(User).all()
    return {"users": [user.email for user in users]}
```

---

### 2. Utilisateur Optionnel

```python
from app.security.depends import get_current_user_optional

@router.get("/")
async def homepage(
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    """Page d'accueil accessible à tous."""
    if current_user:
        return {"message": f"Bienvenue {current_user.username}"}
    else:
        return {"message": "Bienvenue, visiteur"}
```

---

### 3. Révocation de Toutes les Sessions

```python
from app.services.auth_service import AuthService

@router.post("/api/auth/revoke-all-sessions")
async def revoke_all_sessions(
    current_user: User = Depends(get_current_user),
    request: Request,
    db: Session = Depends(get_db),
):
    """Révoque toutes les sessions sauf la courante."""
    session_id = request.cookies.get(SessionConstants.COOKIE_NAME)
    
    auth_service = AuthService(db, request)
    auth_service.revoke_all_sessions(
        user_id=current_user.id,
        keep_current=session_id,  # Garde la session courante
    )
    
    return {
        "success": True,
        "message": "Toutes les autres sessions ont été révoquées",
    }
```

---

## 🧪 Tests Unitaires (Exemples)

### 1. Test du Service d'Authentification

```python
import pytest
from app.services.auth_service import AuthService
from app.schemas.auth import UserRegisterRequest
from app.core.exceptions import EmailAlreadyExistsException

def test_register_new_user(db_session):
    """Vérifie que l'inscription d'un nouvel utilisateur réussit."""
    # Arrange
    auth_service = AuthService(db_session)
    payload = UserRegisterRequest(
        email="test@example.com",
        username="testuser",
        first_name="Test",
        last_name="User",
    )
    
    # Act
    result = auth_service.register(payload)
    
    # Assert
    assert result.email == "test@example.com"
    assert result.username == "testuser"

def test_register_duplicate_email(db_session):
    """Vérifie qu'on ne peut pas créer deux comptes avec le même email."""
    # Arrange
    auth_service = AuthService(db_session)
    payload = UserRegisterRequest(
        email="duplicate@example.com",
        username="user1",
        first_name="User",
        last_name="One",
    )
    auth_service.register(payload)
    
    # Act & Assert
    with pytest.raises(EmailAlreadyExistsException):
        payload2 = UserRegisterRequest(
            email="duplicate@example.com",
            username="user2",
            first_name="User",
            last_name="Two",
        )
        auth_service.register(payload2)
```

---

### 2. Test du Repository

```python
from app.repositories.user_repository import UserRepository
from app.security.security_password import get_password_hash

def test_create_user(db_session):
    """Vérifie la création d'un utilisateur."""
    # Arrange
    user_repo = UserRepository(db_session)
    role = user_repo.get_or_create_role("user", "Utilisateur standard")
    
    # Act
    user = user_repo.create(
        email="repo@example.com",
        username="repouser",
        first_name="Repo",
        last_name="User",
        hashed_password=get_password_hash("password123"),
        default_role=role,
    )
    
    # Assert
    assert user.id is not None
    assert user.email == "repo@example.com"
    assert user.is_active is True
    assert user.is_verified is False

def test_get_by_email(db_session):
    """Vérifie la recherche par email."""
    # Arrange
    user_repo = UserRepository(db_session)
    # ... créer un utilisateur
    
    # Act
    found_user = user_repo.get_by_email("repo@example.com")
    
    # Assert
    assert found_user is not None
    assert found_user.email == "repo@example.com"
```

---

## 🎯 Cas d'Usage Complets

### 1. Flux d'Inscription Complet

```python
from app.services.auth_service import AuthService
from app.schemas.auth import UserRegisterRequest

async def complete_registration_flow(
    email: str,
    username: str,
    first_name: str,
    last_name: str,
    db: Session,
):
    """
    Flux complet d'inscription :
    1. Création du compte
    2. Envoi de l'email de vérification
    3. Attente de la confirmation
    """
    # Étape 1 : Inscription
    auth_service = AuthService(db)
    payload = UserRegisterRequest(
        email=email,
        username=username,
        first_name=first_name,
        last_name=last_name,
    )
    
    try:
        result = auth_service.register(payload)
        logger.info(f"Inscription réussie: {result.email}")
        
        # L'email de vérification est envoyé automatiquement
        return {
            "success": True,
            "message": result.message,
            "next_step": "Vérifiez votre email pour activer votre compte",
        }
    
    except (EmailAlreadyExistsException, UsernameAlreadyExistsException) as e:
        logger.warning(f"Échec d'inscription: {e.message}")
        return {
            "success": False,
            "error": e.message,
        }
```

---

### 2. Flux de Connexion Complet

```python
async def complete_login_flow(
    identifier: str,
    password: str,
    request: Request,
    response: Response,
    db: Session,
):
    """
    Flux complet de connexion :
    1. Validation des identifiants
    2. Création de la session
    3. Définition du cookie
    """
    auth_service = AuthService(db, request)
    
    try:
        # Connexion
        login_payload = UserLoginRequest(
            identifier=identifier,
            password=password,
        )
        session_id, cookie_params = auth_service.login(login_payload)
        
        # Définition du cookie
        response.set_cookie(**cookie_params)
        
        logger.info(f"Connexion réussie: {identifier}")
        return {
            "success": True,
            "message": "Connexion réussie",
        }
    
    except InvalidCredentialsException:
        logger.warning(f"Identifiants invalides: {identifier}")
        return {
            "success": False,
            "error": "Identifiants invalides",
        }
    
    except (AccountInactiveException, EmailNotVerifiedException) as e:
        logger.warning(f"Compte non accessible: {identifier}")
        return {
            "success": False,
            "error": e.message,
        }
```

---

**🎉 Ces exemples couvrent les cas d'usage les plus courants !**
