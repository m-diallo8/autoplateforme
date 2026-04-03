from datetime import date
from .models import Rental


def is_vehicle_available_for_rental(vehicle, start_date, end_date, exclude_rental_pk=None):
    """
    Vérifie qu'aucune réservation active ne chevauche les dates demandées.
    Deux réservations se chevauchent si :  start_A < end_B  ET  end_A > start_B
    """
    qs = Rental.objects.filter(
        vehicle=vehicle,
        status__in=['pending', 'confirmed', 'active'],
        start_date__lt=end_date,
        end_date__gt=start_date,
    )
    if exclude_rental_pk:
        qs = qs.exclude(pk=exclude_rental_pk)
    return not qs.exists()


def get_booked_dates(vehicle):
    """
    Retourne la liste de toutes les plages de dates réservées pour un véhicule.
    Utile pour le calendrier JS en frontend.
    Format : [{"start": "2025-01-10", "end": "2025-01-15"}, ...]
    """
    rentals = Rental.objects.filter(
        vehicle=vehicle,
        status__in=['pending', 'confirmed', 'active'],
        end_date__gte=date.today(),
    ).values('start_date', 'end_date')

    return [
        {
            'start': r['start_date'].strftime('%Y-%m-%d'),
            'end':   r['end_date'].strftime('%Y-%m-%d'),
        }
        for r in rentals
    ]


def calculate_rental_price(vehicle, start_date, end_date):
    """Calcule le prix total d'une location."""
    days = (end_date - start_date).days
    if days <= 0:
        return 0
    return days * vehicle.price