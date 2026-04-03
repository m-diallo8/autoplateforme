from django.urls import path
from . import views

urlpatterns = [
    path('',                     views.vehicle_list,   name='vehicle_list'),
    path('<int:pk>/',             views.vehicle_detail, name='vehicle_detail'),
    path('ajouter/',             views.vehicle_create, name='vehicle_create'),
    path('<int:pk>/modifier/',   views.vehicle_update, name='vehicle_update'),
    path('<int:pk>/supprimer/',  views.vehicle_delete, name='vehicle_delete'),
    path('recherche/', views.global_search, name='vehicle_search'),
]