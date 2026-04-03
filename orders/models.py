from django.db import models
from django.conf import settings
from vehicles.models import Vehicle


class Order(models.Model):
    """
    Commande d'achat d'un véhicule.
    """
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmée'),
        ('cancelled', 'Annulée'),
        ('completed', 'Complétée'),
    ]
    PAYMENT_METHOD_CHOICES = [
        ('wave', 'Wave'),
        ('orange_money', 'Orange Money'),
        ('card', 'Carte bancaire'),
        ('cash', 'Espèces'),
    ]
    PAYMENT_STATUS_CHOICES = [
        ('unpaid', 'Non payé'),
        ('paid', 'Payé'),
        ('refunded', 'Remboursé'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='orders', verbose_name="Client"
    )
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.PROTECT,
        related_name='orders', verbose_name="Véhicule"
    )
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES,
        default='pending', verbose_name="Statut"
    )
    payment_method = models.CharField(
        max_length=20, choices=PAYMENT_METHOD_CHOICES,
        blank=True, verbose_name="Méthode de paiement"
    )
    payment_status = models.CharField(
        max_length=15, choices=PAYMENT_STATUS_CHOICES,
        default='unpaid', verbose_name="Statut paiement"
    )
    total_price = models.DecimalField(
        max_digits=12, decimal_places=2,
        verbose_name="Prix total"
    )
    notes = models.TextField(blank=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ['-created_at']

    def __str__(self):
        return f"Commande #{self.pk} — {self.user} — {self.vehicle}"