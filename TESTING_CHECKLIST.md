# ✅ Checklist de Tests

Ce document liste tous les tests à effectuer pour valider les améliorations.

---

## 🧪 Tests Manuels

### 1. **Inscription**

#### Test 1.1 : Inscription Réussie
- [ ] Accéder à `/inscription`
- [ ] Remplir le formulaire avec des données valides
- [ ] Vérifier la redirection vers la page de confirmation
- [ ] Vérifier la réception de l'email de vérification
- [ ] Vérifier que l'utilisateur est créé en base (is_verified=False)

#### Test 1.2 : Email Déjà Utilisé
- [ ] Tenter de s'inscrire avec un email existant
- [ ] Vérifier l'affichage du message d'erreur approprié
- [ ] Vérifier qu'aucun doublon n'est créé en base

#### Test 1.3 : Username Déjà Pris
- [ ] Tenter de s'inscrire avec un username existant
- [ ] Vérifier l'affichage du message d'erreur approprié

#### Test 1.4 : Validation des Champs
- [ ] Tester avec un email invalide
- [ ] Tester avec un username trop court (< 3 caractères)
- [ ] Tester avec des caractères spéciaux dans le username
- [ ] Vérifier les messages d'erreur de validation

---

### 2. **Vérification d'Email**

#### Test 2.1 : Activation Réussie
- [ ] Cliquer sur le lien dans l'email de vérification
- [ ] Accéder à la page de définition du mot de passe
- [ ] Définir un mot de passe valide
- [ ] Vérifier la connexion automatique
- [ ] Vérifier que is_verified=True en base

#### Test 2.2 : Token Expiré
- [ ] Utiliser un token expiré (> 24h)
- [ ] Vérifier l'affichage du message d'erreur
- [ ] Vérifier qu'aucune modification n'est faite en base

#### Test 2.3 : Token Invalide
- [ ] Utiliser un token modifié/corrompu
- [ ] Vérifier l'affichage du message d'erreur

---

### 3. **Connexion**

#### Test 3.1 : Connexion Réussie (Email)
- [ ] Se connecter avec un email valide
- [ ] Vérifier la redirection vers la page d'accueil
- [ ] Vérifier la présence du cookie de session
- [ ] Vérifier que last_login est mis à jour en base

#### Test 3.2 : Connexion Réussie (Username)
- [ ] Se connecter avec un username valide
- [ ] Vérifier la redirection vers la page d'accueil

#### Test 3.3 : Identifiants Invalides
- [ ] Tenter de se connecter avec un mauvais mot de passe
- [ ] Vérifier l'affichage du message d'erreur
- [ ] Vérifier qu'aucune session n'est créée

#### Test 3.4 : Compte Inactif
- [ ] Désactiver un compte en base (is_active=False)
- [ ] Tenter de se connecter
- [ ] Vérifier l'affichage du message d'erreur approprié

#### Test 3.5 : Email Non Vérifié
- [ ] Créer un compte sans vérifier l'email
- [ ] Tenter de se connecter
- [ ] Vérifier l'affichage du message d'erreur approprié

---

### 4. **Session**

#### Test 4.1 : Session Valide
- [ ] Se connecter
- [ ] Naviguer sur différentes pages
- [ ] Vérifier que la session reste active
- [ ] Vérifier que last_activity est mis à jour

#### Test 4.2 : Session Expirée
- [ ] Se connecter
- [ ] Attendre l'expiration de la session (1h par défaut)
- [ ] Tenter d'accéder à une page protégée
- [ ] Vérifier la redirection vers la page de connexion

#### Test 4.3 : Changement d'IP (Sécurité)
- [ ] Se connecter depuis une IP
- [ ] Copier le cookie de session
- [ ] Utiliser le cookie depuis une autre IP
- [ ] Vérifier que l'accès est refusé
- [ ] Vérifier que la session est révoquée

