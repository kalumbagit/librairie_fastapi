"""
Point d'entrée de l'application FastAPI
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

# Import des routes
from app.presentation.web.routes import router as web_router


# Initialisation FastAPI
app = FastAPI(
    title="Bibliothèque Numérique",
    description="Plateforme documentaire premium",
    version="1.0.0"
)

# Base du projet
BASE_DIR = Path(__file__).resolve().parent

# Dossier static
STATIC_DIR = BASE_DIR / "app" / "presentation" / "web" / "static"

# Monter les fichiers statiques
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

# Inclure les routes web
app.include_router(web_router)


# Route de santé
@app.get("/health")
async def health_check():
    """Vérification de l'état de l'application"""
    return {"status": "ok"}


# --- Gestionnaire personnalisé pour les erreurs 404 ---
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Renvoie une page 404 animée pour toutes les URLs non trouvées."""
    if exc.status_code == 404:
        # Chemin vers le fichier 404.html (dans le dossier static)
        error_404_path = STATIC_DIR / "404.html"
        if error_404_path.exists():
            with open(error_404_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            return HTMLResponse(content=html_content, status_code=404)
        else:
            # Fallback simple si le fichier n'existe pas
            return HTMLResponse(
                content="<h1>404 - Page non trouvée</h1><p>Désolé, la ressource demandée n'existe pas.</p>",
                status_code=404
            )
    # Pour les autres codes HTTP, comportement par défaut
    return await request.app.default_exception_handler(request, exc)


# Lancement local direct
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )