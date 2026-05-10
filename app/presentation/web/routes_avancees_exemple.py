"""
Exemples de routes avancées à ajouter progressivement
"""

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# À étendre dans routes.py

# EXEMPLE 1: API de recherche
@router.get("/api/search")
async def api_search(q: str = Query(""), skip: int = 0, limit: int = 10):
    """
    Recherche en temps réel
    Retourne les résultats en JSON
    """
    return {
        "query": q,
        "results": [],
        "total": 0
    }

# EXEMPLE 2: Filtrer par catégorie
@router.post("/api/filter")
async def api_filter(category: str = "all"):
    """
    Retourne les contenus filtrés par catégorie
    """
    return {
        "category": category,
        "documents": []
    }

# EXEMPLE 3: Ajouter un signet
@router.post("/api/bookmarks")
async def api_add_bookmark(document_id: int):
    """
    Ajouter un document aux favoris
    """
    return {
        "status": "success",
        "document_id": document_id,
        "bookmarked": True
    }

# EXEMPLE 4: Obtenir les recommandations
@router.get("/api/recommendations")
async def get_recommendations(user_id: int = None):
    """
    Retourne des recommandations personnalisées
    """
    return {
        "recommendations": [],
        "count": 0
    }

# EXEMPLE 5: Pagination
@router.get("/api/contents")
async def get_contents(skip: int = 0, limit: int = 10, category: str = "all"):
    """
    Retourne des contenus avec pagination
    """
    return {
        "skip": skip,
        "limit": limit,
        "total": 0,
        "items": []
    }
