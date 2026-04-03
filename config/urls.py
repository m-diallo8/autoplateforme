from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from rest_framework.routers import DefaultRouter
from vehicles.api_views import VehicleViewSet
from vehicles.models import Vehicle
from orders.api_views import OrderViewSet
from orders.models import Order
from rentals.api_views import RentalViewSet
from rentals.models import Rental

# Router DRF
router = DefaultRouter()
router.register(r'vehicules', VehicleViewSet, basename='vehicule')
router.register(r'commandes', OrderViewSet,   basename='commande')
router.register(r'reservations', RentalViewSet, basename='reservation')

def home(request):
    recent_vehicles = list(
        Vehicle.objects.filter(is_available=True)
        .prefetch_related('images')
        .order_by('-created_at')[:3]
    )

    for vehicle in recent_vehicles:
        vehicle.main_image = next(
            (image for image in vehicle.images.all() if image.is_main),
            None,
        )

    context = {
        'recent_vehicles': recent_vehicles,
        'total_vehicles': Vehicle.objects.filter(is_available=True).count(),
        'total_orders': Order.objects.count(),
        'total_rentals': Rental.objects.count(),
    }
    return render(request, 'home.html', context)

urlpatterns = [
    path('admin/',      admin.site.urls),
    path('',            home,                         name='home'),
    path('comptes/',    include('accounts.urls')),
    path('vehicules/',  include('vehicles.urls')),
    path('commandes/',  include('orders.urls')),
    path('locations/',  include('rentals.urls')),
    path('api/',        include(router.urls)),
    path('paiement/', include('payments.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,  document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
handler403 = 'django.views.defaults.permission_denied'
handler404 = 'django.views.defaults.page_not_found'
handler500 = 'django.views.defaults.server_error'
