"""
Script pour générer une clé secrète Django sécurisée pour PythonAnywhere

Utilisez cette clé dans la variable d'environnement DJANGO_SECRET_KEY
sur PythonAnywhere.
"""

from django.core.management.utils import get_random_secret_key

# Générer une nouvelle clé secrète
secret_key = get_random_secret_key()

print("=" * 70)
print("NOUVELLE CLÉS SECRÈTE DJANGO")
print("=" * 70)
print(secret_key)
print("=" * 70)
print("\nCopie cette clé dans PythonAnywhere Web App:")
print("Web > Variables d'environnement > DJANGO_SECRET_KEY")
print("=" * 70)
