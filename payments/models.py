from django.db import models
from django.conf import settings


class Payment(models.Model):
    """
    Enregistrement de chaque tentative de paiement.
    Lié soit à une commande (Order) soit à une réservation (Rental).
    """
    METHOD_CHOICES = [
        ('wave',         'Wave'),
        ('orange_money', 'Orange Money'),
        ('card',         'Carte bancaire'),
        ('cash',         'Espèces'),
    ]
    STATUS_CHOICES = [
        ('pending',  'En attente'),
        ('success',  'Réussi'),
        ('failed',   'Échoué'),
        ('refunded', 'Remboursé'),
    ]
    TYPE_CHOICES = [
        ('order',  'Achat'),
        ('rental', 'Location'),
    ]

    user           = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    payment_type   = models.CharField(max_length=10, choices=TYPE_CHOICES)
    order_id       = models.PositiveIntegerField(null=True, blank=True)  # FK souple
    rental_id      = models.PositiveIntegerField(null=True, blank=True)
    method         = models.CharField(max_length=20, choices=METHOD_CHOICES)
    amount         = models.DecimalField(max_digits=12, decimal_places=2)
    status         = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=100, blank=True)        # ID retourné par la passerelle
    phone_number   = models.CharField(max_length=20, blank=True)         # Pour Wave / Orange Money
    card_last4     = models.CharField(max_length=4, blank=True)          # Pour carte bancaire
    raw_response   = models.TextField(blank=True)                        # Réponse brute JSON
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = 'Paiement'
        verbose_name_plural = 'Paiements'
        ordering            = ['-created_at']

    def __str__(self):
        return f"Paiement #{self.pk} — {self.get_method_display()} — {self.amount} XOF — {self.get_status_display()}"