import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from accounts.decorators import admin_required, owner_required
from vehicles.models import Vehicle
from .models import Rental
from .forms import RentalForm, RentalStatusForm
from .services import is_vehicle_available_for_rental, get_booked_dates, calculate_rental_price
from accounts.notifications import NotificationService


@login_required
def rental_create(request, vehicle_pk):
    """Creer une reservation de location avec verification de disponibilite."""
    vehicle = get_object_or_404(Vehicle, pk=vehicle_pk, is_available=True)

    if vehicle.vehicle_type == 'sale':
        NotificationService.rental_created(request, rental)
        return redirect('vehicle_detail', pk=vehicle_pk)

    form = RentalForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        start = form.cleaned_data['start_date']
        end = form.cleaned_data['end_date']

        if not is_vehicle_available_for_rental(vehicle, start, end):
            messages.error(
                request,
                "Ce vehicule n'est pas disponible pour les dates choisies. "
                "Veuillez selectionner d'autres dates."
            )
        else:
            rental = form.save(commit=False)
            rental.user = request.user
            rental.vehicle = vehicle
            rental.save()
            messages.success(
                request,
                f"Reservation #{rental.pk} confirmee ! "
                f"Duree : {rental.get_duration_days()} jour(s) · "
                f"Total : {rental.total_price} XOF"
            )
            return redirect('rental_detail', pk=rental.pk)

    # Dates deja reservees pour bloquer le calendrier JS
    booked_dates = json.dumps(get_booked_dates(vehicle))

    return render(request, 'rentals/form.html', {
        'form': form,
        'vehicle': vehicle,
        'price_per_day': vehicle.price,
        'booked_dates': booked_dates,
    })


def check_availability_api(request, vehicle_pk):
    """
    Endpoint AJAX : verifie la disponibilite d'un vehicule pour des dates donnees.
    GET /locations/check/<vehicle_pk>/?start=2025-01-10&end=2025-01-15
    """
    from datetime import datetime

    vehicle = get_object_or_404(Vehicle, pk=vehicle_pk)
    start_str = request.GET.get('start')
    end_str = request.GET.get('end')

    if not start_str or not end_str:
        return JsonResponse({'error': 'Dates manquantes'}, status=400)

    try:
        start = datetime.strptime(start_str, '%Y-%m-%d').date()
        end = datetime.strptime(end_str, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'error': 'Format de date invalide'}, status=400)

    available = is_vehicle_available_for_rental(vehicle, start, end)
    price = calculate_rental_price(vehicle, start, end) if available else 0

    return JsonResponse({
        'available': available,
        'days': (end - start).days,
        'total_price': float(price),
    })


@login_required
@owner_required(Rental)
def rental_detail(request, pk):
    """Detail d'une reservation."""
    rental = get_object_or_404(Rental, pk=pk)
    return render(request, 'rentals/detail.html', {'rental': rental})


@login_required
def my_rentals(request):
    """Reservations du client connecte, triees par statut."""
    rentals = Rental.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'rentals/my_rentals.html', {'rentals': rentals})


@login_required
def rental_cancel(request, pk):
    """Annuler une reservation en attente."""
    rental = get_object_or_404(Rental, pk=pk, user=request.user)
    if rental.status in ['active', 'completed']:
        NotificationService.rental_cancelled(request, rental)
        return redirect('rental_detail', pk=pk)
    if request.method == 'POST':
        rental.status = 'cancelled'
        rental.save()
        messages.success(request, "Reservation annulee.")
        return redirect('my_rentals')
    return render(request, 'rentals/confirm_cancel.html', {'rental': rental})


@admin_required
def rental_list_admin(request):
    """Vue admin : toutes les reservations."""
    rentals = Rental.objects.select_related('user', 'vehicle').order_by('-created_at')

    # Filtre par statut
    status = request.GET.get('status', '')
    if status:
        rentals = rentals.filter(status=status)

    return render(request, 'rentals/admin_list.html', {
        'rentals': rentals,
        'status_filter': status,
    })


@admin_required
def rental_update_status(request, pk):
    """Mettre a jour le statut d'une reservation (admin)."""
    rental = get_object_or_404(Rental, pk=pk)
    form = RentalStatusForm(request.POST or None, instance=rental)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f"Reservation #{rental.pk} mise a jour.")
        return redirect('rental_list_admin')
    return render(request, 'rentals/update_status.html', {
        'form': form,
        'rental': rental,
    })
