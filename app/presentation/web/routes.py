"""
Routes FastAPI pour la présentation web (monolithique).
Authentification par session HTTP (cookie), inscription en deux étapes.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import (
    EmailAlreadyExistsException,
    UsernameAlreadyExistsException,
    EmailDeliveryException,
)
from app.core.logging_config import get_logger
from app.infrastructure.database import get_db
from app.schemas.auth import UserLoginRequest, UserRegisterRequest
from app.services.auth_service import AuthService
from app.security.depends import get_current_user_optional

logger = get_logger(__name__)


# ==============================================================================
# TEMPLATES JINJA2
# ==============================================================================
templates = Jinja2Templates(directory=str(settings.paths.templates_dir))


def get_global_context(request: Request, current_user=None) -> dict:
    """Contexte global injecté dans tous les templates."""
    return {
        "request":         request,
        "current_user":    current_user,
        "app_name":        settings.branding.brand_name,
        "app_tagline":     settings.branding.brand_tagline,
        "app_logo":        settings.branding.brand_logo_emoji,
        "disciplines":     settings.disciplines.disciplines,
        "content_types":   settings.content_types.types,
        "footer_copyright": settings.branding.footer_copyright,
    }


# ==============================================================================
# ROUTER
# ==============================================================================
router = APIRouter(prefix="", tags=["web"])


# ------------------------------------------------------------------------------
# Pages publiques
# ------------------------------------------------------------------------------
@router.get("/", response_class=HTMLResponse)
async def homepage(
    request: Request,
    current_user=Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Page d'accueil."""
    context = get_global_context(request, current_user)
    context.update({
        "recent_documents":     settings.sample_documents.recent_documents,
        "trending_documents":   settings.sample_documents.trending_documents,
        "featured_collections": settings.sample_documents.featured_collections,
        "featured_authors":     settings.sample_documents.featured_authors,
    })
    return templates.TemplateResponse(request=request, name="index.html", context=context)


