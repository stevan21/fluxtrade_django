from django.contrib import admin
from .models import UserProfile, Asset, Trade, Transaction, ActivityLog

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'balance_real', 'balance_demo')
    list_filter = ('role',)

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('symbol', 'name', 'price', 'payout_percent', 'category', 'is_active')
    list_filter = ('category', 'is_active')

@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    list_display = ('user', 'asset', 'direction', 'amount', 'account_type', 'result', 'profit', 'created_at')
    list_filter = ('result', 'account_type', 'direction')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'amount', 'account_type', 'created_at')

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'action')
