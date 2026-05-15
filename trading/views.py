import json
import random
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.utils import timezone
from datetime import timedelta
from functools import wraps

from .models import UserProfile, Asset, Trade, Transaction, ActivityLog, DepositRequest
from .forms import LoginForm, SignupForm, DepositForm, AssetForm


# ── Decorators ──────────────────────────────────────────────────────────────

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        try:
            if request.user.profile.role != 'admin':
                return redirect('dashboard')
        except UserProfile.DoesNotExist:
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Public views ─────────────────────────────────────────────────────────────

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'trading/home.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    error = None
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email'].lower()
        password = form.cleaned_data['password']
        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None
        if user:
            login(request, user)
            ActivityLog.objects.create(user=user, action=f"Connexion de {user.email}")
            try:
                if user.profile.role == 'admin':
                    return redirect('admin_panel')
            except UserProfile.DoesNotExist:
                pass
            return redirect('dashboard')
        else:
            error = 'Identifiants invalides.'
    return render(request, 'trading/login.html', {'form': form, 'error': error})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignupForm(request.POST or None)
    error = None
    if request.method == 'POST' and form.is_valid():
        name_parts = form.cleaned_data['name'].split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        email = form.cleaned_data['email'].lower()
        if User.objects.filter(email=email).exists():
            error = 'Un compte avec cet email existe déjà.'
            return render(request, 'trading/signup.html', {'form': form, 'error': error})
        password = form.cleaned_data['password']
        username = email.split('@')[0]
        base = username
        i = 1
        while User.objects.filter(username=username).exists():
            username = f"{base}{i}"
            i += 1
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        phone = form.cleaned_data.get('phone', '')
        country = request.POST.get('phone_country', '').lower()[:2]
        UserProfile.objects.create(user=user, role='trader', balance_demo=Decimal('10000'), balance_real=Decimal('0'), phone=phone, country=country)
        ActivityLog.objects.create(user=user, action=f"Nouveau compte créé: {email}")
        login(request, user)
        return redirect('dashboard')
    elif request.method == 'POST':
        error = list(form.errors.values())[0][0] if form.errors else 'Erreur de validation.'
    return render(request, 'trading/signup.html', {'form': form, 'error': error})


def logout_view(request):
    if request.user.is_authenticated:
        ActivityLog.objects.create(user=request.user, action=f"Déconnexion de {request.user.email}")
        logout(request)
    return redirect('login')


# ── Trading Dashboard ─────────────────────────────────────────────────────────

@login_required(login_url='login')
def dashboard(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, role='trader')
    assets = Asset.objects.filter(is_active=True)
    open_trades = Trade.objects.filter(user=request.user, result='pending').select_related('asset')
    history = Trade.objects.filter(user=request.user, result__in=['win', 'loss']).select_related('asset')[:20]
    return render(request, 'trading/dashboard.html', {
        'profile': profile,
        'assets': assets,
        'open_trades': open_trades,
        'history': history,
    })


# ── Admin Panel ────────────────────────────────────────────────────────────────

@admin_required
def admin_panel(request):
    users = User.objects.select_related('profile').all().order_by('id')
    assets = Asset.objects.all().order_by('symbol')
    orders = Trade.objects.select_related('user', 'asset').all()[:50]
    logs = ActivityLog.objects.all()[:100]
    return render(request, 'trading/admin_panel.html', {
        'users': users,
        'assets': assets,
        'orders': orders,
        'logs': logs,
    })


# ── API: Assets ───────────────────────────────────────────────────────────────

@login_required(login_url='login')
@require_GET
def api_assets(request):
    assets = Asset.objects.filter(is_active=True).values(
        'id', 'symbol', 'name', 'price', 'payout_percent', 'category', 'icon_color'
    )
    return JsonResponse({'assets': list(assets)})


@admin_required
@require_POST
def api_add_asset(request):
    form = AssetForm(request.POST)
    if form.is_valid():
        d = form.cleaned_data
        if Asset.objects.filter(symbol=d['symbol'].upper()).exists():
            return JsonResponse({'error': 'Ce symbole existe déjà.'}, status=400)
        asset = Asset.objects.create(
            symbol=d['symbol'].upper(),
            name=d['name'],
            price=d['price'],
            payout_percent=d['payout_percent'],
            category=d['category'],
        )
        ActivityLog.objects.create(user=request.user, action=f"Actif ajouté: {asset.symbol}")
        return JsonResponse({'id': asset.id, 'symbol': asset.symbol, 'name': asset.name})
    return JsonResponse({'error': 'Données invalides.'}, status=400)