#### Test 4.4 : Changement de User-Agent (Sécurité)
- [ ] Se connecter avec un navigateur
- [ ] Copier le cookie de session
- [ ] Utiliser le cookie avec un autre User-Agent
- [ ] Vérifier que l'accès est refusé

---

### 5. **Déconnexion**

#### Test 5.1 : Déconnexion Simple
- [ ] Se connecter
- [ ] Cliquer sur "Déconnexion"
- [ ] Vérifier la redirection vers la page d'accueil
- [ ] Vérifier que le cookie est supprimé
- [ ] Vérifier que la session est révoquée en base

#### Test 5.2 : Déconnexion de Tous les Appareils
- [ ] Se connecter depuis plusieurs navigateurs
- [ ] Révoquer toutes les sessions
- [ ] Vérifier que toutes les sessions sont invalidées
- [ ] Vérifier qu'on peut se reconnecter

---

### 6. **Emails**

#### Test 6.1 : Email de Vérification
- [ ] S'inscrire
- [ ] Vérifier la réception de l'email
- [ ] Vérifier le contenu HTML
- [ ] Vérifier que le lien fonctionne
- [ ] Vérifier l'expiration (24h)

#### Test 6.2 : Configuration SMTP Invalide
- [ ] Configurer des identifiants SMTP invalides
- [ ] Tenter de s'inscrire
- [ ] Vérifier l'affichage du message d'erreur
- [ ] Vérifier que l'utilisateur n'est pas créé

---

### 7. **Logging**

#### Test 7.1 : Logs de Connexion
- [ ] Se connecter
- [ ] Vérifier les logs dans la console
- [ ] Vérifier la présence de :
  - Tentative de connexion
  - Connexion réussie
  - user_id et session_id

#### Test 7.2 : Logs d'Erreur
- [ ] Provoquer une erreur (ex: identifiants invalides)
- [ ] Vérifier les logs d'erreur
- [ ] Vérifier la présence du contexte (identifier, IP)

#### Test 7.3 : Logs de Sécurité
- [ ] Tenter un vol de session (changement IP)
- [ ] Vérifier les logs de sécurité
- [ ] Vérifier la présence des détails (IP source, IP cible)

---

## 🤖 Tests Automatisés (À Implémenter)

### 1. **Tests Unitaires**

```python
# tests/services/test_auth_service.py

def test_register_new_user(db_session):
    """Vérifie l'inscription d'un nouvel utilisateur."""
    pass

def test_register_duplicate_email(db_session):
    """Vérifie qu'on ne peut pas créer deux comptes avec le même email."""
    pass

def test_login_valid_credentials(db_session):
    """Vérifie la connexion avec des identifiants valides."""
    pass

def test_login_invalid_credentials(db_session):
    """Vérifie le rejet des identifiants invalides."""
    pass

def test_session_validation(db_session):
    """Vérifie la validation d'une session."""
    pass

def test_session_expiration(db_session):
    """Vérifie l'expiration d'une session."""
    pass
```

---

### 2. **Tests d'Intégration**

```python
# tests/integration/test_auth_flow.py

def test_complete_registration_flow(client, db_session):
    """Teste le flux complet d'inscription."""
    # 1. Inscription
    response = client.post("/inscription", data={...})
    assert response.status_code == 303
    
    # 2. Vérification email
    # ...
    
    # 3. Connexion
    # ...

def test_complete_login_flow(client, db_session):
    """Teste le flux complet de connexion."""
    pass
```

---

### 3. **Tests de Sécurité**

```python
# tests/security/test_session_security.py

def test_session_hijacking_prevention(client, db_session):
    """Vérifie la protection contre le vol de session."""
    pass

def test_csrf_protection(client, db_session):
    """Vérifie la protection CSRF."""
    pass

def test_xss_protection(client, db_session):
    """Vérifie la protection XSS."""
    pass
```

---

## 📊 Tests de Performance

