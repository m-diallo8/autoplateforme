from django.db import models

from .validators import validate_image_file


class Vehicle(models.Model):
    """
    Véhicule disponible à la vente ou à la location.
    """
    TYPE_CHOICES = [
        ('sale', 'Vente'),
        ('rental', 'Location'),
        ('both', 'Vente & Location'),
    ]
    FUEL_CHOICES = [
        ('gasoline', 'Essence'),
        ('diesel', 'Diesel'),
        ('electric', 'Électrique'),
        ('hybrid', 'Hybride'),
    ]
    TRANSMISSION_CHOICES = [
        ('manual', 'Manuelle'),
        ('automatic', 'Automatique'),
    ]

    brand = models.CharField(max_length=100, verbose_name="Marque")
    model = models.CharField(max_length=100, verbose_name="Modèle")
    year = models.PositiveIntegerField(verbose_name="Année")
    price = models.DecimalField(
        max_digits=12, decimal_places=2,
        verbose_name="Prix (vente ou prix/jour location)"
    )
    vehicle_type = models.CharField(
        max_length=10, choices=TYPE_CHOICES,
        verbose_name="Type"
    )
    fuel_type = models.CharField(
        max_length=15, choices=FUEL_CHOICES,
        default='gasoline', verbose_name="Carburant"
    )
    transmission = models.CharField(
        max_length=15, choices=TRANSMISSION_CHOICES,
        default='manual', verbose_name="Transmission"
    )
    mileage = models.PositiveIntegerField(
        default=0, verbose_name="Kilométrage"
    )
    description = models.TextField(blank=True, verbose_name="Description")
    is_available = models.BooleanField(default=True, verbose_name="Disponible")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    image = models.ImageField(
        upload_to='vehicles/',
        validators=[validate_image_file],
        verbose_name="Image"
    )

    class Meta:
        verbose_name = "Véhicule"
        verbose_name_plural = "Véhicules"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.brand} {self.model} ({self.year})"


class VehicleImage(models.Model):
    """
    Images associées à un véhicule.
    Un véhicule peut avoir plusieurs images, une seule principale.
    """
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE,
        related_name='images', verbose_name="Véhicule"
    )
    image = models.ImageField(
        upload_to='vehicles/', verbose_name="Image"
    )
    is_main = models.BooleanField(
        default=False, verbose_name="Image principale"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Image véhicule"
        verbose_name_plural = "Images véhicules"

    def __str__(self):
        return f"Image de {self.vehicle} ({'principale' if self.is_main else 'secondaire'})"