@admin_required
@require_POST
def api_delete_asset(request, asset_id):
    asset = get_object_or_404(Asset, id=asset_id)
    ActivityLog.objects.create(user=request.user, action=f"Actif supprimé: {asset.symbol}")
    asset.delete()
    return JsonResponse({'ok': True})


@admin_required
@require_POST
def api_update_asset_price(request, asset_id):
    asset = get_object_or_404(Asset, id=asset_id)
    try:
        data = json.loads(request.body)
        price = Decimal(str(data['price']))
        if price <= 0:
            raise ValueError
        asset.price = price
        asset.save()
        return JsonResponse({'ok': True, 'price': str(asset.price)})
    except (KeyError, ValueError, Exception):
        return JsonResponse({'error': 'Prix invalide.'}, status=400)


# ── API: Trades ───────────────────────────────────────────────────────────────

@login_required(login_url='login')
@require_POST
def api_place_trade(request):
    try:
        data = json.loads(request.body)
        asset_id = int(data['asset_id'])
        direction = data['direction']
        amount = Decimal(str(data['amount']))
        expiry_seconds = int(data.get('expiry_seconds', 60))
        account_type = data.get('account_type', 'demo')
    except (KeyError, ValueError, Exception):
        return JsonResponse({'error': 'Données invalides.'}, status=400)

    if direction not in ('up', 'down'):
        return JsonResponse({'error': 'Direction invalide.'}, status=400)
    if amount <= 0:
        return JsonResponse({'error': 'Montant invalide.'}, status=400)
    if expiry_seconds < 5 or expiry_seconds > 3600:
        return JsonResponse({'error': 'Durée invalide.'}, status=400)
    if account_type not in ('demo', 'real'):
        return JsonResponse({'error': 'Type de compte invalide.'}, status=400)

    asset = get_object_or_404(Asset, id=asset_id, is_active=True)
    profile = request.user.profile

    balance = profile.balance_demo if account_type == 'demo' else profile.balance_real
    if balance < amount:
        return JsonResponse({'error': 'Solde insuffisant.'}, status=400)

    if account_type == 'demo':
        profile.balance_demo -= amount
    else:
        profile.balance_real -= amount
    profile.save()

    trade = Trade.objects.create(
        user=request.user,
        asset=asset,
        direction=direction,
        amount=amount,
        account_type=account_type,
        entry_price=asset.price,
        expiry_seconds=expiry_seconds,
        expires_at=timezone.now() + timedelta(seconds=expiry_seconds),
    )
    ActivityLog.objects.create(
        user=request.user,
        action=f"Trade placé: {asset.symbol} {direction} {amount}$ ({account_type})"
    )
    return JsonResponse({'trade_id': trade.id, 'expires_at': trade.expires_at.isoformat()})


@login_required(login_url='login')
@require_GET
def api_user_trades(request):
    _resolve_expired_trades(request.user)
    open_trades = list(Trade.objects.filter(user=request.user, result='pending').select_related('asset').values(
        'id', 'asset__symbol', 'asset__name', 'direction', 'amount', 'account_type',
        'entry_price', 'expiry_seconds', 'expires_at', 'result', 'profit', 'created_at'
    ))
    history = list(Trade.objects.filter(user=request.user, result__in=['win', 'loss']).select_related('asset').values(
        'id', 'asset__symbol', 'asset__name', 'direction', 'amount', 'account_type',
        'entry_price', 'exit_price', 'result', 'profit', 'created_at'
    )[:20])
    profile = request.user.profile
    return JsonResponse({
        'open': open_trades,
        'history': history,
        'balance_demo': str(profile.balance_demo),
        'balance_real': str(profile.balance_real),
    }, json_dumps_params={'default': str})


