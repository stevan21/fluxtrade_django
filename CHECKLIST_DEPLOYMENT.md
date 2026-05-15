# Checklist de Déploiement FuxTrade sur PythonAnywhere

## ✅ Configuration locale (FAIT)
- [x] Django configuré pour la production
- [x] requirements.txt à jour
- [x] .gitignore créé
- [x] .env.example prêt

## ⬜ Sur PythonAnywhere

### Étape 1: Upload du code
- [ ] Télécharger le code sur `/home/fluxtradee/fuxtrade_django`
- [ ] Vérifier que tous les fichiers sont présents

### Étape 2: Web App
- [ ] Créer une nouvelle Web App
  - [ ] Choisir "Manual configuration"
  - [ ] Python 3.11+
- [ ] Copier le contenu de `wsgi_pythonanywhere.py` dans le WSGI config

### Étape 3: Virtualenv
- [ ] Ouvrir Bash console
- [ ] Exécuter: `cd ~/fuxtrade_django`
- [ ] Exécuter les commandes de `COMMANDS_PYTHONANYWHERE.txt`
  - [ ] `mkvirtualenv --python=/usr/bin/python3.11 fuxtrade`
  - [ ] `pip install -r requirements.txt`
  - [ ] `python manage.py migrate`
  - [ ] `python manage.py createsuperuser`
  - [ ] `python manage.py collectstatic --noinput`

### Étape 4: Configuration Web App
- [ ] Aller à "Web" et éditer la Web App
- [ ] Virtualenv path: `/home/fluxtradee/.virtualenvs/fuxtrade`
- [ ] Source code: `/home/fluxtradee/fuxtrade_django`
- [ ] Working directory: `/home/fluxtradee/fuxtrade_django`

### Étape 5: Variables d'environnement
- [ ] Ajouter `DJANGO_SECRET_KEY` (voir DEPLOYMENT_PYTHONANYWHERE.md)
- [ ] Ajouter `DJANGO_DEBUG` = `False`
- [ ] Ajouter `DJANGO_ALLOWED_HOSTS` = `fluxtradee.pythonanywhere.com`

### Étape 6: Fichiers statiques
- [ ] Ajouter mapping: `/static/` → `/home/fluxtradee/fuxtrade_django/staticfiles`

### Étape 7: Reload
- [ ] Cliquer le bouton "Reload" vert dans l'onglet "Web"

## 🎉 Vérification
- [ ] Accéder à https://fluxtradee.pythonanywhere.com/
- [ ] Vérifier que la page se charge
- [ ] Tester la connexion admin (https://fluxtradee.pythonanywhere.com/admin)

## 📝 Fichiers de référence
- DEPLOYMENT_PYTHONANYWHERE.md - Guide détaillé
- COMMANDS_PYTHONANYWHERE.txt - Commandes à exécuter
- wsgi_pythonanywhere.py - Configuration WSGI
- .env.example - Variables d'environnement
