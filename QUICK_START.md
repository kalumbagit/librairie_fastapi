# 🚀 Démarrage Rapide

Guide ultra-rapide pour comprendre et utiliser les améliorations.

---

## 📦 Ce qui a été fait

### ✨ Nouveaux Fichiers

```
app/core/
├── constants.py         # Constantes globales (durées, messages, etc.)
├── exceptions.py        # Exceptions personnalisées (InvalidCredentialsException, etc.)
└── logging_config.py    # Configuration des logs

app/services/
└── email_service.py     # Service d'envoi d'emails (templates HTML)

Documentation/
├── REFACTORING_SUMMARY.md   # Résumé complet des améliorations
├── MIGRATION_GUIDE.md       # Guide de migration
├── EXAMPLES.md              # Exemples d'utilisation
└── TESTING_CHECKLIST.md     # Checklist de tests
```

### ✅ Fichiers Améliorés

```
app/repositories/
├── user_repository.py       # Documentation + logging
└── session_repository.py    # Documentation + logging

app/services/
└── auth_service.py          # Exceptions personnalisées + logging
```

---

## 🎯 Concepts Clés

### 1. **Exceptions Personnalisées**

**Avant :**
```python
raise HTTPException(status_code=401, detail="Identifiants invalides")
```

**Après :**
```python
raise InvalidCredentialsException()
```

**Avantages :**
- ✅ Code plus lisible
- ✅ Gestion centralisée des codes HTTP
- ✅ Messages d'erreur cohérents
- ✅ Facilite les tests

---

### 2. **Logging Structuré**

**Avant :**
```python
print("Utilisateur connecté")
```

**Après :**
```python
logger.info(f"Connexion réussie: user_id={user.id}, session={session_id}")
```

**Avantages :**
- ✅ Traçabilité complète
- ✅ Niveaux de log appropriés (debug, info, warning, error)
- ✅ Contexte enrichi (user_id, IP, etc.)
- ✅ Facilite le debugging en production

---

### 3. **Documentation Complète**

**Avant :**
```python
def get_by_email(self, email: str):
    return self.db.query(User).filter(User.email == email.lower()).first()
```

**Après :**
```python
def get_by_email(self, email: str) -> Optional[User]:
    """
    Récupère un utilisateur par son adresse email.
    
    La recherche est insensible à la casse (normalisation en minuscules).
    
    Args:
        email: Adresse email de l'utilisateur
    
    Returns:
        Utilisateur trouvé ou None si inexistant
    """
    normalized_email = email.lower().strip()
    logger.debug(f"Recherche utilisateur par email: {normalized_email}")
    return self.db.query(User).filter(User.email == normalized_email).first()
```

**Avantages :**
- ✅ Compréhension immédiate du code
- ✅ Autocomplétion IDE améliorée
- ✅ Documentation vivante
- ✅ Facilite l'onboarding

---

### 4. **Séparation des Responsabilités**

**Avant :** Tout dans `auth_service.py`
```python
# Envoi d'email directement dans le service
with smtplib.SMTP("smtp.gmail.com", 587) as server:
    server.starttls()
    server.login(user, password)
    server.send_message(msg)
```

**Après :** Service dédié `email_service.py`
```python
# Dans auth_service.py
self.email_service.send_verification_email(user, token)

# Dans email_service.py
class EmailService:
    def send_verification_email(self, user: User, token: str) -> None:
        """Envoie un email de vérification avec template HTML."""
        # ... logique d'envoi
```

**Avantages :**
- ✅ Code plus maintenable
- ✅ Réutilisable dans toute l'application
- ✅ Facilite les tests (mock du service)
- ✅ Respect du principe SRP (Single Responsibility)

---

## 🔥 Utilisation Immédiate

### 1. **Lever une Exception**

```python
from app.core.exceptions import InvalidCredentialsException

# Dans votre code
if not user or not verify_password(password, user.hashed_password):
    raise InvalidCredentialsException()
```

---

### 2. **Logger une Information**

```python
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# Dans votre code
logger.info(f"Utilisateur créé: ID={user.id}")
logger.warning(f"Tentative de connexion échouée: {identifier}")
logger.error(f"Erreur lors de l'envoi d'email: {e}")
```

---

### 3. **Utiliser une Constante**

```python
from app.core.constants import SessionConstants

# Dans votre code
ttl = SessionConstants.DEFAULT_TTL_SECONDS
cookie_name = SessionConstants.COOKIE_NAME
```

---

### 4. **Envoyer un Email**

```python
from app.services.email_service import EmailService

email_service = EmailService()

# Envoi d'un email de vérification
email_service.send_verification_email(user, token)

# Envoi d'un email de bienvenue
email_service.send_welcome_email(user)
```

---

## 📚 Où Trouver Quoi ?

### Vous voulez...

#### **Comprendre les améliorations ?**
→ Lire `REFACTORING_SUMMARY.md`

#### **Migrer votre code existant ?**
→ Suivre `MIGRATION_GUIDE.md`

#### **Voir des exemples concrets ?**
→ Consulter `EXAMPLES.md`

