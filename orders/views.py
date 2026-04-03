from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from accounts.decorators import admin_required, owner_required
from vehicles.models import Vehicle
from .models import Order
from .forms import OrderForm, OrderStatusForm
from accounts.notifications import NotificationService


@login_required
def order_create(request, vehicle_pk):
    """Passer une commande d'achat pour un vehicule."""
    vehicle = get_object_or_404(Vehicle, pk=vehicle_pk, is_available=True)

    # Verifier que le vehicule est a vendre
    if vehicle.vehicle_type == 'rental':
        messages.error(request, "Ce vehicule est uniquement disponible a la location.")
        return redirect('vehicle_detail', pk=vehicle_pk)

    form = OrderForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        order = form.save(commit=False)
        order.user = request.user
        order.vehicle = vehicle
        order.total_price = vehicle.price
        order.save()

        # Marquer le vehicule comme non disponible
        vehicle.is_available = False
        vehicle.save()

        NotificationService.order_created(request, order)
        return redirect('order_detail', pk=order.pk)

    return render(request, 'orders/form.html', {
        'form': form,
        'vehicle': vehicle,
    })


@login_required
@owner_required(Order)
def order_detail(request, pk):
    """Detail d'une commande."""
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'orders/detail.html', {'order': order})


@login_required
def my_orders(request):
    """Liste des commandes du client connecte."""
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/my_orders.html', {'orders': orders})


@admin_required
def order_list_admin(request):
    """Toutes les commandes (vue admin)."""
    orders = Order.objects.select_related('user', 'vehicle').all()
    return render(request, 'orders/admin_list.html', {'orders': orders})


@admin_required
def order_update_status(request, pk):
    """Mettre a jour le statut d'une commande (admin)."""
    order = get_object_or_404(Order, pk=pk)
    form = OrderStatusForm(request.POST or None, instance=order)
    if request.method == 'POST' and form.is_valid():
        form.save()
        if form.cleaned_data.get('status') == 'confirmed':
            NotificationService.order_confirmed(request, order)
        else:
            messages.success(request, "Statut de la commande mis a jour.")
        return redirect('order_list_admin')
    return render(request, 'orders/update_status.html', {
        'form': form,
        'order': order,
    })
