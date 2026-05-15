# FuxTrade Django

Application Django pour le trading et la gestion de portefeuille.

## 🚀 Déploiement

### Installation locale

```bash
# Cloner le repository
git clone https://github.com/yourusername/fuxtrade_django.git
cd fuxtrade_django

# Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos paramètres

# Exécuter les migrations
python manage.py migrate

# Créer un superutilisateur
python manage.py createsuperuser

# Lancer le serveur de développement
python manage.py runserver
```

### Déploiement sur PythonAnywhere

Voir le fichier [DEPLOYMENT_PYTHONANYWHERE.md](DEPLOYMENT_PYTHONANYWHERE.md) pour les instructions complètes.

**Points clés:**
- Nom d'utilisateur: `fluxtradee`
- URL: `https://fluxtradee.pythonanywhere.com/`
- Consulter [CHECKLIST_DEPLOYMENT.md](CHECKLIST_DEPLOYMENT.md) pour une checklist

## 📋 Structure du projet

```
fuxtrade_django/
├── fuxtrade_django/       # Configuration Django
├── trading/               # Application principale
├── static/                # Fichiers statiques
├── templates/             # Templates HTML
├── manage.py              # Commandes Django
└── requirements.txt       # Dépendances
```

## 📚 Documentation

- [DEPLOYMENT_PYTHONANYWHERE.md](DEPLOYMENT_PYTHONANYWHERE.md) - Guide de déploiement
- [CHECKLIST_DEPLOYMENT.md](CHECKLIST_DEPLOYMENT.md) - Checklist de déploiement
- [COMMANDS_PYTHONANYWHERE.txt](COMMANDS_PYTHONANYWHERE.txt) - Commandes bash

## 🔐 Sécurité

- `SECRET_KEY` généré et stocké en variables d'environnement
- `DEBUG = False` en production
- `.gitignore` configure pour protéger les fichiers sensibles

## 📦 Dépendances

- Django >= 5.2
- gunicorn >= 21.0
- python-dotenv >= 1.0
- whitenoise >= 6.6

## 📝 Licence

MIT