def _resolve_expired_trades(user=None):
    qs = Trade.objects.filter(result='pending', expires_at__lte=timezone.now()).select_related('asset', 'user__profile')
    if user:
        qs = qs.filter(user=user)
    for trade in qs:
        is_win = random.random() < 0.45
        trade.exit_price = trade.asset.price
        if is_win:
            profit = (trade.amount * trade.asset.payout_percent / 100)
            trade.result = 'win'
            trade.profit = profit
            profile = trade.user.profile
            if trade.account_type == 'demo':
                profile.balance_demo += trade.amount + profit
            else:
                profile.balance_real += trade.amount + profit
            profile.save()
            Transaction.objects.create(
                user=trade.user, type='trade_win', amount=trade.amount + profit,
                account_type=trade.account_type,
                description=f"Gain: {trade.asset.symbol} {trade.direction} +{profit}$",
            )
        else:
            trade.result = 'loss'
            trade.profit = -trade.amount
            Transaction.objects.create(
                user=trade.user, type='trade_loss', amount=trade.amount,
                account_type=trade.account_type,
                description=f"Perte: {trade.asset.symbol} {trade.direction} -{trade.amount}$",
            )
        trade.save()


@login_required(login_url='login')
@require_GET
def api_resolve_trades(request):
    _resolve_expired_trades(request.user)
    profile = request.user.profile
    return JsonResponse({
        'balance_demo': str(profile.balance_demo),
        'balance_real': str(profile.balance_real),
    })


# ── Admin API ──────────────────────────────────────────────────────────────────

@admin_required
def admin_api_users(request):
    if request.method == 'GET':
        users_data = []
        for u in User.objects.select_related('profile').all():
            try:
                profile = u.profile
                role = profile.role
                balance_real = str(profile.balance_real)
                balance_demo = str(profile.balance_demo)
            except UserProfile.DoesNotExist:
                role = 'trader'
                balance_real = '0'
                balance_demo = '10000'
            users_data.append({
                'id': u.id, 'email': u.email,
                'name': u.get_full_name() or u.username,
                'role': role, 'balance_real': balance_real, 'balance_demo': balance_demo,
                'phone': getattr(profile, 'phone', '') if hasattr(u, 'profile') else '',
            })
        return JsonResponse({'users': users_data})

    if request.method == 'POST':
        data = json.loads(request.body)
        action = data.get('action')
        if action == 'edit':
            user = get_object_or_404(User, id=data['id'])
            user.email = data.get('email', user.email)
            parts = data.get('name', '').split(' ', 1)
            user.first_name = parts[0]
            user.last_name = parts[1] if len(parts) > 1 else ''
            user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = data.get('role', profile.role)
            profile.save()
            ActivityLog.objects.create(user=request.user, action=f"Utilisateur modifié: {user.email}")
            return JsonResponse({'ok': True})
        if action == 'delete':
            user = get_object_or_404(User, id=data['id'])
            ActivityLog.objects.create(user=request.user, action=f"Utilisateur supprimé: {user.email}")
            user.delete()
            return JsonResponse({'ok': True})

    return JsonResponse({'error': 'Méthode non autorisée.'}, status=405)


@admin_required
@require_POST
def admin_api_deposit(request):
    data = json.loads(request.body)
    user = get_object_or_404(User, id=data['user_id'])
    amount = Decimal(str(data['amount']))
    operation = data['operation']
    account_type = data.get('account_type', 'real')

    if amount <= 0:
        return JsonResponse({'error': 'Montant invalide.'}, status=400)

    profile, _ = UserProfile.objects.get_or_create(user=user)
    if account_type == 'demo':
        if operation == 'add':
            profile.balance_demo += amount
        else:
            if profile.balance_demo < amount:
                return JsonResponse({'error': 'Solde insuffisant.'}, status=400)
            profile.balance_demo -= amount
    else:
        if operation == 'add':
            profile.balance_real += amount
        else:
            if profile.balance_real < amount:
                return JsonResponse({'error': 'Solde insuffisant.'}, status=400)
            profile.balance_real -= amount
    profile.save()
    sign = '+' if operation == 'add' else '-'
    Transaction.objects.create(
        user=user, type='deposit' if operation == 'add' else 'withdrawal',
        amount=amount, account_type=account_type,
        description=f"Ajout manuel par admin ({account_type})"
    )
    ActivityLog.objects.create(user=request.user, action=f"{sign}${amount} {account_type} pour {user.email} par admin")
    return JsonResponse({'ok': True, 'balance_real': str(profile.balance_real), 'balance_demo': str(profile.balance_demo)})


