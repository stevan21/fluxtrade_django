# Déploiement sur PythonAnywhere

## Étapes de déploiement

### 1. Préparation de votre compte PythonAnywhere
- Créer un compte sur https://www.pythonanywhere.com/
- Noter votre nom d'utilisateur

### 2. Upload du code
- Via Git (recommandé) ou téléchargement direct
- Placer le code dans `/home/fluxtradee/` 

### 3. Configuration dans PythonAnywhere Web App

#### Créer une nouvelle Web App
1. Aller à "Web" > "Add a new web app"
2. Choisir "Manual configuration"
3. Sélectionner Python 3.11+ (minimum)

#### Configuration du WSGI
1. Editer le fichier WSGI (fourni par PythonAnywhere)
2. Remplacer le contenu par :

```python
import os
import sys

path = '/home/fluxtradee/fuxtrade_django'
if path not in sys.path:
    sys.path.append(path)

os.chdir(path)
os.environ['DJANGO_SETTINGS_MODULE'] = 'fuxtrade_django.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 4. Configuration du Virtualenv
1. Bash console sur PythonAnywhere :
```bash
cd ~/fuxtrade_django
mkvirtualenv --python=/usr/bin/python3.11 fuxtrade
pip install -r requirements.txt
```

2. Dans la configuration Web, renseigner le chemin du virtualenv :
   - `/home/fluxtradee/.virtualenvs/fuxtrade`

### 5. Variables d'environnement
1. Aller à "Web" > "Onglet Web" > "Web app" > "Onglet Variables d'environnement"
2. Ajouter :
   - `DJANGO_SECRET_KEY` : Générer une nouvelle clé sécurisée
   - `DJANGO_DEBUG` : `False`
   - `DJANGO_ALLOWED_HOSTS` : `fluxtradee.pythonanywhere.com`

**Pour générer une SECRET_KEY :**
```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

### 6. Base de données
Depuis la bash console PythonAnywhere :
```bash
cd ~/fuxtrade_django
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

### 7. Restart la Web App
1. Retourner à "Web" 
2. Cliquer le bouton "Reload" vert

### 8. Configuration des fichiers statiques
Dans la section "Web app" > "Static files":
- Ajouter URL : `/static/`
- Répertoire : `/home/fluxtradee/fuxtrade_django/staticfiles`

## Dépannage

### Import error : No module named 'fuxtrade_django'
- Vérifier le chemin dans le WSGI config
- S'assurer que le virtualenv est activé

### CSS/JS non chargés
- Vérifier que `collectstatic` a été exécuté
- Reload la Web App

### DEBUG = True en production
- Vérifier la variable `DJANGO_DEBUG` en env
- Reload l'application

## Points importants
- Ne jamais commiter la base SQLite (`db.sqlite3`) en production
- Sauvegarder régulièrement votre base (backup depuis la console)
- Utiliser une base de données externalisée (MySQL, PostgreSQL) pour la production
