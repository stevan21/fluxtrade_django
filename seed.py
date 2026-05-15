"""
Script de données initiales pour FluxTrade Django.
Exécuter avec: python manage.py shell < seed.py
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fuxtrade_django.settings')
django.setup()

from django.contrib.auth.models import User
from trading.models import UserProfile, Asset, ActivityLog
from decimal import Decimal

# ── Assets ─────────────────────────────────────────────────────────────────
assets_data = [
    {'symbol': 'BTC', 'name': 'Bitcoin', 'price': 67450.00, 'payout_percent': 87, 'category': 'crypto', 'icon_color': '#f7931a'},
    {'symbol': 'ETH', 'name': 'Ethereum', 'price': 3520.50, 'payout_percent': 85, 'category': 'crypto', 'icon_color': '#627eea'},
    {'symbol': 'SOL', 'name': 'Solana', 'price': 178.30, 'payout_percent': 83, 'category': 'crypto', 'icon_color': '#9945ff'},
    {'symbol': 'BNB', 'name': 'Binance Coin', 'price': 595.20, 'payout_percent': 82, 'category': 'crypto', 'icon_color': '#f3ba2f'},
    {'symbol': 'XRP', 'name': 'Ripple', 'price': 0.6120, 'payout_percent': 80, 'category': 'crypto', 'icon_color': '#0085c0'},
    {'symbol': 'EURUSD', 'name': 'Euro / Dollar', 'price': 1.0842, 'payout_percent': 82, 'category': 'forex', 'icon_color': '#3b8bff'},
    {'symbol': 'GBPUSD', 'name': 'Livre / Dollar', 'price': 1.2645, 'payout_percent': 80, 'category': 'forex', 'icon_color': '#26d87c'},
    {'symbol': 'USDJPY', 'name': 'Dollar / Yen', 'price': 149.85, 'payout_percent': 80, 'category': 'forex', 'icon_color': '#ff4757'},
    {'symbol': 'GOLD', 'name': 'Or', 'price': 2342.10, 'payout_percent': 78, 'category': 'commodities', 'icon_color': '#f5c842'},
    {'symbol': 'OIL', 'name': 'Pétrole Brut', 'price': 78.45, 'payout_percent': 75, 'category': 'commodities', 'icon_color': '#8b90a7'},
    {'symbol': 'AAPL', 'name': 'Apple Inc.', 'price': 189.30, 'payout_percent': 75, 'category': 'stocks', 'icon_color': '#a2aaad'},
    {'symbol': 'TSLA', 'name': 'Tesla Inc.', 'price': 242.80, 'payout_percent': 77, 'category': 'stocks', 'icon_color': '#e31937'},
]

for a in assets_data:
    obj, created = Asset.objects.get_or_create(symbol=a['symbol'], defaults=a)
    if created:
        print(f"  Actif créé: {a['symbol']}")
    else:
        print(f"  Actif existant: {a['symbol']}")

# ── Admin user ──────────────────────────────────────────────────────────────
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser(
        username='admin',
        email='admin@fluxtrade.com',
        password='admin123',
        first_name='Admin',
        last_name='FluxTrade',
    )
    UserProfile.objects.create(user=admin, role='admin', balance_real=Decimal('100000'), balance_demo=Decimal('100000'))
    ActivityLog.objects.create(user=admin, action="Compte admin créé via seed")
    print("  Admin créé: admin@fluxtrade.com / admin123")
else:
    print("  Admin déjà existant")

# ── Demo trader ──────────────────────────────────────────────────────────────
if not User.objects.filter(username='trader1').exists():
    trader = User.objects.create_user(
        username='trader1',
        email='trader@fluxtrade.com',
        password='trader123',
        first_name='Jean',
        last_name='Dupont',
    )
    UserProfile.objects.create(user=trader, role='trader', balance_real=Decimal('5000'), balance_demo=Decimal('10000'))
    ActivityLog.objects.create(user=trader, action="Compte trader créé via seed")
    print("  Trader créé: trader@fluxtrade.com / trader123")
else:
    print("  Trader déjà existant")

print("\n✅ Données initiales chargées avec succès !")
print("\nComptes disponibles:")
print("  Admin  : admin@fluxtrade.com   / admin123")
print("  Trader : trader@fluxtrade.com  / trader123")