@admin_required
@require_GET
def admin_api_logs(request):
    logs = list(ActivityLog.objects.values('id', 'action', 'created_at', 'user__email')[:200])
    return JsonResponse({'logs': logs}, json_dumps_params={'default': str})


@admin_required
@require_GET
def admin_api_orders(request):
    orders = list(Trade.objects.select_related('user', 'asset').values(
        'id', 'user__email', 'asset__symbol', 'direction', 'amount', 'account_type',
        'result', 'profit', 'created_at'
    )[:100])
    return JsonResponse({'orders': orders}, json_dumps_params={'default': str})


@admin_required
@require_GET
def admin_api_stats(request):
    from collections import Counter
    # Pays des inscrits
    country_codes = list(
        UserProfile.objects.exclude(country='').values_list('country', flat=True)
    )
    country_counts = Counter(c.upper() for c in country_codes)
    country_names = {
        'AF': 'Afghanistan', 'AL': 'Albanie', 'DZ': 'Algérie', 'AD': 'Andorre',
        'AO': 'Angola', 'AR': 'Argentine', 'AM': 'Arménie', 'AU': 'Australie',
        'AT': 'Autriche', 'AZ': 'Azerbaïdjan', 'BH': 'Bahreïn', 'BD': 'Bangladesh',
        'BY': 'Biélorussie', 'BE': 'Belgique', 'BJ': 'Bénin', 'BO': 'Bolivie',
        'BA': 'Bosnie', 'BR': 'Brésil', 'BG': 'Bulgarie', 'BF': 'Burkina Faso',
        'BI': 'Burundi', 'KH': 'Cambodge', 'CM': 'Cameroun', 'CA': 'Canada',
        'CV': 'Cap-Vert', 'CF': 'Centrafrique', 'CL': 'Chili', 'CN': 'Chine',
        'CY': 'Chypre', 'CO': 'Colombie', 'KM': 'Comores', 'CG': 'Congo',
        'CD': 'RD Congo', 'KR': 'Corée du Sud', 'CR': 'Costa Rica',
        'CI': "Côte d'Ivoire", 'HR': 'Croatie', 'CU': 'Cuba', 'DK': 'Danemark',
        'DJ': 'Djibouti', 'EG': 'Égypte', 'AE': 'Émirats arabes unis',
        'EC': 'Équateur', 'ER': 'Érythrée', 'ES': 'Espagne', 'EE': 'Estonie',
        'ET': 'Éthiopie', 'FI': 'Finlande', 'FR': 'France', 'GA': 'Gabon',
        'GM': 'Gambie', 'GE': 'Géorgie', 'GH': 'Ghana', 'GR': 'Grèce',
        'GT': 'Guatemala', 'GN': 'Guinée', 'GQ': 'Guinée équatoriale',
        'GW': 'Guinée-Bissau', 'GY': 'Guyana', 'HT': 'Haïti', 'HN': 'Honduras',
        'HU': 'Hongrie', 'IN': 'Inde', 'ID': 'Indonésie', 'IQ': 'Irak',
        'IR': 'Iran', 'IE': 'Irlande', 'IL': 'Israël', 'IT': 'Italie',
        'JM': 'Jamaïque', 'JP': 'Japon', 'JO': 'Jordanie', 'KZ': 'Kazakhstan',
        'KE': 'Kenya', 'KW': 'Koweït', 'KG': 'Kirghizistan', 'LA': 'Laos',
        'LV': 'Lettonie', 'LB': 'Liban', 'LR': 'Libéria', 'LY': 'Libye',
        'LI': 'Liechtenstein', 'LT': 'Lituanie', 'LU': 'Luxembourg',
        'MK': 'Macédoine', 'MG': 'Madagascar', 'MW': 'Malawi', 'MY': 'Malaisie',
        'MV': 'Maldives', 'ML': 'Mali', 'MT': 'Malte', 'MA': 'Maroc',
        'MR': 'Mauritanie', 'MU': 'Maurice', 'MX': 'Mexique', 'MD': 'Moldavie',
        'MC': 'Monaco', 'MN': 'Mongolie', 'ME': 'Monténégro', 'MZ': 'Mozambique',
        'NA': 'Namibie', 'NP': 'Népal', 'NI': 'Nicaragua', 'NE': 'Niger',
        'NG': 'Nigeria', 'NO': 'Norvège', 'NZ': 'Nouvelle-Zélande', 'OM': 'Oman',
        'UG': 'Ouganda', 'UZ': 'Ouzbékistan', 'PK': 'Pakistan', 'PA': 'Panama',
        'PY': 'Paraguay', 'NL': 'Pays-Bas', 'PE': 'Pérou', 'PH': 'Philippines',
        'PL': 'Pologne', 'PT': 'Portugal', 'QA': 'Qatar', 'RO': 'Roumanie',
        'RU': 'Russie', 'RW': 'Rwanda', 'SN': 'Sénégal', 'RS': 'Serbie',
        'SL': 'Sierra Leone', 'SG': 'Singapour', 'SK': 'Slovaquie',
        'SI': 'Slovénie', 'SO': 'Somalie', 'SD': 'Soudan', 'SS': 'Soudan du Sud',
        'LK': 'Sri Lanka', 'SE': 'Suède', 'CH': 'Suisse', 'SR': 'Suriname',
        'SZ': 'Eswatini', 'SY': 'Syrie', 'TJ': 'Tadjikistan', 'TZ': 'Tanzanie',
        'TD': 'Tchad', 'TH': 'Thaïlande', 'TL': 'Timor oriental', 'TG': 'Togo',
        'TT': 'Trinité-et-Tobago', 'TN': 'Tunisie', 'TM': 'Turkménistan',
        'TR': 'Turquie', 'UA': 'Ukraine', 'GB': 'Royaume-Uni', 'US': 'États-Unis',
        'UY': 'Uruguay', 'VE': 'Venezuela', 'VN': 'Viêt Nam', 'YE': 'Yémen',
        'ZM': 'Zambie', 'ZW': 'Zimbabwe', 'TW': 'Taïwan', 'HK': 'Hong Kong',
        'MO': 'Macao', 'CZ': 'Tchéquie', 'EH': 'Sahara occidental',
    }
    stats = sorted([
        {'code': code, 'name': country_names.get(code, code), 'count': count}
        for code, count in country_counts.items()
    ], key=lambda x: x['count'], reverse=True)
    total_users = UserProfile.objects.count()
    users_with_phone = UserProfile.objects.exclude(phone='').count()
    users_with_country = len(country_codes)
    return JsonResponse({
        'countries': stats,
        'total_users': total_users,
        'users_with_phone': users_with_phone,
        'users_with_country': users_with_country,
    })


