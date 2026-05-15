from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),

    # Trading API
    path('api/assets/', views.api_assets, name='api_assets'),
    path('api/trades/', views.api_user_trades, name='api_user_trades'),
    path('api/trade/place/', views.api_place_trade, name='api_place_trade'),
    path('api/trades/resolve/', views.api_resolve_trades, name='api_resolve_trades'),

    # Admin API
    path('api/admin/users/', views.admin_api_users, name='admin_api_users'),
    path('api/admin/deposit/', views.admin_api_deposit, name='admin_api_deposit'),
    path('api/admin/logs/', views.admin_api_logs, name='admin_api_logs'),
    path('api/admin/orders/', views.admin_api_orders, name='admin_api_orders'),
    path('api/admin/asset/add/', views.api_add_asset, name='api_add_asset'),
    path('api/admin/asset/<int:asset_id>/delete/', views.api_delete_asset, name='api_delete_asset'),
    path('api/admin/asset/<int:asset_id>/price/', views.api_update_asset_price, name='api_update_asset_price'),
    path('api/admin/stats/', views.admin_api_stats, name='admin_api_stats'),

    # Deposit requests (client submit + admin manage)
    path('api/deposit-request/', views.api_submit_deposit_request, name='api_submit_deposit_request'),
    path('api/admin/deposit-requests/', views.admin_api_deposit_requests, name='admin_api_deposit_requests'),

    # Notifications
    path('api/notifications/', views.api_notifications, name='api_notifications'),
]
