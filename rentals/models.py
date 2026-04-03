from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from vehicles.models import Vehicle


class Rental(models.Model):
    """
    Réservation de location d'un véhicule avec calcul automatique du prix.
    """
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmée'),
        ('active', 'En cours'),
        ('completed', 'Terminée'),
        ('cancelled', 'Annulée'),
    ]
    PAYMENT_STATUS_CHOICES = [
        ('unpaid', 'Non payé'),
        ('paid', 'Payé'),
        ('refunded', 'Remboursé'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='rentals', verbose_name="Client"
    )
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.PROTECT,
        related_name='rentals', verbose_name="Véhicule"
    )
    start_date = models.DateField(verbose_name="Date de début")
    end_date = models.DateField(verbose_name="Date de fin")
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        verbose_name="Prix total", editable=False
    )
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES,
        default='pending', verbose_name="Statut"
    )
    payment_status = models.CharField(
        max_length=15, choices=PAYMENT_STATUS_CHOICES,
        default='unpaid', verbose_name="Statut paiement"
    )
    notes = models.TextField(blank=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ['-created_at']

    def clean(self):
        """Validation : date fin > date début."""
        if self.start_date and self.end_date:
            if self.end_date <= self.start_date:
                raise ValidationError(
                    "La date de fin doit être postérieure à la date de début."
                )

    def get_duration_days(self):
        """Retourne le nombre de jours de location."""
        return (self.end_date - self.start_date).days

    def calculate_price(self):
        """Calcule le prix total : jours × prix journalier du véhicule."""
        return self.get_duration_days() * self.vehicle.price

    def save(self, *args, **kwargs):
        """Calcul automatique du prix avant sauvegarde."""
        self.full_clean()
        self.total_price = self.calculate_price()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Résa #{self.pk} — {self.user} — {self.vehicle} ({self.start_date} → {self.end_date})"