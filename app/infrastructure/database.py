"""
app/infrastructure/database.py
================================
Configuration SQLAlchemy et session de base de données.
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


# ==============================================================================
# MOTEUR
# ==============================================================================

_url = settings.database.url

# SQLite nécessite check_same_thread=False en développement
# PostgreSQL/MySQL : aucun argument supplémentaire nécessaire
_connect_args = {"check_same_thread": False} if "sqlite" in _url else {}

engine = create_engine(
    _url,
    connect_args=_connect_args,
    echo=settings.database.echo_sql,   # True → affiche les requêtes SQL dans les logs
)

# Active les foreign keys sur SQLite (désactivées par défaut)
if "sqlite" in _url:
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# ==============================================================================
# SESSION
# ==============================================================================

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)

# Classe de base pour tous les modèles SQLAlchemy
Base = declarative_base()


# ==============================================================================
# DÉPENDANCE FASTAPI
# ==============================================================================

def get_db():
    """
    Générateur de session DB — à injecter via Depends(get_db).

    Garantit la fermeture de la session même en cas d'exception.

    Usage dans une route :
        @router.get("/")
        def my_route(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()