### 1. **Charge de Connexion**
- [ ] Simuler 100 connexions simultanées
- [ ] Vérifier le temps de réponse moyen
- [ ] Vérifier l'absence d'erreurs

### 2. **Charge de Création de Sessions**
- [ ] Créer 1000 sessions
- [ ] Vérifier les performances de la base de données
- [ ] Vérifier l'absence de fuites mémoire

### 3. **Nettoyage des Sessions Expirées**
- [ ] Créer 10000 sessions expirées
- [ ] Exécuter le nettoyage
- [ ] Vérifier le temps d'exécution
- [ ] Vérifier que toutes les sessions sont supprimées

---

## 🔍 Tests de Régression

### 1. **Fonctionnalités Existantes**
- [ ] Vérifier que toutes les pages existantes fonctionnent
- [ ] Vérifier que les routes API existantes fonctionnent
- [ ] Vérifier que les templates s'affichent correctement

### 2. **Compatibilité**
- [ ] Tester sur Chrome
- [ ] Tester sur Firefox
- [ ] Tester sur Safari
- [ ] Tester sur mobile

---

## 🐛 Tests de Cas Limites

### 1. **Données Invalides**
- [ ] Email avec caractères spéciaux
- [ ] Username avec espaces
- [ ] Mot de passe vide
- [ ] Champs manquants

### 2. **Concurrence**
- [ ] Deux inscriptions simultanées avec le même email
- [ ] Deux connexions simultanées
- [ ] Révocation de session pendant utilisation

### 3. **Limites**
- [ ] Email très long (> 255 caractères)
- [ ] Username très long (> 100 caractères)
- [ ] Mot de passe très long (> 128 caractères)

---

## 📝 Rapport de Tests

### Template de Rapport

```markdown
# Rapport de Tests - [Date]

## Résumé
- Tests réussis : X/Y
- Tests échoués : Z
- Couverture de code : XX%

## Tests Réussis
- ✅ Inscription avec données valides
- ✅ Connexion avec email
- ✅ Connexion avec username
- ...

## Tests Échoués
- ❌ Test X : [Description de l'erreur]
  - Cause : [Cause identifiée]
  - Solution : [Solution proposée]

## Bugs Identifiés
1. [Bug 1] : [Description]
   - Sévérité : Critique/Majeure/Mineure
   - Statut : Ouvert/En cours/Résolu

## Recommandations
- [Recommandation 1]
- [Recommandation 2]
```

---

## 🎯 Critères de Validation

### Critères Obligatoires
- [ ] Tous les tests manuels passent
- [ ] Aucune régression sur les fonctionnalités existantes
- [ ] Les logs sont présents et informatifs
- [ ] Les erreurs sont gérées proprement
- [ ] La sécurité est renforcée (IP/UA tracking)

### Critères Optionnels
- [ ] Tests unitaires implémentés (couverture > 80%)
- [ ] Tests d'intégration implémentés
- [ ] Tests de performance satisfaisants
- [ ] Documentation à jour

---

## 🚀 Commandes Utiles

### Lancer les Tests
```bash
# Tests unitaires
pytest tests/unit/

# Tests d'intégration
pytest tests/integration/

# Tests avec couverture
pytest --cov=app tests/

# Tests spécifiques
pytest tests/services/test_auth_service.py::test_register_new_user
```

### Vérifier les Logs
```bash
# Logs en temps réel
tail -f logs/app.log

# Filtrer les erreurs
grep "ERROR" logs/app.log

# Filtrer par user_id
grep "user_id=123" logs/app.log
```

### Vérifier la Base de Données
```bash
# SQLite
sqlite3 bibliotheque.db "SELECT * FROM users;"
sqlite3 bibliotheque.db "SELECT * FROM user_sessions WHERE is_revoked=0;"

# Compter les sessions actives
sqlite3 bibliotheque.db "SELECT COUNT(*) FROM user_sessions WHERE is_revoked=0 AND expires_at > datetime('now');"
```

---

**✅ Bonne chance pour les tests !**
