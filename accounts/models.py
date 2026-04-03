from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Utilisateur personnalisé avec rôle admin ou client.
    Remplace le User Django par défaut.
    """
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('client', 'Client'),
    ]

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='client')
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'        # Connexion par email
    REQUIRED_FIELDS = ['username']  # username reste obligatoire pour Django admin

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    @property
    def is_admin_user(self):
        return self.role == 'admin' or self.is_staff