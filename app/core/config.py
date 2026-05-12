"""
config/settings.py
==================
Configuration centralisée de l'application « Bibliothèque Numérique ».

Architecture :
    - Une seule classe racine `Settings` lit le fichier `.env` (via model_config).
    - Toutes les sous-sections sont de simples `BaseModel` : elles reçoivent
      leurs valeurs depuis `Settings`, sans accès disque supplémentaire.
    - Les variables d'environnement prioritaires sont déclarées directement dans
      `Settings` avec `Field(default=..., validation_alias=...)` si nécessaire.

Usage :
    from config.settings import settings

    db_url  = settings.database.url
    secret  = settings.security.secret_key
    primary = settings.colors.primary
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# ==============================================================================
# SECTION 1 — APPLICATION & SERVEUR
# ==============================================================================

class ApplicationSettings(BaseModel):
    """Métadonnées et mode d'exécution de l'application."""

    name: str        = "Bibliothèque Numérique"
    description: str = "Plateforme documentaire premium"
    version: str     = "1.0.0"
    debug: bool      = True


class ServerSettings(BaseModel):
    """Paramètres du serveur ASGI (Uvicorn / Hypercorn)."""

    host: str   = "0.0.0.0"
    port: int   = 8000
    reload: bool = True   # À mettre à False en production


class PathSettings(BaseModel):
    """
    Chemins absolus des répertoires critiques.

    Tous les chemins sont calculés relativement à ce fichier pour garantir
    la portabilité quel que soit le répertoire de travail courant.
    """

    # Racine du projet  (3 niveaux au-dessus de ce fichier : config/ → src/ → /)
    base_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent.parent)

    # Couche présentation
    templates_dir: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "presentation" / "templates"
    )
    static_dir: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "presentation" / "web" / "static"
    )

    # Sous-dossiers statiques
    css_dir:    Path = Field(default_factory=lambda: Path(__file__).parent.parent / "presentation" / "web" / "static" / "css")
    js_dir:     Path = Field(default_factory=lambda: Path(__file__).parent.parent / "presentation" / "web" / "static" / "js")
    images_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "presentation" / "web" / "static" / "images")
    docs_dir:   Path = Field(default_factory=lambda: Path(__file__).parent.parent / "presentation" / "web" / "static" / "docs")

    # Préfixes URL exposés par FastAPI (montage StaticFiles)
    static_url:       str = "/static"
    health_check_url: str = "/health"


# ==============================================================================
# SECTION 2 — BASE DE DONNÉES & SÉCURITÉ
# ==============================================================================

class DatabaseSettings(BaseModel):
    """
    Connexion à la base de données.

    La valeur de `url` est surchargeable via la variable d'environnement
    DATABASE_URL définie dans le fichier .env (lu une seule fois par Settings).
    """

    url: str      = "sqlite:///./bibliotheque.db"
    echo_sql: bool = False   # True pour afficher les requêtes SQL en développement


class SecuritySettings(BaseModel):
    """
    Paramètres de sécurité JWT et OAuth2.

    ⚠️  Ne jamais committer une vraie `secret_key` dans le dépôt.
         Définissez SECRET_KEY dans le fichier .env ou les variables d'environnement
         de votre plateforme de déploiement.
    """

    secret_key: str                  = "changez-moi-en-production-cle-aleatoire-256-bits"
    algorithm: str                   = "HS256"
    access_token_expire_minutes: int = 30
    oauth2_token_url: str            = "/api/auth/login"


# ==============================================================================
# SECTION 3 — DESIGN SYSTEM (COULEURS, TYPOGRAPHIE, ANIMATIONS)
# ==============================================================================

class ColorSettings(BaseModel):
    """
    Palette de couleurs — valeurs des variables CSS du design system.

    Conventions de nommage :
        primary / primary_light  → couleur principale et variante claire
        accent_*                 → couleurs d'accentuation
        neutral_*                → niveaux de gris fonctionnels
        hero_*                   → couleurs spécifiques à la section héro
    """

    # -- Couleurs primaires -------------------------------------------------------
    primary:       str = "#0f3a7d"
    primary_light: str = "#1a4fa3"

    # -- Accents ------------------------------------------------------------------
    accent_green:       str = "#22c55e"
    accent_green_light: str = "#4ade80"

    # -- Neutres ------------------------------------------------------------------
    neutral_light: str = "#f8f9fa"
    neutral_dark:  str = "#1f2937"
    border_light:  str = "#e5e7eb"

    # -- Ombres (box-shadow) -------------------------------------------------------
    shadow_sm: str = "0 1px 2px 0 rgba(0, 0, 0, 0.05)"
    shadow_md: str = "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
    shadow_lg: str = "0 10px 15px -3px rgba(0, 0, 0, 0.1)"

    # -- Gradient de la section héro ----------------------------------------------
    hero_gradient_start:  str = "#0f3a7d"
    hero_gradient_middle: str = "#1a4fa3"
    hero_gradient_end:    str = "#0f3a7d"

    # -- Overlays décoratifs (pseudo-éléments CSS) --------------------------------
    hero_overlay_1: str = "rgba(34, 197, 94, 0.1)"
    hero_overlay_2: str = "rgba(26, 79, 163, 0.1)"
    hero_overlay_3: str = "rgba(255, 255, 255, 0.05)"


class TypographySettings(BaseModel):
    """Paramètres typographiques globaux."""

    font_family_sans: str = "Inter, system-ui, sans-serif"


class AnimationSettings(BaseModel):
    """
    Durées, easings et comportements des animations/transitions CSS et JS.

    Les valeurs sont injectées dans les templates Jinja2 pour générer
    dynamiquement les propriétés CSS et les constantes JavaScript.
    """

    # -- Animation « float » (éléments décoratifs flottants) ---------------------
    float_duration:    str = "6s"
    float_easing:      str = "ease-in-out"
    float_translate_y: str = "-20px"
    float_translate_x: str = "10px"

    # -- Animations d'entrée ------------------------------------------------------
    slide_in_duration: str = "0.6s"
    slide_in_easing:   str = "ease-out"
    fade_in_duration:  str = "0.6s"
    fade_in_easing:    str = "ease-out"

    # -- Interactions cartes -------------------------------------------------------
    card_hover_duration:  str = "300ms"
    hover_scale_translate: str = "-translate-y-1"   # Classe Tailwind

    # -- Carrousel ----------------------------------------------------------------
    carousel_scroll_distance: int   = 300    # px défilés par clic
    intersection_observer_threshold: float = 0.1   # seuil IntersectionObserver


# ==============================================================================
# SECTION 4 — BRANDING & CONTENU ÉDITORIAL
# ==============================================================================

class BrandingSettings(BaseModel):
    """
    Textes et libellés de l'interface utilisateur.

    Centraliser ici tous les libellés évite la duplication dans les templates
    et facilite les futures traductions (i18n).
    """

    # -- Identité -----------------------------------------------------------------
    brand_name:       str = "Bibliothèque"
    brand_tagline:    str = "Ressources Académiques"
    brand_logo_emoji: str = "📚"

    # -- Section héro -------------------------------------------------------------
    hero_title:       str = "Bibliothèque Numérique en"
    hero_description: str = (
        "Explorez des milliers de ressources académiques premium : "
        "revues, ouvrages, articles, et plus."
    )

    # -- Recherche ----------------------------------------------------------------
    search_placeholder:     str = "Recherchez des revues, ouvrages, articles..."
    search_advanced_label:  str = "Recherche avancée"

    # -- Titres de sections -------------------------------------------------------
    section_recent_title:      str = "Récemment ajoutés"
    section_recent_desc:       str = "Les nouvelles ressources de cette semaine"

    section_trending_title:    str = "Tendances & Populaires"
    section_trending_desc:     str = "Ce que lisent les autres utilisateurs"

    section_collections_title: str = "Collections Curées"
    section_collections_desc:  str = "Sélections éditoriales par nos experts"

    section_authors_title:     str = "Auteurs en vedette"
    section_authors_desc:      str = "Les penseurs qui façonnent notre époque"

    section_partners_title:    str = "Nos partenaires institutionnels"
    section_partners_desc:     str = "Des collaborations avec les meilleures institutions mondiales"

    # -- Call-to-action premium ---------------------------------------------------
    cta_premium_title:  str = "Accédez à l'accès complet"
    cta_premium_desc:   str = "Débloquez l'accès illimité à toutes nos ressources avec un abonnement premium"
    cta_premium_button: str = "Découvrir les plans"

    # -- Navigation ---------------------------------------------------------------
    login_button: str = "Connexion"

    # -- Pied de page -------------------------------------------------------------
    footer_copyright: str = "© 2026 Bibliothèque Numérique. Tous droits réservés."


class ContentTypesSettings(BaseModel):
    """
    Types de documents disponibles dans le catalogue.

    Chaque entrée alimente les filtres de recherche et les badges d'interface.
    Structure : value (slug URL), label (affiché), emoji (icône fallback).
    """

    types: list[dict[str, str]] = [
        {"value": "tous",       "label": "Tous les contenus", "emoji": ""},
        {"value": "revues",     "label": "Revues",            "emoji": "📰"},
        {"value": "ouvrages",   "label": "Ouvrages",          "emoji": "📕"},
        {"value": "magazines",  "label": "Magazines",         "emoji": "📑"},
        {"value": "articles",   "label": "Articles",          "emoji": "📄"},
        {"value": "dossiers",   "label": "Dossiers",          "emoji": "📂"},
        {"value": "rencontres", "label": "Rencontres",        "emoji": "🎤"},
    ]


class DisciplinesSettings(BaseModel):
    """
    Liste des disciplines académiques proposées.

    Utilisée pour le filtrage et la navigation thématique.
    """

    disciplines: list[str] = [
        "Ressources générales",
        "Informatique",
        "Médecine",
        "Droit",
        "Sciences Humaines",
        "Sciences Naturelles",
        "Ingénierie",
        "Arts & Culture",
    ]


# ==============================================================================
# SECTION 5 — DONNÉES DE DÉMONSTRATION (fixtures)
# ==============================================================================

class SampleDocumentsSettings(BaseModel):
    """
    Jeu de données fictif utilisé en développement et en démo.

    À remplacer par de vraies données en production (base de données ou CMS).
    Les URLs d'images pointent vers Unsplash avec paramètres de redimensionnement.
    """

    # -- Documents récents --------------------------------------------------------
    recent_documents: list[dict[str, Any]] = [
        {
            "id": 1,
            "title":       "Introduction à l'IA",
            "description": "Guide complet sur les concepts fondamentaux",
            "type":        "Ouvrage",
            "author":      "Dr. Martin",
            "collection":  "Sciences Informatiques",
            "cover_image": "https://images.unsplash.com/photo-1516979187457-635ffe35ff15?w=300&h=400&fit=crop",
        },
        {
            "id": 2,
            "title":       "Journal de Physique Vol. 45",
            "description": "Édition spéciale : Mécanique quantique",
            "type":        "Revue",
            "author":      "Collectif",
            "collection":  "Revues Scientifiques",
            "cover_image": "https://images.unsplash.com/photo-1507842217343-583bb7270b66?w=300&h=400&fit=crop",
        },
        {
            "id": 3,
            "title":       "Critique Littéraire n°12",
            "description": "Analyse des œuvres contemporaines",
            "type":        "Magazine",
            "author":      "Édition 2026",
            "collection":  "Littérature",
            "cover_image": "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?w=300&h=400&fit=crop",
        },
        {
            "id": 4,
            "title":       "Algorithmes Avancés",
            "description": "Structures de données et optimisations",
            "type":        "Ouvrage",
            "author":      "Prof. Dupont",
            "collection":  "Informatique",
            "cover_image": "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b?w=300&h=400&fit=crop",
        },
    ]

    # -- Documents tendances -------------------------------------------------------
    trending_documents: list[dict[str, Any]] = [
        {
            "id": 5,
            "title":       "Cybersécurité 2026",
            "description": "Menaces et solutions actuelles",
            "type":        "Ouvrage",
            "author":      "Expert Security",
            "collection":  "Tech",
            "cover_image": "https://images.unsplash.com/photo-1563986768609-322da13575f3?w=300&h=400&fit=crop",
        },
        {
            "id": 6,
            "title":       "IA Responsable",
            "description": "Éthique et gouvernance",
            "type":        "Dossier",
            "author":      "Think Tank",
            "collection":  "Futur",
            "cover_image": "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=300&h=400&fit=crop",
        },
        {
            "id": 7,
            "title":       "Sustainability Report 2026",
            "description": "Rapports des institutions durables",
            "type":        "Article",
            "author":      "Collectif",
            "collection":  "ESG",
            "cover_image": "https://images.unsplash.com/photo-1478860409698-8707c313ee8b?w=300&h=400&fit=crop",
        },
        {
            "id": 8,
            "title":       "Blockchain Expliqué",
            "description": "Guide du développeur",
            "type":        "Ouvrage",
            "author":      "Dev Lead",
            "collection":  "Web3",
            "cover_image": "https://images.unsplash.com/photo-1516321318423-f06f70a504f5?w=300&h=400&fit=crop",
        },
    ]

    # -- Collections mises en avant ------------------------------------------------
    featured_collections: list[dict[str, Any]] = [
        {
            "name":        "Intelligence Artificielle",
            "description": "Explorez les frontières de l'IA : machine learning, deep learning et applications",
            "icon":        "🔬",
            "count":       24,
        },
        {
            "name":        "Développement Durable",
            "description": "Ressources sur l'environnement, la durabilité et les ODD",
            "icon":        "🌍",
            "count":       18,
        },
        {
            "name":        "Littérature & Philosophie",
            "description": "Classiques et œuvres contemporaines de la pensée humaine",
            "icon":        "📖",
            "count":       32,
        },
    ]

    # -- Auteurs en vedette --------------------------------------------------------
    featured_authors: list[dict[str, Any]] = [
        {"id": 1, "name": "Dr. Jean Dupont",  "specialty": "Spécialiste IA et Machine Learning", "emoji": "👨‍🔬", "publication_count": 12},
        {"id": 2, "name": "Prof. Marie Chen", "specialty": "Développement Durable",              "emoji": "👩‍🏫", "publication_count":  8},
        {"id": 3, "name": "Dr. Ahmed Khalil", "specialty": "Littérature Comparée",               "emoji": "📚",  "publication_count": 15},
        {"id": 4, "name": "Dr. Lisa Mueller", "specialty": "Cybersécurité",                      "emoji": "🔐",  "publication_count": 10},
    ]


class DocumentDetailSettings(BaseModel):
    """
    Valeurs par défaut pour les pages de détail d'un document.

    Utilisées quand un champ n'est pas renseigné en base de données.
    Le pattern `{id}` est interpolé dynamiquement dans les routes.
    """

    default_cover_image:  str        = "/static/images/default_cover.jpg"
    default_pdf_pattern:  str        = "/static/docs/sample_{id}.pdf"
    default_language:     str        = "Français"
    default_rating:       float      = 0.0
    default_pages:        int        = 342
    default_isbn_pattern: str        = "978-2-123456-78-9"
    default_publisher:    str        = "Presses Universitaires Factices"
    default_breadcrumb:   str        = "Catalogue"
    default_tags:         list[str]  = ["philosophie", "histoire", "analyse"]


# ==============================================================================
# SECTION 6 — MESSAGES SYSTÈME
# ==============================================================================

class ErrorMessagesSettings(BaseModel):
    """
    Messages d'erreur standardisés renvoyés par l'API et affichés dans l'UI.

    Centraliser ces chaînes facilite la cohérence et une future localisation.
    """

    auth_failed:       str = "Identifiants invalides"
    user_inactive:     str = "Utilisateur inactif"
    permission_denied: str = "Permission insuffisante"
    not_found_title:   str = "404 - Page non trouvée"
    not_found_message: str = "Désolé, la ressource demandée n'existe pas."


# ==============================================================================
# SECTION 7 — EMAIL
# ==============================================================================

class EmailSettings(BaseModel):
    """
    Paramètres SMTP — valeurs injectées depuis Settings (pas de lecture .env directe).
    Ne pas ajouter de validation_alias ici : ce BaseModel ne lit pas le .env.
    """
    provider:           str = "GMAIL"
    gmail_user:         str = ""
    gmail_app_password: str = ""


# ==============================================================================
# SECTION 8 — CONFIGURATION RACINE
# ==============================================================================

class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # -- Variables d'environnement prioritaires -----------------------------------
    database_url: str = Field(default="sqlite:///./bibliotheque.db")
    secret_key:   str = Field(default="changez-moi-en-production-cle-aleatoire-256-bits")
    base_url:     str = Field(default="http://localhost:8000")

    # Variables email lues directement depuis .env
    EMAIL_PROVIDER:      str = Field(default="GMAIL")
    GMAIL_USER:          str = Field(default="")
    GMAIL_APP_PASSWORD:  str = Field(default="")

    # -- Sous-sections ------------------------------------------------------------
    app:        ApplicationSettings = Field(default_factory=ApplicationSettings)
    server:     ServerSettings      = Field(default_factory=ServerSettings)
    paths:      PathSettings        = Field(default_factory=PathSettings)
    colors:     ColorSettings       = Field(default_factory=ColorSettings)
    typography: TypographySettings  = Field(default_factory=TypographySettings)
    animations: AnimationSettings   = Field(default_factory=AnimationSettings)
    branding:   BrandingSettings    = Field(default_factory=BrandingSettings)
    content_types: ContentTypesSettings  = Field(default_factory=ContentTypesSettings)
    disciplines:   DisciplinesSettings   = Field(default_factory=DisciplinesSettings)
    sample_documents: SampleDocumentsSettings = Field(default_factory=SampleDocumentsSettings)
    document_detail:  DocumentDetailSettings  = Field(default_factory=DocumentDetailSettings)
    errors: ErrorMessagesSettings = Field(default_factory=ErrorMessagesSettings)

    # -- Propriétés calculées (hydratées avec les vraies valeurs .env) ------------

    @property
    def database(self) -> DatabaseSettings:
        return DatabaseSettings(url=self.database_url)

    @property
    def security(self) -> SecuritySettings:
        return SecuritySettings(secret_key=self.secret_key)

    @property
    def email(self) -> EmailSettings:
        """Retourne un EmailSettings hydraté avec les vraies valeurs .env."""
        return EmailSettings(
            provider=self.EMAIL_PROVIDER,
            gmail_user=self.GMAIL_USER,
            gmail_app_password=self.GMAIL_APP_PASSWORD,
        )


# ==============================================================================
# INSTANCE GLOBALE — importer depuis ce module uniquement
# ==============================================================================

settings = Settings()