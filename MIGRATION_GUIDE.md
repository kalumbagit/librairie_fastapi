# 🔄 Guide de Migration

Ce guide vous aide à adapter votre code existant pour utiliser les nouvelles améliorations.

---

## 📋 Changements à Effectuer

### 1. **Mise à Jour des Imports**

#### Dans `app/presentation/web/routes.py`

**Avant :**
```python
from fastapi import HTTPException, status
```

**Après :**
```python
from app.core.exceptions import (
    InvalidCredentialsException,
    EmailAlreadyExistsException,
    UsernameAlreadyExistsException,
    InvalidTokenException,
    UserNotFoundException,
)
from app.core.logging_config import get_logger

logger = get_logger(__name__)
```

---

### 2. **Remplacement des HTTPException**

#### Exemple : Route d'inscription

**Avant :**
```python
@router.post("/inscription")
async def inscription_submit(request: Request, db: Session = Depends(get_db)):
    try:
        auth_service = AuthService(db)
        result = auth_service.register(register_data)
        return RedirectResponse(url="/inscription?success=1", status_code=303)
    except HTTPException as e:
        if e.status_code == 409:
            errors["email"] = e.detail
        else:
            errors["global"] = str(e.detail)
        # ...
```

**Après :**
```python
@router.post("/inscription")
async def inscription_submit(request: Request, db: Session = Depends(get_db)):
    try:
        auth_service = AuthService(db)
        result = auth_service.register(register_data)
        logger.info(f"Inscription réussie: {result.email}")
        return RedirectResponse(url="/inscription?success=1", status_code=303)
    
    except EmailAlreadyExistsException as e:
        logger.warning(f"Email déjà utilisé: {e.message}")
        errors["email"] = e.message
    
    except UsernameAlreadyExistsException as e:
        logger.warning(f"Username déjà pris: {e.message}")
        errors["username"] = e.message
    
    except ValidationError as e:
        logger.warning(f"Erreur de validation: {e}")
        for error in e.errors():
            field = error["loc"][0]
            errors[field] = error["msg"]
    
    except Exception as e:
        logger.error(f"Erreur inattendue lors de l'inscription: {e}")
        errors["global"] = "Une erreur technique est survenue"
```

---

### 3. **Mise à Jour du Gestionnaire d'Exceptions Global**

#### Dans `main.py`

**Ajouter :**
```python
from app.core.exceptions import BaseAppException
from app.core.logging_config import get_logger

logger = get_logger(__name__)

@app.exception_handler(BaseAppException)
async def app_exception_handler(request: Request, exc: BaseAppException):
    """
    Gestionnaire global pour toutes les exceptions métier.
    
    Convertit les exceptions personnalisées en réponses HTTP appropriées.
    """
    logger.error(
        f"Exception métier: {exc.message}",
        extra={
            "status_code": exc.status_code,
            "details": exc.details,
            "path": request.url.path,
        }
    )
    
    # Pour les routes web (HTML)
    if request.url.path.startswith("/api/"):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.message,
                "details": exc.details,
            },
        )
    
    # Pour les routes web (redirection avec message)
    # Adapter selon votre système de flash messages
    return RedirectResponse(
        url=f"{request.url.path}?error={exc.message}",
        status_code=303,
    )
```

---

### 4. **Mise à Jour de `app/security/depends.py`**

**Avant :**
```python
async def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=settings.errors.auth_failed,
        )
    
    auth_service = AuthService(db, request)
    try:
        user = auth_service.get_current_user_from_session(session_id)
    except HTTPException as e:
        raise e
    
    return user
```

**Après :**
```python
from app.core.exceptions import SessionExpiredException
from app.core.logging_config import get_logger

logger = get_logger(__name__)

async def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """
    Dépendance FastAPI pour récupérer l'utilisateur authentifié.
    
    Extrait le session_id du cookie et valide la session.
    
    Args:
        request: Requête HTTP courante
        db: Session de base de données
    
    Returns:
        Utilisateur authentifié
    
    Raises:
        SessionExpiredException: Si la session est invalide
    """
    session_id = request.cookies.get(SessionConstants.COOKIE_NAME)
    
    if not session_id:
        logger.warning(f"Tentative d'accès sans session: {request.url.path}")
        raise SessionExpiredException()
    
    auth_service = AuthService(db, request)
    user = auth_service.get_current_user_from_session(session_id)
    
    logger.debug(f"Utilisateur authentifié: user_id={user.id}")
    return user
```

---

### 5. **Ajout de Logging dans les Routes**

#### Exemple : Route de connexion

**Avant :**
```python
@router.post("/connexion")
async def login_submit(request: Request, response: Response, db: Session = Depends(get_db)):
    form = await request.form()
    identifier = form.get("identifier", "").strip()
    password = form.get("password", "")
    
    # ... validation et connexion
```

