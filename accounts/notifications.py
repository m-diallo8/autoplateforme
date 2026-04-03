from django.contrib import messages as django_messages


class NotificationService:
    """
    Service centralisé pour les notifications en session (messages Django).
    Extensible vers email ou push en production.
    """

    @staticmethod
    def order_created(request, order):
        django_messages.success(
            request,
            f"✅ Commande #{order.pk} créée pour {order.vehicle}. "
            f"Procédez au paiement pour la confirmer."
        )

    @staticmethod
    def order_confirmed(request, order):
        django_messages.success(
            request,
            f"🎉 Commande #{order.pk} confirmée ! "
            f"Votre véhicule {order.vehicle} vous sera livré prochainement."
        )

    @staticmethod
    def order_cancelled(request, order):
        django_messages.warning(
            request,
            f"❌ Commande #{order.pk} annulée."
        )

    @staticmethod
    def rental_created(request, rental):
        django_messages.success(
            request,
            f"📅 Réservation #{rental.pk} créée : "
            f"{rental.vehicle} du {rental.start_date} au {rental.end_date}. "
            f"Total : {rental.total_price} XOF."
        )

    @staticmethod
    def rental_confirmed(request, rental):
        django_messages.success(
            request,
            f"✅ Réservation #{rental.pk} confirmée ! "
            f"Votre location de {rental.vehicle} commence le {rental.start_date}."
        )

    @staticmethod
    def rental_cancelled(request, rental):
        django_messages.warning(
            request,
            f"❌ Réservation #{rental.pk} annulée."
        )

    @staticmethod
    def payment_success(request, payment):
        django_messages.success(
            request,
            f"💳 Paiement de {payment.amount} XOF reçu via "
            f"{payment.get_method_display()}. "
            f"Référence : {payment.transaction_id}"
        )

    @staticmethod
    def payment_failed(request, payment):
        django_messages.error(
            request,
            f"⚠️ Paiement échoué via {payment.get_method_display()}. "
            f"Veuillez réessayer ou choisir une autre méthode."
        )