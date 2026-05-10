"""
Fichier de configuration pour l'application FastAPI
Contient les paramètres centralisés du projet
"""

from pydantic import BaseSettings
from pathlib import Path
import os

class Settings(BaseSettings):
    # Application
    APP_NAME = "Bibliothèque Numérique"
    APP_VERSION = "1.0.0"
    DEBUG = True
    
    # Server
    HOST = "0.0.0.0"
    PORT = 8000
    RELOAD = True
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent.parent
    TEMPLATES_DIR = BASE_DIR / "app" / "presentation" / "templates"
    STATIC_DIR = BASE_DIR / "app" / "presentation" / "web" / "static"
    
    # Database (à ajouter)
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db")
    
    # Security (à ajouter)
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