**Après :**
```python
@router.post("/connexion")
async def login_submit(request: Request, response: Response, db: Session = Depends(get_db)):
    """
    Traite le formulaire de connexion.
    
    Authentifie l'utilisateur et crée une session HTTP.
    """
    logger.info(f"Tentative de connexion depuis {request.client.host}")
    
    form = await request.form()
    identifier = form.get("identifier", "").strip()
    password = form.get("password", "")
    
    # ... validation
    
    try:
        auth_service = AuthService(db, request)
        login_payload = UserLoginRequest(identifier=identifier, password=password)
        session_id, cookie_params = auth_service.login(login_payload)
        
        response.set_cookie(**cookie_params)
        logger.info(f"Connexion réussie: {identifier}")
        return RedirectResponse(url="/", status_code=303)
    
    except InvalidCredentialsException as e:
        logger.warning(f"Échec de connexion: {identifier}")
        errors["global"] = e.message
    
    except AccountInactiveException as e:
        logger.warning(f"Tentative de connexion sur compte inactif: {identifier}")
        errors["global"] = e.message
    
    except EmailNotVerifiedException as e:
        logger.warning(f"Tentative de connexion avec email non vérifié: {identifier}")
        errors["global"] = e.message
    
    # ... gestion des erreurs
```

---

## 🔧 Modifications Optionnelles

### 1. **Ajout d'un Middleware de Logging**

```python
# app/middleware/logging_middleware.py
import time
from fastapi import Request
from app.core.logging_config import get_logger

logger = get_logger(__name__)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware pour logger toutes les requêtes HTTP.
    
    Enregistre :
    - Méthode et chemin
    - Durée de traitement
    - Code de statut
    - IP du client
    """
    start_time = time.time()
    
    logger.info(
        f"Requête entrante: {request.method} {request.url.path}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host,
        }
    )
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    logger.info(
        f"Requête traitée: {request.method} {request.url.path} "
        f"[{response.status_code}] en {duration:.3f}s",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration": duration,
        }
    )
    
    return response
```

**Activation dans `main.py` :**
```python
from app.middleware.logging_middleware import log_requests

app.middleware("http")(log_requests)
```

---

### 2. **Ajout d'un Health Check Amélioré**

```python
# app/presentation/api/health.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.core.logging_config import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/health", tags=["health"])

@router.get("")
async def health_check(db: Session = Depends(get_db)):
    """
    Vérifie l'état de santé de l'application.
    
    Vérifie :
    - Connectivité base de données
    - Version de l'application
    - Statut des services critiques
    """
    try:
        # Test de connexion DB
        db.execute("SELECT 1")
        db_status = "ok"
    except Exception as e:
        logger.error(f"Erreur de connexion DB: {e}")
        db_status = "error"
    
    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "app": settings.app.name,
        "version": settings.app.version,
        "services": {
            "database": db_status,
            "email": "ok" if settings.email.gmail_user else "not_configured",
        },
    }
```

---

### 3. **Ajout de Métriques Prometheus (Optionnel)**

```python
# app/middleware/metrics.py
from prometheus_client import Counter, Histogram
from fastapi import Request
import time

# Métriques
http_requests_total = Counter(
    "http_requests_total",
    "Total des requêtes HTTP",
    ["method", "endpoint", "status"]
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "Durée des requêtes HTTP",
    ["method", "endpoint"]
)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Collecte des métriques pour Prometheus."""
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    
    http_requests_total.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    http_request_duration_seconds.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response
```

---

## ✅ Checklist de Migration

### Phase 1 : Préparation
- [ ] Lire le `REFACTORING_SUMMARY.md`
- [ ] Comprendre les nouvelles exceptions
- [ ] Identifier les fichiers à modifier

### Phase 2 : Migration du Code
- [ ] Mettre à jour les imports
- [ ] Remplacer les `HTTPException` par des exceptions métier
- [ ] Ajouter du logging dans les services
- [ ] Ajouter du logging dans les routes
- [ ] Mettre à jour `app/security/depends.py`

### Phase 3 : Tests
- [ ] Tester l'inscription
- [ ] Tester la connexion
- [ ] Tester la déconnexion
- [ ] Tester la vérification d'email
- [ ] Tester les cas d'erreur

### Phase 4 : Améliorations Optionnelles
- [ ] Ajouter le middleware de logging
- [ ] Améliorer le health check
- [ ] Ajouter des métriques (optionnel)
- [ ] Écrire des tests unitaires

---

## 🐛 Résolution de Problèmes

### Problème : ImportError

**Erreur :**
```
ImportError: cannot import name 'InvalidCredentialsException' from 'app.core.exceptions'
```

**Solution :**
Vérifiez que le fichier `app/core/exceptions.py` existe et contient bien la classe.

---

### Problème : Logging ne fonctionne pas

**Erreur :**
Les logs n'apparaissent pas dans la console.

**Solution :**
Assurez-vous que `setup_logging()` est appelé au démarrage de l'application :

```python
# main.py
from app.core.logging_config import setup_logging

setup_logging()  # Ajouter cette ligne au début

app = FastAPI(...)
```

---

### Problème : Emails ne sont pas envoyés

**Erreur :**
```
EmailDeliveryException: Configuration SMTP manquante
```

**Solution :**
Vérifiez votre fichier `.env` :

```env
GMAIL_USER=votre.email@gmail.com
GMAIL_APP_PASSWORD=votre_app_password
```

Pour générer un App Password Gmail :
1. Allez sur https://myaccount.google.com/security
2. Activez la validation en 2 étapes
3. Générez un mot de passe d'application

---

## 📞 Support

Si vous rencontrez des problèmes lors de la migration :

1. Consultez les logs : `logger.error()` affiche des détails
2. Vérifiez les imports : tous les nouveaux modules sont importés ?
3. Testez étape par étape : ne migrez pas tout d'un coup

---

**🎉 Bonne migration !**