#### **Tester l'application ?**
→ Utiliser `TESTING_CHECKLIST.md`

#### **Ajouter une nouvelle exception ?**
→ Éditer `app/core/exceptions.py`

#### **Ajouter une constante ?**
→ Éditer `app/core/constants.py`

#### **Modifier les logs ?**
→ Éditer `app/core/logging_config.py`

#### **Ajouter un type d'email ?**
→ Éditer `app/services/email_service.py`

---

## ⚡ Commandes Essentielles

### Lancer l'Application
```bash
# Mode développement
fastapi dev main.py

# Mode production
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Initialiser la Base de Données
```bash
python -m app.infrastructure.init_db
```

### Vérifier les Logs
```bash
# Logs en temps réel
tail -f logs/app.log

# Filtrer les erreurs
grep "ERROR" logs/app.log
```

### Tester
```bash
# Tests unitaires
pytest tests/unit/

# Tests avec couverture
pytest --cov=app tests/
```

---

## 🎓 Bonnes Pratiques à Suivre

### 1. **Toujours Logger les Opérations Importantes**
```python
logger.info("Opération démarrée")
# ... code
logger.info("Opération terminée avec succès")
```

### 2. **Utiliser les Exceptions Personnalisées**
```python
# ❌ Mauvais
raise HTTPException(status_code=404, detail="Not found")

# ✅ Bon
raise UserNotFoundException(user_id=123)
```

### 3. **Documenter Toutes les Fonctions**
```python
def my_function(param: str) -> ReturnType:
    """
    Description courte.
    
    Args:
        param: Description du paramètre
    
    Returns:
        Description du retour
    """
```

### 4. **Utiliser les Constantes**
```python
# ❌ Mauvais
ttl = 3600

# ✅ Bon
ttl = SessionConstants.DEFAULT_TTL_SECONDS
```

### 5. **Séparer les Responsabilités**
```python
# ❌ Mauvais : Tout dans un seul service
class AuthService:
    def send_email(self):
        # ... logique SMTP

# ✅ Bon : Service dédié
class EmailService:
    def send_email(self):
        # ... logique SMTP
```

---

## 🐛 Résolution Rapide de Problèmes

### Problème : ImportError

**Solution :**
```python
# Vérifier que le fichier existe
ls app/core/exceptions.py

# Vérifier l'import
from app.core.exceptions import InvalidCredentialsException
```

---

### Problème : Logs n'apparaissent pas

**Solution :**
```python
# Dans main.py, ajouter au début
from app.core.logging_config import setup_logging
setup_logging()
```

---

### Problème : Emails ne sont pas envoyés

**Solution :**
```bash
# Vérifier le fichier .env
cat .env | grep GMAIL

# Doit contenir :
GMAIL_USER=votre.email@gmail.com
GMAIL_APP_PASSWORD=votre_app_password
```

---

## 📊 Checklist Rapide

### Avant de Commencer
- [ ] Lire ce fichier (QUICK_START.md)
- [ ] Lire REFACTORING_SUMMARY.md
- [ ] Vérifier que l'application fonctionne

### Pour Migrer
- [ ] Suivre MIGRATION_GUIDE.md
- [ ] Remplacer les HTTPException
- [ ] Ajouter du logging
- [ ] Tester les fonctionnalités

### Pour Développer
- [ ] Utiliser les exceptions personnalisées
- [ ] Logger les opérations importantes
- [ ] Documenter les fonctions
- [ ] Utiliser les constantes
- [ ] Écrire des tests

---

## 🎯 Prochaines Actions

### Immédiat (Aujourd'hui)
1. ✅ Lire ce guide
2. ✅ Tester l'application
3. ✅ Vérifier les logs

### Court Terme (Cette Semaine)
1. Migrer le code existant (suivre MIGRATION_GUIDE.md)
2. Tester toutes les fonctionnalités (suivre TESTING_CHECKLIST.md)
3. Corriger les bugs éventuels

### Moyen Terme (Ce Mois)
1. Implémenter les tests unitaires
2. Ajouter de nouvelles fonctionnalités
3. Améliorer la documentation

---

## 💡 Conseils

### Pour Apprendre
- Lisez les docstrings dans le code
- Consultez les exemples dans EXAMPLES.md
- Expérimentez avec les nouvelles fonctionnalités

### Pour Débugger
- Utilisez les logs (logger.debug, logger.info, etc.)
- Vérifiez les exceptions levées
- Consultez la base de données

### Pour Contribuer
- Suivez les bonnes pratiques
- Documentez votre code
- Écrivez des tests
- Utilisez des commits conventionnels

---

## 📞 Besoin d'Aide ?

1. **Documentation** : Consultez les fichiers `*.md`
2. **Exemples** : Voir `EXAMPLES.md`
3. **Tests** : Voir `TESTING_CHECKLIST.md`
4. **Migration** : Voir `MIGRATION_GUIDE.md`

---

**🎉 Vous êtes prêt à utiliser votre code professionnel !**

**Prochaine étape recommandée :** Lire `REFACTORING_SUMMARY.md` pour comprendre en détail toutes les améliorations.
