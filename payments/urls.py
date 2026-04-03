from django.urls import path
from . import views

urlpatterns = [
    path('<str:payment_type>/<int:pk>/choisir/',
         views.payment_choose,  name='payment_choose'),

    path('<str:payment_type>/<int:pk>/<str:method>/',
         views.payment_process, name='payment_process'),

    path('succes/<int:pk>/',
         views.payment_success, name='payment_success'),

    path('historique/',
         views.payment_history, name='payment_history'),
]