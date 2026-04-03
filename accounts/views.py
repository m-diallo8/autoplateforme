from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from orders.models import Order
from rentals.models import Rental
from payments.models import Payment
from accounts.decorators import admin_required
from .models import CustomUser

def register_view(request):
    """Inscription d'un nouveau client."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.first_name} ! Votre compte a été créé.")
            return redirect('home')
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Connexion d'un utilisateur existant."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Bon retour, {user.first_name} !")
            # Rediriger vers la page demandée si elle existe
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, "Email ou mot de passe incorrect.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Déconnexion."""
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')


@login_required
def profile_view(request):
    """Affichage et modification du profil utilisateur."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})

@login_required
def dashboard(request):
    """
    Tableau de bord personnalisé pour chaque client :
    résumé de ses commandes, réservations et paiements.
    """
    user = request.user

    # Statistiques
    orders  = Order.objects.filter(user=user).order_by('-created_at')
    rentals = Rental.objects.filter(user=user).order_by('-created_at')
    payments = Payment.objects.filter(user=user).order_by('-created_at')

    # Agrégats
    from django.db.models import Sum, Count
    stats = {
        'total_orders':        orders.count(),
        'confirmed_orders':    orders.filter(status='confirmed').count(),
        'total_rentals':       rentals.count(),
        'active_rentals':      rentals.filter(status__in=['confirmed', 'active']).count(),
        'total_spent':         payments.filter(status='success').aggregate(
                                   t=Sum('amount'))['t'] or 0,
        'total_payments':      payments.filter(status='success').count(),
    }

    context = {
        'recent_orders':   orders[:5],
        'recent_rentals':  rentals[:5],
        'recent_payments': payments[:5],
        'stats':           stats,
    }
    return render(request, 'accounts/dashboard.html', context)

@admin_required
def admin_dashboard(request):
    """
    Tableau de bord administrateur avec KPIs globaux.
    """
    from django.db.models import Sum, Count
    from django.utils import timezone
    from datetime import timedelta
    from vehicles.models import Vehicle
    from orders.models import Order
    from rentals.models import Rental
    from payments.models import Payment

    today     = timezone.now().date()
    last_30   = today - timedelta(days=30)

    # KPIs globaux
    kpis = {
        'vehicles_total':      Vehicle.objects.count(),
        'vehicles_available':  Vehicle.objects.filter(is_available=True).count(),
        'orders_total':        Order.objects.count(),
        'orders_pending':      Order.objects.filter(status='pending').count(),
        'rentals_total':       Rental.objects.count(),
        'rentals_active':      Rental.objects.filter(status__in=['confirmed', 'active']).count(),
        'revenue_total':       Payment.objects.filter(status='success').aggregate(
                                   t=Sum('amount'))['t'] or 0,
        'revenue_30d':         Payment.objects.filter(
                                   status='success',
                                   created_at__date__gte=last_30
                               ).aggregate(t=Sum('amount'))['t'] or 0,
        'users_total':         CustomUser.objects.filter(role='client').count(),
    }

    # Activité récente
    recent_orders   = Order.objects.select_related('user', 'vehicle').order_by('-created_at')[:8]
    recent_rentals  = Rental.objects.select_related('user', 'vehicle').order_by('-created_at')[:8]
    recent_payments = Payment.objects.select_related('user').order_by('-created_at')[:8]

    # Revenus par méthode
    revenue_by_method = Payment.objects.filter(
        status='success'
    ).values('method').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')

    context = {
        'kpis':               kpis,
        'recent_orders':      recent_orders,
        'recent_rentals':     recent_rentals,
        'recent_payments':    recent_payments,
        'revenue_by_method':  revenue_by_method,
    }
    return render(request, 'accounts/admin_dashboard.html', context)