from django.urls import path
from . import views

urlpatterns = [
    path('inscription/', views.register_view, name='register'),
    path('connexion/',   views.login_view,    name='login'),
    path('deconnexion/', views.logout_view,   name='logout'),
    path('profil/',      views.profile_view,  name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]