# ── Client Deposit/Withdrawal Requests ─────────────────────────────────────

@login_required(login_url='login')
@require_POST
def api_submit_deposit_request(request):
    try:
        data = json.loads(request.body)
        req_type = data.get('type', '')
        coin = data.get('coin', '').strip()
        network = data.get('network', '').strip()
        address = data.get('address', '').strip()
        memo = data.get('memo', '').strip()
        amount_raw = data.get('amount')
        amount = Decimal(str(amount_raw)) if amount_raw not in (None, '', 'null') else None
    except Exception:
        return JsonResponse({'error': 'Données invalides.'}, status=400)

    if req_type not in ('deposit', 'withdrawal'):
        return JsonResponse({'error': 'Type invalide.'}, status=400)
    if not coin or not network or not address:
        return JsonResponse({'error': 'Données manquantes.'}, status=400)

    dr = DepositRequest.objects.create(
        user=request.user,
        type=req_type,
        coin=coin,
        network=network,
        amount=amount,
        address=address,
        memo=memo,
    )
    action = 'Demande de dépôt' if req_type == 'deposit' else 'Demande de retrait'
    ActivityLog.objects.create(
        user=request.user,
        action=f"{action}: {coin} ({network}) — {request.user.email}"
    )
    return JsonResponse({'ok': True, 'id': dr.id})


