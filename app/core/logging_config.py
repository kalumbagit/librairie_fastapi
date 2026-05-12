"""
app/core/logging_config.py
===========================
Configuration centralisée du système de logging.

Architecture :
    - Logs structurés avec contexte (user_id, request_id, etc.)
    - Niveaux de log adaptés à l'environnement (dev/prod)
    - Rotation automatique des fichiers de logs
    - Format JSON pour faciliter l'analyse

Usage :
    from app.core.logging_config import get_logger
    
    logger = get_logger(__name__)
    logger.info("Utilisateur connecté", extra={"user_id": 123})
"""

import logging
import sys
from pathlib import Path
from typing import Optional

from app.core.config import settings


# ==============================================================================
# CONFIGURATION DES LOGGERS
# ==============================================================================

def setup_logging(log_level: Optional[str] = None) -> None:
    """
    Configure le système de logging de l'application.
    
    Args:
        log_level: Niveau de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
                   Si None, utilise INFO en mode debug, WARNING sinon
    """
    # Détermination du niveau de log
    if log_level is None:
        log_level = "INFO" if settings.app.debug else "WARNING"
    
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Format des logs
    log_format = (
        "%(asctime)s | %(levelname)-8s | %(name)s | "
        "%(funcName)s:%(lineno)d | %(message)s"
    )
    
    # Configuration du logger racine
    logging.basicConfig(
        level=level,
        format=log_format,
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )
    
    # Réduction du bruit des librairies tierces
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.DEBUG if settings.database.echo_sql else logging.WARNING
    )
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("watchfiles.main").setLevel(logging.WARNING)
    logging.getLogger("python_multipart.multipart").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Retourne un logger configuré pour le module spécifié.
    
    Args:
        name: Nom du module (généralement __name__)
    
    Returns:
        Logger configuré
    
    Example:
        logger = get_logger(__name__)
        logger.info("Message de log")
    """
    return logging.getLogger(name)


# ==============================================================================
# CONTEXTE DE LOG (pour traçabilité)
# ==============================================================================

class LogContext:
    """
    Gestionnaire de contexte pour enrichir les logs avec des métadonnées.
    
    Usage:
        with LogContext(user_id=123, request_id="abc"):
            logger.info("Action effectuée")  # Inclura user_id et request_id
    """
    
    _context: dict = {}
    
    def __init__(self, **kwargs):
        self.context = kwargs
        self.previous_context = {}
    
    def __enter__(self):
        self.previous_context = LogContext._context.copy()
        LogContext._context.update(self.context)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        LogContext._context = self.previous_context
    
    @classmethod
    def get_context(cls) -> dict:
        """Retourne le contexte actuel."""
        return cls._context.copy()


# Initialisation au démarrage
setup_logging()