@router.get("/search", response_class=HTMLResponse)
async def search(
    request: Request,
    q: str = "",
    current_user=Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    all_docs = settings.sample_documents.recent_documents + settings.sample_documents.trending_documents
    results = [doc for doc in all_docs if q.lower() in doc["title"].lower()]
    context = get_global_context(request, current_user)
    context.update({"query": q, "results": results, "results_count": len(results)})
    return templates.TemplateResponse(request=request, name="search.html", context=context)



@router.get("/advanced-search", response_class=HTMLResponse)
async def advanced_search(request: Request, current_user=Depends(get_current_user_optional)):
    context = get_global_context(request, current_user)
    return templates.TemplateResponse(request=request, name="advanced_search.html", context=context)


@router.get("/document/{document_id}", response_class=HTMLResponse)
async def document_detail(
    request: Request,
    document_id: int,
    current_user=Depends(get_current_user_optional),
):
    detail = settings.document_detail
    fake_document = {
        "id": document_id,
        "title": f"Titre du document #{document_id}",
        "subtitle": "Sous-titre explicatif",
        "author": "Auteur Factice",
        "author_id": 1,
        "description": "Description détaillée...",
        "cover_url": detail.default_cover_image,
        "collection": "Sciences Humaines",
        "collection_id": 3,
        "pdf_url": detail.default_pdf_pattern.format(id=document_id),
        "date_publication": "2023-05-15",
        "pages": detail.default_pages,
        "isbn": detail.default_isbn_pattern,
        "language": detail.default_language,
        "publisher": detail.default_publisher,
        "tags": list(detail.default_tags),
        "rating_avg": detail.default_rating,
        "rating_count": 12,
        "available": True,
        "download_count": 87,
        "view_count": 230,
        "similar_documents": [
            {"id": i, "title": f"Document similaire {i}", "author": "Auteur X", "cover_url": detail.default_cover_image}
            for i in range(1, 4)
        ],
    }
    context = get_global_context(request, current_user)
    context.update({
        "document": fake_document,
        "collections": settings.sample_documents.featured_collections,
        "breadcrumb": detail.default_breadcrumb,
    })
    return templates.TemplateResponse(request=request, name="detail_book.html", context=context)


# ------------------------------------------------------------------------------
# AUTHENTIFICATION (inscription, connexion, déconnexion)
# ------------------------------------------------------------------------------
@router.get("/inscription", response_class=HTMLResponse)
async def inscription_form(
    request: Request,
    success: bool = False,
    email: str = "",          # optionnel : récupéré depuis l'URL (?email=...)
    current_user=Depends(get_current_user_optional),
):
    """
    Affiche le formulaire d'inscription (étape 1) ou le message de confirmation email.
    """
    context = get_global_context(request, current_user)
    if success:
        # Mode "email envoyé" : on affiche la page sans formulaire
        context.update({
            "step": "email_sent",
            "success": True,                 # ← crucial pour le template
            "old": {"email": email} if email else {},  # ← pour afficher l’adresse
        })
    else:
        context.update({
            "step": "register",
            "success": False,
            "errors": {},
            "old": {},
        })
    return templates.TemplateResponse(request=request, name="register.html", context=context)


@router.post("/inscription", response_class=HTMLResponse)
async def inscription_submit(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    """
    Traite le formulaire d'inscription (étape 1) : crée l'utilisateur (inactif, non vérifié)
    et envoie l'email de confirmation. Redirige vers /inscription?success=1.
    """
    from urllib.parse import quote
    from pydantic import ValidationError

    form = await request.form()
    old = {
        "prenom": form.get("prenom", "").strip(),
        "nom":    form.get("nom", "").strip(),
        "username": form.get("username", "").strip(),
        "email":  form.get("email", "").strip(),
        "newsletter": form.get("newsletter"),
        "cgu":    form.get("cgu"),
    }

    # Validation simple côté formulaire
    errors = {}
    if not old["prenom"]:
        errors["prenom"] = "Le prénom est obligatoire."
    if not old["nom"]:
        errors["nom"] = "Le nom est obligatoire."
    if not old["username"]:
        errors["username"] = "Le nom d'utilisateur est obligatoire."
    if not old["email"] or "@" not in old["email"]:
        errors["email"] = "Adresse e-mail invalide."
    if not old["cgu"]:
        errors["cgu"] = "Vous devez accepter les conditions."

    if errors:
        context = get_global_context(request)
        context.update({"step": "register", "errors": errors, "old": old})
        return templates.TemplateResponse(
            request=request, name="register.html", context=context, status_code=422
        )

    try:
        auth_service = AuthService(db)
        register_data = UserRegisterRequest(
            email=old["email"],
            username=old["username"],
            first_name=old["prenom"],
            last_name=old["nom"],
            password="",
        )
        result = auth_service.register(register_data)

        encoded_email = quote(old["email"], safe="")
        return RedirectResponse(
            url=f"/inscription?success=1&email={encoded_email}",
            status_code=303
        )
    
    except EmailAlreadyExistsException as e:
        logger.warning(f"Email déjà utilisé: {old['email']}")
        errors["email"] = e.message
    
    except UsernameAlreadyExistsException as e:
        logger.warning(f"Username déjà pris: {old['username']}")
        errors["username"] = e.message
    
    except EmailDeliveryException as e:
        logger.error(f"Erreur d'envoi d'email: {e.message}")
        errors["global"] = "Impossible d'envoyer l'email de vérification. Veuillez réessayer plus tard."

    except ValidationError as e:
        logger.warning(f"Erreur de validation: {e}")
        for error in e.errors():
            field = error["loc"][0]
            errors[field] = error["msg"]
    
    except HTTPException as e:
        logger.error(f"Erreur HTTP: {e.detail}")
        if e.status_code == 409:
            errors["email"] = e.detail
        else:
            errors["global"] = str(e.detail)
    
    except Exception as e:
        logger.error(f"Erreur inattendue lors de l'inscription: {e}", exc_info=True)
        errors["global"] = "Une erreur technique est survenue. Veuillez réessayer."
    
    # Affichage du formulaire avec erreurs
    context = get_global_context(request)
    context.update({"step": "register", "errors": errors, "old": old})
    return templates.TemplateResponse(
        request=request, name="register.html", context=context, status_code=422
    )


@router.get("/set-password", response_class=HTMLResponse)
async def set_password_form(
    request: Request,
    token: str,
    current_user=Depends(get_current_user_optional),
):
    """
    Affiche le formulaire de création de mot de passe (étape 2) après clic sur le lien email.
    """
    # On ne vérifie pas le token ici, on le passe au template qui le mettra dans un champ caché
    context = get_global_context(request, current_user)
    context.update({
        "step": "set_password",
        "token": token,
        "errors": {},
    })
    return templates.TemplateResponse(request=request, name="register.html", context=context)


@router.post("/set-password", response_class=HTMLResponse)
async def set_password_submit(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    """
    Valide le token, enregistre le mot de passe, connecte l'utilisateur (crée une session)
    et redirige vers la page d'accueil.
    """
    form = await request.form()
    token = form.get("token")
    password = form.get("password", "")
    password_confirm = form.get("password_confirmation", "")

    errors = {}
    if not password:
        errors["password"] = "Le mot de passe est obligatoire."
    elif len(password) < 8:
        errors["password"] = "Minimum 8 caractères."
    if password != password_confirm:
        errors["password_confirmation"] = "Les mots de passe ne correspondent pas."

    if errors:
        context = get_global_context(request)
        context.update({"step": "set_password", "token": token, "errors": errors})
        return templates.TemplateResponse(request=request, name="register.html", context=context, status_code=422)

    try:
        auth_service = AuthService(db, request)
        # Vérification du token et activation du compte
        verify_result = auth_service.verify_email(token)
        # Récupérer l'utilisateur (le token contient l'id)
        from app.security.security_password import decode_access_token
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
        user = auth_service.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(404, "Utilisateur introuvable")
        # Mettre à jour le mot de passe
        from app.security.security_password import get_password_hash
        user.hashed_password = get_password_hash(password)
        auth_service.user_repo.db.commit()
        # Maintenant, connecter l'utilisateur (créer une session)
        # On simule un payload de login (on a l'email ou username)
        login_payload = UserLoginRequest(identifier=user.email, password=password)
        session_id, cookie_params = auth_service.login(login_payload)
        
        # Créer la redirection ET définir le cookie dessus
        redirect_response = RedirectResponse(url="/", status_code=303)
        redirect_response.set_cookie(**cookie_params)
        
        return redirect_response
    except HTTPException as e:
        # Token invalide ou expiré
        errors["global"] = e.detail
        context = get_global_context(request)
        context.update({"step": "set_password", "token": token, "errors": errors})
        return templates.TemplateResponse(request=request, name="register.html", context=context, status_code=400)


@router.get("/connexion", response_class=HTMLResponse)
async def login_form(
    request: Request,
    registered: bool = False,
    current_user=Depends(get_current_user_optional),
):
    """Affiche le formulaire de connexion."""
    context = get_global_context(request, current_user)
    context.update({"registered": registered, "errors": {}, "old": {}})
    return templates.TemplateResponse(request=request, name="login.html", context=context)


@router.post("/connexion", response_class=HTMLResponse)
async def login_submit(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    """Authentifie l'utilisateur et crée une session."""
    form = await request.form()
    identifier = form.get("identifier", "").strip()
    password = form.get("password", "")

    errors = {}
    if not identifier or not password:
        errors["global"] = "Identifiant et mot de passe requis."

    if not errors:
        try:
            auth_service = AuthService(db, request)
            login_payload = UserLoginRequest(identifier=identifier, password=password)
            session_id, cookie_params = auth_service.login(login_payload)
            
            logger.info(f"Cookie défini pour session: {session_id}")
            
            # Créer la redirection ET définir le cookie dessus
            redirect_response = RedirectResponse(url="/", status_code=303)
            redirect_response.set_cookie(**cookie_params)
            
            return redirect_response
        
        except Exception as e:
            # Capturer toutes les exceptions (personnalisées ou HTTPException)
            logger.error(f"Erreur de connexion: {e}")
            errors["global"] = str(e.message) if hasattr(e, 'message') else str(e)

    context = get_global_context(request)
    context.update({"errors": errors, "old": {"identifier": identifier}})
    return templates.TemplateResponse(request=request, name="login.html", context=context, status_code=401)


@router.get("/logout", response_class=HTMLResponse)
async def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    """Déconnecte l'utilisateur (révoque la session)."""
    session_id = request.cookies.get("session_id")
    if session_id:
        auth_service = AuthService(db, request)
        auth_service.logout(session_id)
    response.delete_cookie("session_id")
    return RedirectResponse(url="/", status_code=303)


