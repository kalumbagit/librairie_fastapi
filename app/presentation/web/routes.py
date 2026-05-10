"""
Routes FastAPI pour la présentation web
"""

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates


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


# =========================================================
# DONNÉES DE DÉMONSTRATION
# =========================================================

SAMPLE_RECENT_DOCUMENTS = [
    {
        "id": 1,
        "title": "Introduction à l'IA",
        "description": "Guide complet sur les concepts fondamentaux",
        "type": "Ouvrage",
        "author": "Dr. Martin",
        "collection": "Sciences Informatiques",
        "cover_image": "https://images.unsplash.com/photo-1516979187457-635ffe35ff15?w=300&h=400&fit=crop"
    },
    {
        "id": 2,
        "title": "Journal de Physique Vol. 45",
        "description": "Édition spéciale : Mécanique quantique",
        "type": "Revue",
        "author": "Collectif",
        "collection": "Revues Scientifiques",
        "cover_image": "https://images.unsplash.com/photo-150784272343-583f20270319?w=300&h=400&fit=crop"
    },
    {
        "id": 3,
        "title": "Critique Littéraire n°12",
        "description": "Analyse des œuvres contemporaines",
        "type": "Magazine",
        "author": "Édition 2026",
        "collection": "Littérature",
        "cover_image": "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?w=300&h=400&fit=crop"
    },
    {
        "id": 4,
        "title": "Algorithmes Avancés",
        "description": "Structures de données et optimisations",
        "type": "Ouvrage",
        "author": "Prof. Dupont",
        "collection": "Informatique",
        "cover_image": "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b?w=300&h=400&fit=crop"
    },
]


SAMPLE_TRENDING_DOCUMENTS = [
    {
        "id": 5,
        "title": "Cybersécurité 2026",
        "description": "Menaces et solutions actuelles",
        "type": "Ouvrage",
        "author": "Expert Security",
        "collection": "Tech",
        "cover_image": "https://images.unsplash.com/photo-1563986768609-322da13575f3?w=300&h=400&fit=crop"
    },
    {
        "id": 6,
        "title": "IA Responsable",
        "description": "Éthique et gouvernance",
        "type": "Dossier",
        "author": "Think Tank",
        "collection": "Futur",
        "cover_image": "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=300&h=400&fit=crop"
    },
    {
        "id": 7,
        "title": "Sustainability Report 2026",
        "description": "Rapports des institutions durables",
        "type": "Article",
        "author": "Collectif",
        "collection": "ESG",
        "cover_image": "https://images.unsplash.com/photo-1478860409698-8707c313ee8b?w=300&h=400&fit=crop"
    },
    {
        "id": 8,
        "title": "Blockchain Expliqué",
        "description": "Guide du développeur",
        "type": "Ouvrage",
        "author": "Dev Lead",
        "collection": "Web3",
        "cover_image": "https://images.unsplash.com/photo-1516321318423-f06f70a504f5?w=300&h=400&fit=crop"
    },
]


FEATURED_COLLECTIONS = [
    {
        "name": "Intelligence Artificielle",
        "description": (
            "Explorez les frontières de l'IA : "
            "machine learning, deep learning et applications"
        ),
        "icon": "🔬",
        "count": 24
    },
    {
        "name": "Développement Durable",
        "description": (
            "Ressources sur l'environnement, "
            "la durabilité et les ODD"
        ),
        "icon": "🌍",
        "count": 18
    },
    {
        "name": "Littérature & Philosophie",
        "description": (
            "Classiques et œuvres contemporaines "
            "de la pensée humaine"
        ),
        "icon": "📖",
        "count": 32
    },
]


# =========================================================
# ROUTES WEB
# =========================================================

@router.get("/", response_class=HTMLResponse)
async def homepage(request: Request):
    """
    Page d'accueil principale
    """

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "recent_documents": SAMPLE_RECENT_DOCUMENTS,
            "trending_documents": SAMPLE_TRENDING_DOCUMENTS,
            "featured_collections": FEATURED_COLLECTIONS,
        }
    )


@router.get("/search", response_class=HTMLResponse)
async def search(
    request: Request,
    q: str = ""
):
    """
    Page de résultats de recherche
    """

    # Simulation de résultats
    results = [
        doc
        for doc in (
            SAMPLE_RECENT_DOCUMENTS +
            SAMPLE_TRENDING_DOCUMENTS
        )
        if q.lower() in doc["title"].lower()
    ]

    return templates.TemplateResponse(
        request=request,
        name="search.html",
        context={
            "query": q,
            "results": results,
            "results_count": len(results)
        }
    )


@router.get("/advanced-search", response_class=HTMLResponse)
async def advanced_search(request: Request):
    """
    Page de recherche avancée
    """

    return templates.TemplateResponse(
        request=request,
        name="advanced_search.html",
        context={}
    )

@router.get("/document/{document_id}", response_class=HTMLResponse)
async def document_detail(request: Request, document_id: int):
    """
    Page de détail d'un document
    """
    # Données factices pour le document
    fake_document = {
        "id": document_id,
        "title": f"Titre du document #{document_id}",
        "subtitle": "Sous-titre explicatif",
        "author": "Auteur Factice",
        "author_id": 1,
        "description": "Ceci est une description détaillée du document. Elle pourrait contenir plusieurs paragraphes expliquant le contenu, le contexte et l'importance de cette ressource académique.",
        "cover_url": "/static/images/default_cover.jpg",
        "collection": "Sciences Humaines",
        "collection_id": 3,
        "pdf_url": f"/static/docs/sample_{document_id}.pdf",
        "date_publication": "2023-05-15",
        "pages": 342,
        "isbn": "978-2-123456-78-9",
        "language": "Français",
        "publisher": "Presses Universitaires Factices",
        "tags": ["philosophie", "histoire", "analyse"],
        "rating_avg": 4.5,
        "rating_count": 12,
        "available": True,
        "download_count": 87,
        "view_count": 230,
        "similar_documents": [
            {"id": i, "title": f"Document similaire {i}", "author": "Auteur X", "cover_url": "/static/images/default_cover.jpg"}
            for i in range(1, 4)
        ]
    }

    return templates.TemplateResponse(
        request=request,
        name="detail_book.html",
        context={
            "document": fake_document,
            "collections": FEATURED_COLLECTIONS
        }
    )