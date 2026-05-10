# 🚀 Guide de démarrage rapide - Bibliothèque Numérique

## Prérequis

- Python 3.12+
- UV (gestionnaire de paquets Python)
- Node.js + npm (optionnel, pour Tailwind CLI)

## Installation et lancement

### 1️⃣ Installer les dépendances Python

```bash
cd /home/alumbo/dev/projet_uv_manage/Desktop/bibliotheque

# Installer avec UV
uv sync

# Ou avec pip
pip install fastapi[standard] jinja2 uvicorn
```

### 2️⃣ Installer les dépendances frontend (optionnel)

```bash
# Si vous avez Node.js
npm install

# Générer le CSS Tailwind
npm run tailwind
```

### 3️⃣ Lancer l'application

```bash
# Option 1: Uvicorn direct
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Option 2: Script Python
python main.py
```

### 4️⃣ Accéder à l'application

Ouvrez votre navigateur et allez à:

```
http://localhost:8000
```

## 📁 Structure du projet

```
app/
├── presentation/web/         # Couche de présentation
│   ├── static/              # Fichiers statiques
│   │   ├── css/            # Styles CSS
│   │   ├── js/             # JavaScript
│   │   └── images/         # Images
│   ├── routes.py           # Routes FastAPI
│   └── tailwind.config.js   # Configuration Tailwind
├── domain/                  # Logique métier (à développer)
├── services/                # Services (à développer)
├── repositories/            # Couche données (à développer)
└── core/                    # Configuration centrale
```

## 🎨 Personnaliser le design

### Modifier les couleurs

Éditez `app/presentation/web/static/css/styles.css`:

```css
:root {
  --primary: #0f3a7d; /* Couleur primaire */
  --accent-green: #22c55e; /* Couleur accent */
  /* etc. */
}
```

### Modifier le contenu

Éditez `app/presentation/web/routes.py` et modifiez `SAMPLE_RECENT_DOCUMENTS` et `SAMPLE_TRENDING_DOCUMENTS`.

## 🔧 Fonctionnalités implémentées

✅ Page d'accueil responsive
✅ Barre de recherche
✅ Navigation par catégories
✅ Carrousels de contenus
✅ Cartes documentaires
✅ Footer avec liens
✅ Animations CSS

## 🔲 À faire

- [ ] Intégrer une base de données
- [ ] Système d'authentification
- [ ] Recherche avancée
- [ ] Pages détail documentaires
- [ ] Système de favoris
- [ ] Panier d'achat
- [ ] Profil utilisateur
- [ ] Admin panel

## 📚 Ressources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Jinja2 Templates](https://jinja.palletsprojects.com/)

## 💬 Support

Pour toute question sur la structure, consultez `STRUCTURE_PAGE_ACCUEIL.md`.
