"""
app/infrastructure/init_db.py
==============================
Création des tables et données initiales (seed).

Usage :
    # Depuis la racine du projet
    python -m app.infrastructure.init_db
"""

from sqlalchemy.orm import Session

from app.infrastructure.database import Base, SessionLocal, engine


def create_tables() -> None:
    """
    Crée toutes les tables déclarées dans les modèles.

    ⚠️  Importer les modèles AVANT d'appeler cette fonction
        pour que SQLAlchemy les connaisse.
    """
    # Ces imports sont obligatoires — ils enregistrent les modèles dans Base.metadata
    from app.repositories import models  # noqa: F401

    print("📦 Création des tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables créées.")


def seed_roles(db: Session) -> None:
    """Insère les rôles de base s'ils n'existent pas encore."""
    from app.repositories.models import Role

    default_roles = [
        Role(name="user",   description="Utilisateur standard"),
        Role(name="editor", description="Peut publier et éditer des documents"),
        Role(name="admin",  description="Accès complet à l'administration"),
    ]

    for role in default_roles:
        exists = db.query(Role).filter(Role.name == role.name).first()
        if not exists:
            db.add(role)
            print(f"  + Rôle '{role.name}' créé")
        else:
            print(f"  · Rôle '{role.name}' déjà présent")

    db.commit()


def seed_admin(db: Session) -> None:
    """
    Crée un compte administrateur par défaut si aucun admin n'existe.

    ⚠️  Changer le mot de passe immédiatement en production.
    """
    from app.repositories.models import Role, User
    from app.security.security_password import get_password_hash

    admin_email = "admin@bibliotheque.local"
    existing = db.query(User).filter(User.email == admin_email).first()

    if existing:
        print(f"  · Admin '{admin_email}' déjà présent")
        return

    admin_role = db.query(Role).filter(Role.name == "admin").first()

    admin = User(
        email=admin_email,
        username="admin",
        full_name="Administrateur",
        hashed_password=get_password_hash("Admin1234!"),  # ← à changer
        is_active=True,
        is_verified=True,
    )
    if admin_role:
        admin.roles.append(admin_role)

    db.add(admin)
    db.commit()
    print(f"  + Admin créé : {admin_email} / Admin1234!")
    print("  ⚠️  Changez ce mot de passe immédiatement !")


def init_db() -> None:
    """Point d'entrée principal — crée les tables puis seed les données."""
    create_tables()

    db = SessionLocal()
    try:
        print("\n🌱 Seed des données initiales...")
        seed_roles(db)
        seed_admin(db)
        print("\n🎉 Base de données prête.")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()