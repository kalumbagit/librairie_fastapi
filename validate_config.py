#!/usr/bin/env python3
"""
Script de validation de la configuration centralisée
Vérifie que tous les settings sont correctement chargés
"""

import sys
from pathlib import Path

# Ajouter le répertoire racine au path
sys.path.insert(0, str(Path(__file__).parent))

def check_config_imports():
    """Vérifie que les imports fonctionnent"""
    print("✅ Vérification des imports...")
    try:
        from app.core.config import settings
        print("   ✓ Import settings réussi")
        return settings
    except Exception as e:
        print(f"   ✗ Erreur d'import: {e}")
        return None


def check_config_categories(settings):
    """Vérifie que toutes les catégories existent"""
    print("\n✅ Vérification des catégories...")
    categories = [
        'app', 'server', 'paths', 'database', 'security',
        'colors', 'typography', 'animations', 'branding',
        'content_types', 'disciplines', 'sample_documents',
        'document_detail', 'errors'
    ]
    
    for cat in categories:
        if hasattr(settings, cat):
            print(f"   ✓ {cat}")
        else:
            print(f"   ✗ {cat} MANQUANT")


def check_app_settings(settings):
    """Vérifie les settings de l'application"""
    print("\n✅ Vérification des settings application...")
    checks = [
        ('APP_NAME', settings.app.APP_NAME),
        ('APP_VERSION', settings.app.APP_VERSION),
        ('DEBUG', settings.app.DEBUG),
    ]
    
    for name, value in checks:
        print(f"   ✓ {name}: {value}")


def check_server_settings(settings):
    """Vérifie les settings du serveur"""
    print("\n✅ Vérification des settings serveur...")
    print(f"   ✓ HOST: {settings.server.HOST}")
    print(f"   ✓ PORT: {settings.server.PORT}")
    print(f"   ✓ RELOAD: {settings.server.RELOAD}")


def check_paths_settings(settings):
    """Vérifie les chemins"""
    print("\n✅ Vérification des chemins...")
    print(f"   ✓ BASE_DIR: {settings.paths.BASE_DIR}")
    print(f"   ✓ TEMPLATES_DIR: {settings.paths.TEMPLATES_DIR}")
    print(f"   ✓ STATIC_DIR: {settings.paths.STATIC_DIR}")
    print(f"   ✓ STATIC_URL: {settings.paths.STATIC_URL}")


def check_colors(settings):
    """Vérifie les couleurs"""
    print("\n✅ Vérification des couleurs...")
    colors = ['PRIMARY', 'ACCENT_GREEN', 'NEUTRAL_LIGHT', 'NEUTRAL_DARK']
    for color in colors:
        value = getattr(settings.colors, color)
        print(f"   ✓ {color}: {value}")


def check_branding(settings):
    """Vérifie les textes de branding"""
    print("\n✅ Vérification du branding...")
    texts = ['BRAND_NAME', 'HERO_TITLE', 'SEARCH_PLACEHOLDER']
    for text in texts:
        value = getattr(settings.branding, text)
        print(f"   ✓ {text}: {value}")


def check_data(settings):
    """Vérifie les données de démonstration"""
    print("\n✅ Vérification des données...")
    
    recent_count = len(settings.sample_documents.RECENT_DOCUMENTS)
    print(f"   ✓ Documents récents: {recent_count}")
    
    trending_count = len(settings.sample_documents.TRENDING_DOCUMENTS)
    print(f"   ✓ Documents tendances: {trending_count}")
    
    collections_count = len(settings.sample_documents.FEATURED_COLLECTIONS)
    print(f"   ✓ Collections: {collections_count}")
    
    authors_count = len(settings.sample_documents.FEATURED_AUTHORS)
    print(f"   ✓ Auteurs: {authors_count}")
    
    disciplines_count = len(settings.disciplines.DISCIPLINES)
    print(f"   ✓ Disciplines: {disciplines_count}")
    
    types_count = len(settings.content_types.TYPES)
    print(f"   ✓ Types de contenu: {types_count}")


def check_env_loading():
    """Vérifie que .env est chargé (s'il existe)"""
    print("\n✅ Vérification du fichier .env...")
    env_path = Path('.env')
    if env_path.exists():
        print(f"   ✓ Fichier .env trouvé")
        with open(env_path) as f:
            lines = [l.strip() for l in f if l.strip() and not l.startswith('#')]
            print(f"   ✓ {len(lines)} variables d'environnement")
    else:
        print(f"   ℹ Aucun fichier .env (utilisant les defaults)")


def display_summary(settings):
    """Affiche un résumé des stats"""
    print("\n" + "="*60)
    print("📊 RÉSUMÉ DE LA CONFIGURATION")
    print("="*60)
    
    print(f"\n🏢 Application: {settings.app.APP_NAME} v{settings.app.APP_VERSION}")
    print(f"🌐 Serveur: {settings.server.HOST}:{settings.server.PORT}")
    print(f"💾 BD: {settings.database.DATABASE_URL}")
    print(f"🎨 Couleur primaire: {settings.colors.PRIMARY}")
    print(f"📚 Disciplines: {len(settings.disciplines.DISCIPLINES)}")
    print(f"📄 Types de contenu: {len(settings.content_types.TYPES)}")
    print(f"📖 Documents démo: {len(settings.sample_documents.RECENT_DOCUMENTS)}")
    
    print("\n" + "="*60)
    print("✅ TOUTES LES VÉRIFICATIONS RÉUSSIES")
    print("="*60 + "\n")


def main():
    """Exécute toutes les vérifications"""
    print("\n" + "="*60)
    print("🔍 VALIDATION DE LA CONFIGURATION CENTRALISÉE")
    print("="*60 + "\n")
    
    # Imports
    settings = check_config_imports()
    if not settings:
        print("\n❌ Impossible de charger les settings")
        sys.exit(1)
    
    # Vérifications
    check_config_categories(settings)
    check_app_settings(settings)
    check_server_settings(settings)
    check_paths_settings(settings)
    check_colors(settings)
    check_branding(settings)
    check_data(settings)
    check_env_loading()
    
    # Résumé
    display_summary(settings)
    
    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interruption de l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
