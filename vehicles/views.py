from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .models import Vehicle, VehicleImage
from .forms import VehicleForm, VehicleImageForm
from accounts.decorators import admin_required


# ─── Vues publiques ────────────────────────────────────────────────────────────

def vehicle_list(request):
    """Catalogue public de tous les véhicules disponibles."""
    vehicles = Vehicle.objects.filter(is_available=True)

    # Filtres de recherche
    query        = request.GET.get('q', '')
    vehicle_type = request.GET.get('type', '')
    fuel_type    = request.GET.get('fuel', '')
    price_max    = request.GET.get('price_max', '')

    if query:
        vehicles = vehicles.filter(
            Q(brand__icontains=query) | Q(model__icontains=query)
        )
    if vehicle_type:
        vehicles = vehicles.filter(vehicle_type=vehicle_type)
    if fuel_type:
        vehicles = vehicles.filter(fuel_type=fuel_type)
    if price_max:
        vehicles = vehicles.filter(price__lte=price_max)

    context = {
        'vehicles':    vehicles,
        'query':       query,
        'type_filter': vehicle_type,
        'fuel_filter': fuel_type,
        'price_max':   price_max,
    }
    return render(request, 'vehicles/list.html', context)


def vehicle_detail(request, pk):
    """Fiche détaillée d'un véhicule."""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    images  = vehicle.images.all()
    return render(request, 'vehicles/detail.html', {
        'vehicle': vehicle,
        'images':  images,
    })


# ─── Vues admin (CRUD) ─────────────────────────────────────────────────────────

@admin_required
def vehicle_create(request):
    """Créer un nouveau véhicule (admin seulement)."""
    form       = VehicleForm(request.POST or None)
    image_form = VehicleImageForm(request.POST or None, request.FILES or None)

    if request.method == 'POST' and form.is_valid() and image_form.is_valid():
        vehicle = form.save()
        if image_form.cleaned_data.get('image'):
            img         = image_form.save(commit=False)
            img.vehicle = vehicle
            img.save()
        messages.success(request, f"Véhicule « {vehicle} » créé avec succès.")
        return redirect('vehicle_detail', pk=vehicle.pk)

    return render(request, 'vehicles/form.html', {
        'form':       form,
        'image_form': image_form,
        'title':      'Ajouter un véhicule',
    })


@admin_required
def vehicle_update(request, pk):
    """Modifier un véhicule existant (admin seulement)."""
    vehicle    = get_object_or_404(Vehicle, pk=pk)
    form       = VehicleForm(request.POST or None, instance=vehicle)
    image_form = VehicleImageForm(request.POST or None, request.FILES or None)

    if request.method == 'POST' and form.is_valid():
        vehicle = form.save()
        if image_form.is_valid() and image_form.cleaned_data.get('image'):
            img         = image_form.save(commit=False)
            img.vehicle = vehicle
            img.save()
        messages.success(request, "Véhicule mis à jour.")
        return redirect('vehicle_detail', pk=vehicle.pk)

    return render(request, 'vehicles/form.html', {
        'form':       form,
        'image_form': image_form,
        'vehicle':    vehicle,
        'title':      'Modifier le véhicule',
    })


@admin_required
def vehicle_delete(request, pk):
    """Supprimer un véhicule (admin seulement)."""
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        vehicle.delete()
        messages.success(request, "Véhicule supprimé.")
        return redirect('vehicle_list')
    return render(request, 'vehicles/confirm_delete.html', {'vehicle': vehicle})

def global_search(request):
    """
    Recherche globale sur les véhicules avec filtres avancés
    et tri dynamique.
    """
    from django.db.models import Q

    vehicles     = Vehicle.objects.filter(is_available=True)
    query        = request.GET.get('q', '').strip()
    vehicle_type = request.GET.get('type', '')
    fuel_type    = request.GET.get('fuel', '')
    transmission = request.GET.get('transmission', '')
    price_min    = request.GET.get('price_min', '')
    price_max    = request.GET.get('price_max', '')
    year_min     = request.GET.get('year_min', '')
    sort         = request.GET.get('sort', '-created_at')

    # Filtres
    if query:
        vehicles = vehicles.filter(
            Q(brand__icontains=query)       |
            Q(model__icontains=query)       |
            Q(description__icontains=query)
        )
    if vehicle_type:
        vehicles = vehicles.filter(
            Q(vehicle_type=vehicle_type) | Q(vehicle_type='both')
        )
    if fuel_type:
        vehicles = vehicles.filter(fuel_type=fuel_type)
    if transmission:
        vehicles = vehicles.filter(transmission=transmission)
    if price_min:
        try:
            vehicles = vehicles.filter(price__gte=float(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            vehicles = vehicles.filter(price__lte=float(price_max))
        except ValueError:
            pass
    if year_min:
        try:
            vehicles = vehicles.filter(year__gte=int(year_min))
        except ValueError:
            pass

    # Tri
    SORT_OPTIONS = {
        'price_asc':    'price',
        'price_desc':   '-price',
        'year_desc':    '-year',
        'year_asc':     'year',
        '-created_at':  '-created_at',
    }
    vehicles = vehicles.order_by(SORT_OPTIONS.get(sort, '-created_at'))

    context = {
        'vehicles':      vehicles,
        'query':         query,
        'type_filter':   vehicle_type,
        'fuel_filter':   fuel_type,
        'trans_filter':  transmission,
        'price_min':     price_min,
        'price_max':     price_max,
        'year_min':      year_min,
        'sort':          sort,
        'total_results': vehicles.count(),
    }
    return render(request, 'vehicles/search.html', context)