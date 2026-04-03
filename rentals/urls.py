from django.urls import path
from . import views

urlpatterns = [
    path('mes-reservations/',             views.my_rentals,             name='my_rentals'),
    path('<int:pk>/',                      views.rental_detail,          name='rental_detail'),
    path('vehicule/<int:vehicle_pk>/',     views.rental_create,          name='rental_create'),
    path('<int:pk>/annuler/',             views.rental_cancel,          name='rental_cancel'),
    path('check/<int:vehicle_pk>/',        views.check_availability_api, name='check_availability'),
    path('admin/',                         views.rental_list_admin,      name='rental_list_admin'),
    path('admin/<int:pk>/statut/',         views.rental_update_status,   name='rental_update_status'),
]