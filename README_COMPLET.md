# 📚 Bibliothèque Numérique - Documentation complète

## Vue d'ensemble

Plateforme documentaire premium construite avec **FastAPI**, **Jinja2**, et **TailwindCSS**. Une page d'accueil responsive et élégante pour explorer des ressources académiques.

## 🏗️ Architecture globale

```
Bibliothèque Numérique/
│
├── 📦 app/                          # Code application
│   ├── presentation/                # Couche présentation
│   │   ├── web/                    # Logique web
│   │   │   ├── static/
│   │   │   │   ├── css/            # Styles Tailwind + personnalisés
│   │   │   │   ├── js/             # Interactions frontend
│   │   │   │   └── images/         # Assets images
│   │   │   ├── routes.py           # Définition des routes
│   │   │   ├── tailwind.config.js  # Config Tailwind
│   │   │   └── __init__.py
│   │   ├── api/                    # À venir: API REST
│   │   ├── templates/
│   │   │   ├── base.html           # Template de base
│   │   │   ├── index.html          # Page d'accueil
│   │   │   ├── components/
│   │   │   │   ├── navbar.html
│   │   │   │   ├── search_bar.html
│   │   │   │   └── document_card.html
│   │   │   └── sections_supplementaires.html
│   │   └── __init__.py
│   │
│   ├── domain/                      # Logique métier (structure prête)
│   │   ├── users/
│   │   ├── subscriptions/
│   │   ├── content/
│   │   ├── auth/
│   │   └── permissions/
│   │
│   ├── services/                    # Services métier (structure prête)
│   ├── repositories/                # Couche données (structure prête)
│   ├── infrastructure/              # Infrastructure (structure prête)
│   ├── security/                    # Sécurité (structure prête)
│   ├── core/
│   │   ├── config.py               # Configuration
│   │   └── __init__.py
│   │
│   └── __init__.py
│
├── 📄 main.py                       # Point d'entrée FastAPI
├── 📦 pyproject.toml                # Dépendances Python
├── 📦 package.json                  # Dépendances Node.js
├── 📄 postcss.config.js             # Config PostCSS
├── 📚 STRUCTURE_PAGE_ACCUEIL.md      # Doc structure UI
├── 🚀 DEMARRAGE_RAPIDE.md           # Guide démarrage
└── 📖 README.md                     # Ce fichier
```

## 🎯 Pages et sections

### 1. Page d'accueil (`/`)

- **Hero Section**: Recherche centralisée, sélecteur de discipline
- **Navigation**: Pilules de catégories (Revues, Ouvrages, etc.)
- **Récemment ajoutés**: Carrousel horizontal
- **Tendances**: Contenus populaires
- **Collections curées**: Sélections éditoriales
- **Auteurs en vedette**: Showcase des contributeurs
- **Partenaires**: Logos d'institutions
- **CTA Premium**: Appel à action abonnement

### 2. Routes disponibles

```
GET  /              → Page d'accueil
GET  /search        → Résultats de recherche
GET  /advanced-search → Recherche avancée
GET  /health        → Vérification santé API
```

## 💅 Design et styles

### Palette de couleurs

```css
--primary: #0f3a7d /* Bleu profond */ --primary-light: #1a4fa3 /* Bleu clair */
  --accent-green: #22c55e /* Vert accent */ --accent-green-light: #4ade80
  --neutral-light: #f8f9fa --neutral-dark: #1f2937;
```

### Responsive design

- **Mobile**: < 640px
- **Tablet**: 640px - 1024px
- **Desktop**: > 1024px

### Composants

- Navbar sticky avec header compact
- Hero section avec background gradient
- Carrousels horizontaux fluides
- Cartes documentaires avec hover effects
- Boutons et CTA stylisés
- Footer multi-colonnes

## 🚀 Démarrage

### Installation

```bash
# 1. Cloner et naviguer
cd /home/alumbo/dev/projet_uv_manage/Desktop/bibliotheque

# 2. Installer dépendances Python
uv sync

# 3. Installer dépendances frontend (optionnel)
npm install

# 4. Générer CSS Tailwind
npm run tailwind
```

### Lancer l'app

```bash
# Terminal 1 - CSS watch
npm run tailwind

# Terminal 2 - Serveur FastAPI
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Accès: `http://localhost:8000`

## 📝 Développement futur

### Phase 1 - Base

- [ ] Base de données (PostgreSQL/SQLite)
- [ ] Authentification utilisateur
- [ ] Système de favoris

### Phase 2 - Fonctionnalités

- [ ] Recherche avancée avec filtres
- [ ] Panier et panier d'achat
- [ ] Profil utilisateur
- [ ] Recommandations personnalisées

### Phase 3 - Admin

- [ ] Panel d'administration
- [ ] Gestion du catalogue
- [ ] Analytics

## 🔧 Stack technique

### Backend

- **FastAPI**: Framework web moderne
- **Jinja2**: Moteur de templates
- **Uvicorn**: Serveur ASGI
- **Python 3.12+**: Langage

### Frontend

- **HTML5**: Structure
- **TailwindCSS**: Framework CSS
- **JavaScript vanilla**: Interactivité légère
- **HTMX** (à ajouter): Interactions dynamiques

### Outils

- **UV**: Gestion paquets Python
- **PostCSS**: Traitement CSS
- **Autoprefixer**: Compatibilité navigateurs

## 📚 Conventions

### Structure fichiers

- Templates: `snake_case.html`
- Python modules: `snake_case.py`
- Classes: `PascalCase`
- Variables: `snake_case`

### Nommage routes

- GET `/resource` → liste
- GET `/resource/{id}` → détail
- POST `/resource` → créer
- PUT `/resource/{id}` → modifier
- DELETE `/resource/{id}` → supprimer

## 🤝 Contribution

Les améliorations sont bienvenues! Consultez les sections "À faire" dans les fichiers de documentation.

## 📖 Ressources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [TailwindCSS Docs](https://tailwindcss.com/docs)
- [Jinja2 Templates](https://jinja.palletsprojects.com/)
- [Python UV](https://docs.astral.sh/uv/)

## 📄 Licence

Projet académique - 2026

---

**Dernière mise à jour**: 10 mai 2026
