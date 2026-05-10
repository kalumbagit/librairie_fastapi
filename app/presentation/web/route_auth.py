from fastapi import Request, Depends, HTTPException, status,APIRouter
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.security.depends import get_current_active_user
from app.security.security_password import verify_password, get_password_hash, create_access_token
from app.repositories.models import User,TokenBlacklist
from datetime import timedelta,datetime
from app.core.config import settings
import uuid
from fastapi.templating import Jinja2Templates
from pathlib import Path



# Formulaires factices (à sécuriser avec WTForms ou pydantic)
from pydantic import BaseModel


ACCESS_TOKEN_EXPIRE_MINUTES= settings.ACCESS_TOKEN_EXPIRE_MINUTES
# =========================================================
# CONFIGURATION DES CHEMINS
# =========================================================

# Ce fichier :
# app/presentation/web/routes.py

CURRENT_DIR = Path(__file__).resolve().parent

# app/presentation/templates
TEMPLATES_DIR = CURRENT_DIR.parent / "templates"





# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="",
    tags=["web"]
)


# =========================================================
# JINJA TEMPLATES
# =========================================================

templates = Jinja2Templates(
    directory=str(TEMPLATES_DIR)
)


class LoginForm(BaseModel):
    email_or_username: str
    password: str

class RegisterForm(BaseModel):
    email: str
    username: str
    password: str
    full_name: str = ""

# Page de connexion (GET)
@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# Traitement du formulaire de connexion (POST)
@router.post("/login")
async def login_post(
    request: Request,
    db: Session = Depends(get_db)
):
    form = await request.form()
    email_or_username = form.get("email_or_username")
    password = form.get("password")
    
    user = db.query(User).filter(
        (User.email == email_or_username) | (User.username == email_or_username)
    ).first()
    if not user or not verify_password(password, user.hashed_password):
        # Afficher la page avec erreur
        return templates.TemplateResponse("login.html", {"request": request, "error": "Identifiants invalides"})
    
    # Créer le token JWT et le stocker dans un cookie HttpOnly
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    jti = str(uuid.uuid4())
    access_token = create_access_token(
        data={"sub": user.id, "jti": jti},
        expires_delta=access_token_expires
    )
    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        secure=(not __debug__),  # True en production (HTTPS)
        samesite="lax"
    )
    return response

# Page d'inscription (GET)
@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

# Traitement inscription (POST)
@router.post("/register")
async def register_post(
    request: Request,
    db: Session = Depends(get_db)
):
    form = await request.form()
    email = form.get("email")
    username = form.get("username")
    password = form.get("password")
    full_name = form.get("full_name", "")
    
    # Validation simple
    existing = db.query(User).filter(
        (User.email == email) | (User.username == username)
    ).first()
    if existing:
        return templates.TemplateResponse("register.html", {"request": request, "error": "Email ou nom d'utilisateur existe déjà"})
    
    hashed = get_password_hash(password)
    new_user = User(
        email=email,
        username=username,
        hashed_password=hashed,
        full_name=full_name,
        is_active=True,
        is_verified=False
    )
    # Rôle par défaut
    from app.repositories.models import Role
    default_role = db.query(Role).filter(Role.name == "user").first()
    if not default_role:
        default_role = Role(name="user", description="Utilisateur standard")
        db.add(default_role)
        db.flush()
    new_user.roles.append(default_role)
    db.add(new_user)
    db.commit()
    
    # Auto-connexion après inscription
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    jti = str(uuid.uuid4())
    access_token = create_access_token(
        data={"sub": new_user.id, "jti": jti},
        expires_delta=access_token_expires
    )
    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax"
    )
    return response

# Déconnexion
@router.get("/logout")
async def logout(request: Request, db: Session = Depends(get_db)):
    # Optionnel: blacklister le token du cookie
    token_cookie = request.cookies.get("access_token")
    if token_cookie and token_cookie.startswith("Bearer "):
        token = token_cookie.split(" ")[1]
        try:
            from app.security.security_password import decode_access_token
            payload = decode_access_token(token)
            jti = payload.get("jti")
            exp = datetime.fromtimestamp(payload.get("exp"))
            blacklist_entry = TokenBlacklist(jti=jti, expires_at=exp)
            db.add(blacklist_entry)
            db.commit()
        except:
            pass
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("access_token")
    return response