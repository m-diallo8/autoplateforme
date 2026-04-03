from django.urls import path
from . import views

urlpatterns = [
    path('mes-commandes/',                  views.my_orders,            name='my_orders'),
    path('<int:pk>/',                        views.order_detail,         name='order_detail'),
    path('vehicule/<int:vehicle_pk>/',       views.order_create,         name='order_create'),
    path('admin/',                           views.order_list_admin,     name='order_list_admin'),
    path('admin/<int:pk>/statut/',           views.order_update_status,  name='order_update_status'),
]