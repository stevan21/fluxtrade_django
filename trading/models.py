from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):
    ROLE_CHOICES = [('admin', 'Admin'), ('trader', 'Trader'), ('support', 'Support')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='trader')
    balance_real = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance_demo = models.DecimalField(max_digits=12, decimal_places=2, default=10000)
    phone = models.CharField(max_length=30, blank=True, default='')
    country = models.CharField(max_length=2, blank=True, default='')  # ISO 3166-1 alpha-2

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.role})"


class Asset(models.Model):
    CATEGORY_CHOICES = [
        ('crypto', 'Crypto'),
        ('forex', 'Forex'),
        ('stocks', 'Actions'),
        ('commodities', 'Matières premières'),
    ]
    symbol = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    payout_percent = models.IntegerField(default=85)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='crypto')
    is_active = models.BooleanField(default=True)
    icon_color = models.CharField(max_length=20, default='#26d87c')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.symbol} — {self.name}"


class Trade(models.Model):
    DIRECTION_CHOICES = [('up', 'Hausse'), ('down', 'Baisse')]
    RESULT_CHOICES = [('pending', 'En attente'), ('win', 'Gagné'), ('loss', 'Perdu')]
    ACCOUNT_CHOICES = [('demo', 'Démo'), ('real', 'Réel')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trades')
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)
    direction = models.CharField(max_length=4, choices=DIRECTION_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    account_type = models.CharField(max_length=4, choices=ACCOUNT_CHOICES, default='demo')
    entry_price = models.DecimalField(max_digits=20, decimal_places=8)
    exit_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    expiry_seconds = models.IntegerField(default=60)
    expires_at = models.DateTimeField()
    result = models.CharField(max_length=8, choices=RESULT_CHOICES, default='pending')
    profit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.asset.symbol} {self.direction} {self.amount}$"


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('deposit', 'Dépôt'),
        ('withdrawal', 'Retrait'),
        ('trade_win', 'Gain trade'),
        ('trade_loss', 'Perte trade'),
    ]
    ACCOUNT_CHOICES = [('demo', 'Démo'), ('real', 'Réel')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    type = models.CharField(max_length=12, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    account_type = models.CharField(max_length=4, choices=ACCOUNT_CHOICES, default='demo')
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.type} {self.amount}$"


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=500)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.created_at:%Y-%m-%d %H:%M}] {self.action}"


class DepositRequest(models.Model):
    TYPE_CHOICES = [('deposit', 'Dépôt'), ('withdrawal', 'Retrait')]
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='deposit_requests')
    type = models.CharField(max_length=12, choices=TYPE_CHOICES)
    coin = models.CharField(max_length=20)
    network = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    address = models.CharField(max_length=255)
    memo = models.CharField(max_length=255, blank=True, default='')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_note = models.CharField(max_length=500, blank=True, default='')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.type} {self.coin} ({self.status})"
