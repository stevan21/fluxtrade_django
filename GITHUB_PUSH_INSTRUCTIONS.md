# Instructions pour pousser sur GitHub

## Étape 1: Créer un repository sur GitHub

1. Aller sur https://github.com/new
2. Remplir:
   - **Repository name**: `fuxtrade_django`
   - **Description**: FuxTrade Django - Trading Platform
   - **Visibility**: Public (ou Private selon votre préférence)
3. Cliquer "Create repository"

## Étape 2: Connecter le repository local

Copier-coller les commandes suivantes dans un terminal PowerShell:

```powershell
cd "c:\Users\USER\Desktop\mes saas\fuxtrade_django"

git branch -M main

git remote add origin https://github.com/yourusername/fuxtrade_django.git

git push -u origin main
```

⚠️ **Remplacer `yourusername` par votre nom d'utilisateur GitHub**

## Étape 3: Vérifier sur GitHub

1. Aller sur https://github.com/yourusername/fuxtrade_django
2. Vérifier que tous les fichiers sont présents

## Commandes Git utiles

```bash
# Vérifier le statut
git status

# Voir l'historique
git log

# Ajouter des fichiers modifiés
git add .

# Créer un nouveau commit
git commit -m "Description des changements"

# Pousser les changements
git push
```

## Configuration SSH (optionnel mais recommandé)

Pour éviter de saisir votre mot de passe à chaque push:

1. Générer une clé SSH: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent

2. Après avoir ajouté la clé, utiliser l'URL SSH au lieu de HTTPS:
```bash
git remote set-url origin git@github.com:yourusername/fuxtrade_django.git
```

## Points importants

✅ `.gitignore` est configuré pour:
- Exclure `venv/`
- Exclure `db.sqlite3`
- Exclure `.env` (variables sensibles)
- Exclure `__pycache__/`
- Exclure `staticfiles/`

❌ Ne pas pousser:
- Mot de passes
- Clés secrètes
- Fichiers sensibles
- Virtualenv local
