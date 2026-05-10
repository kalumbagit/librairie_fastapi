# Organisation de la Page d'Accueil - Bibliothèque Numérique

## 📁 Structure des fichiers

```
app/
├── presentation/
│   ├── web/
│   │   ├── static/
│   │   │   ├── css/
│   │   │   │   └── styles.css          # Styles personnalisés + Tailwind
│   │   │   ├── js/
│   │   │   │   └── interactions.js     # Logique frontend
│   │   │   └── images/
│   │   ├── components/
│   │   ├── routes.py                   # Routes FastAPI
│   │   ├── tailwind.config.js          # Config Tailwind
│   │   └── __init__.py
│   └── templates/
│       ├── base.html                   # Template de base (header/footer)
│       ├── index.html                  # Page d'accueil principale
│       └── components/
│           ├── navbar.html             # Composant navbar
│           ├── search_bar.html         # Barre de recherche
│           └── document_card.html      # Carte documentaire
└── main.py                             # Entrée FastAPI
```

## 🎨 Design et Composants

### 1. **Header/Navigation** (`navbar.html`)

- Logo + titre plateforme
- Barre de recherche rapide
- Bouton connexion
- Menu hamburger (mobile)

### 2. **Hero Section** (`index.html`)

- **Gradient background** avec texture subtile
- **Titre principal** avec sélecteur de discipline
- **Barre de recherche géante** (élément central)
- **Bouton recherche avancée** (paramètres)
- **Navigation par types de contenus** (pilules)

### 3. **Sections de Contenu**

- **Récemment ajoutés** - Carrousel horizontal
- **Tendances** - Contenus populaires
- **Collections curées** - Grille éditoriale
- **CTA Premium** - Appel à action

### 4. **Carte Documentaire** (`document_card.html`)

- Couverture (image)
- Badge type de ressource
- Bouton signet (favoris)
- Titre
- Description
- Métadonnées (auteur, collection)
- Hover animation

## 🛠️ Technologies

- **Backend**: FastAPI + Jinja2
- **Frontend**: HTML5, TailwindCSS, JavaScript vanilla
- **Styling**: TailwindCSS + CSS personnalisé
- **Animations**: CSS native + JavaScript léger

## 🚀 Points clés de l'UX

✅ **Responsive design** - Mobile, tablet, desktop
✅ **Focus sur recherche** - Élément central de la page
✅ **Hiérarchie visuelle claire** - Recherche > Navigation > Contenu
✅ **Espace blanc abondant** - Design aéré et premium
✅ **Découverte de contenu** - Carrousels et sections curées
✅ **Animations fluides** - Transitions et hover effects
✅ **Performance optimisée** - Chargement rapide

## 📝 Utilisation

### 1. Installer les dépendances

```bash
cd /home/alumbo/dev/projet_uv_manage/Desktop/bibliotheque
uv add "fastapi[standard]" jinja2
```

### 2. Générer CSS Tailwind

```bash
# Installer Node.js si nécessaire
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss -i ./app/presentation/web/static/css/styles.css -o ./app/presentation/web/static/css/output.css --watch
```

### 3. Lancer l'application

```bash
python main.py
# Ou avec uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Accéder à l'application

```
http://localhost:8000/
```

## 🎯 Améliorations futures

- [ ] Intégrer HTMX pour interactions sans page reload
- [ ] Ajouter système de filtres avancés
- [ ] Implémenter carrousel avec touches clavier
- [ ] Ajouter dark mode
- [ ] Optimiser images (lazy loading)
- [ ] Implémenter système de recommandations
- [ ] Ajouter analytics

## 📱 Responsive Breakpoints

- **Mobile**: < 640px
- **Tablet**: 640px - 1024px
- **Desktop**: > 1024px

Tailwind est configuré pour gérer automatiquement les breakpoints.