@admin_required
def admin_api_deposit_requests(request):
    if request.method == 'GET':
        reqs = list(DepositRequest.objects.select_related('user').values(
            'id', 'user__email', 'user__first_name', 'user__last_name',
            'type', 'coin', 'network', 'amount', 'address', 'memo',
            'status', 'admin_note', 'created_at'
        ))
        return JsonResponse({'requests': reqs}, json_dumps_params={'default': str})

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            dr = get_object_or_404(DepositRequest, id=data['id'])
            new_status = data.get('status')
            if new_status not in ('pending', 'approved', 'rejected'):
                return JsonResponse({'error': 'Statut invalide.'}, status=400)
            dr.status = new_status
            dr.admin_note = data.get('admin_note', dr.admin_note)
            dr.save()
            ActivityLog.objects.create(
                user=request.user,
                action=f"Demande #{dr.id} ({dr.type} {dr.coin}) -> {new_status} par {request.user.email}"
            )
            return JsonResponse({'ok': True})
        except Exception:
            return JsonResponse({'error': 'Erreur.'}, status=400)

    return JsonResponse({'error': 'Méthode non autorisée.'}, status=405)


# ── User Notifications ──────────────────────────────────────────────────────

@login_required(login_url='login')
def api_notifications(request):
    """Return notifications for the logged-in user.
    GET  → list (latest 30)
    POST → mark all as read (store last-seen id in session)
    """
    if request.method == 'POST':
        latest_dr = DepositRequest.objects.filter(user=request.user).first()
        latest_trade = Trade.objects.filter(user=request.user).exclude(result='pending').first()
        request.session['notif_last_dr'] = latest_dr.id if latest_dr else 0
        request.session['notif_last_trade'] = latest_trade.id if latest_trade else 0
        return JsonResponse({'ok': True})

    last_dr_id = request.session.get('notif_last_dr', 0)
    last_trade_id = request.session.get('notif_last_trade', 0)

    notifs = []

    # Deposit/withdrawal requests — status changes
    for dr in DepositRequest.objects.filter(user=request.user).order_by('-created_at')[:15]:
        if dr.status == 'pending':
            icon, kind = '⏳', 'info'
            title = f"{'Dépôt' if dr.type == 'deposit' else 'Retrait'} en attente — {dr.coin}"
            text = f"Votre demande de {'dépôt' if dr.type == 'deposit' else 'retrait'} de {dr.coin} ({dr.network}) est en cours de traitement."
        elif dr.status == 'approved':
            icon, kind = '✅', 'win'
            title = f"{'Dépôt' if dr.type == 'deposit' else 'Retrait'} approuvé — {dr.coin}"
            amt = f"{dr.amount} {dr.coin}" if dr.amount else dr.coin
            text = f"Votre {'dépôt' if dr.type == 'deposit' else 'retrait'} de {amt} a été approuvé par un administrateur."
        else:
            icon, kind = '❌', 'loss'
            title = f"{'Dépôt' if dr.type == 'deposit' else 'Retrait'} rejeté — {dr.coin}"
            text = f"Votre demande a été rejetée.{(' Note : ' + dr.admin_note) if dr.admin_note else ''}"

        notifs.append({
            'id': f'dr_{dr.id}',
            'icon': icon,
            'kind': kind,
            'title': title,
            'text': text,
            'time': dr.created_at.isoformat(),
            'unread': dr.id > last_dr_id,
        })

    # Completed trades
    for trade in Trade.objects.filter(user=request.user).exclude(result='pending').select_related('asset').order_by('-created_at')[:15]:
        if trade.result == 'win':
            icon, kind = '📈', 'win'
            profit_str = f"+${trade.profit:.2f}" if trade.profit else ''
            title = f"Trade gagné — {trade.asset.symbol}"
            text = f"Votre position {'HAUSSE' if trade.direction == 'up' else 'BAISSE'} de ${trade.amount} a expiré en profit. {profit_str}"
        else:
            icon, kind = '📉', 'loss'
            title = f"Trade perdu — {trade.asset.symbol}"
            text = f"Votre position {'HAUSSE' if trade.direction == 'up' else 'BAISSE'} de ${trade.amount} a expiré hors de la monnaie."

        notifs.append({
            'id': f'trade_{trade.id}',
            'icon': icon,
            'kind': kind,
            'title': title,
            'text': text,
            'time': trade.created_at.isoformat(),
            'unread': trade.id > last_trade_id,
        })

    notifs.sort(key=lambda n: n['time'], reverse=True)
    notifs = notifs[:30]
    unread_count = sum(1 for n in notifs if n['unread'])
    return JsonResponse({'notifications': notifs, 'unread': unread_count}, json_dumps_params={'default': str})
