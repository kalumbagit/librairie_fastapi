"""
Point d'entrée de l'application FastAPI
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.infrastructure.init_db import init_db
from app.presentation.web.routes import router as web_router


# ==============================================================================
# LIFESPAN — exécuté au démarrage et à l'arrêt
# ==============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Initialise la base de données au démarrage de l'application.
    Remplace l'ancien @app.on_event("startup") déprécié.
    """
    init_db()
    yield
    # Nettoyage éventuel à l'arrêt (fermeture de connexions, etc.)


# ==============================================================================
# APPLICATION
# ==============================================================================

app = FastAPI(
    title=settings.app.name,
    description=settings.app.description,
    version=settings.app.version,
    debug=settings.app.debug,
    lifespan=lifespan,
)

# Fichiers statiques
app.mount(
    settings.paths.static_url,
    StaticFiles(directory=str(settings.paths.static_dir)),
    name="static",
)

# Routes
app.include_router(web_router)


# ==============================================================================
# ROUTES SYSTÈME
# ==============================================================================

@app.get(settings.paths.health_check_url)
async def health_check():
    return {
        "status": "ok",
        "app":    settings.app.name,
        "version": settings.app.version,
    }


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        error_404_path = settings.paths.static_dir / "404.html"
        if error_404_path.exists():
            with open(error_404_path, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read(), status_code=404)
        return HTMLResponse(
            content=f"<h1>{settings.errors.not_found_title}</h1>"
                    f"<p>{settings.errors.not_found_message}</p>",
            status_code=404,
        )
    return await request.app.default_exception_handler(request, exc)


# ==============================================================================
# LANCEMENT LOCAL
# ==============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.server.host,
        port=settings.server.port,
        reload=settings.server.reload,
    )