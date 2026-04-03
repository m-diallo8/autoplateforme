import uuid
import json
import random
from decimal import Decimal
from .models import Payment


class PaymentService:
    """
    Service de paiement.
    En mode simulation : génère un résultat aléatoire (90% succès).
    En production : remplacer les méthodes _process_* par de vrais appels API.
    """

    SIMULATION_MODE = True  # Passer à False en production

    @classmethod
    def process(cls, user, amount, method, payment_type,
                order_id=None, rental_id=None,
                phone_number='', card_data=None):
        """
        Point d'entrée principal.
        Crée un enregistrement Payment et appelle la bonne méthode.
        Retourne : {'success': bool, 'payment': Payment, 'message': str}
        """
        payment = Payment.objects.create(
            user         = user,
            payment_type = payment_type,
            order_id     = order_id,
            rental_id    = rental_id,
            method       = method,
            amount       = Decimal(str(amount)),
            phone_number = phone_number,
            card_last4   = card_data.get('number', '')[-4:] if card_data else '',
            status       = 'pending',
        )

        # Dispatcher vers la méthode correspondante
        handlers = {
            'wave':         cls._process_wave,
            'orange_money': cls._process_orange_money,
            'card':         cls._process_card,
            'cash':         cls._process_cash,
        }
        handler = handlers.get(method, cls._process_cash)
        result  = handler(payment, phone_number=phone_number, card_data=card_data)

        # Mettre à jour le statut du paiement
        payment.status         = 'success' if result['success'] else 'failed'
        payment.transaction_id = result.get('transaction_id', '')
        payment.raw_response   = json.dumps(result)
        payment.save()

        return {
            'success': result['success'],
            'payment': payment,
            'message': result.get('message', ''),
        }

    # ─── Simulateurs ──────────────────────────────────────────────────────────

    @classmethod
    def _simulate(cls, method_name):
        """Simule un résultat : 90% succès, 10% échec."""
        if not cls.SIMULATION_MODE:
            raise NotImplementedError(f"Intégration réelle pour {method_name} non encore configurée.")
        success = random.random() > 0.10
        return success, str(uuid.uuid4()).replace('-', '')[:16].upper()

    @classmethod
    def _process_wave(cls, payment, phone_number='', **kwargs):
        """
        Simulation Wave.
        Production : appeler l'API Wave Senegal (https://wave.com/api)
        """
        success, txn_id = cls._simulate('Wave')
        return {
            'success':        success,
            'transaction_id': f"WAVE-{txn_id}",
            'message':        'Paiement Wave réussi.' if success else 'Échec Wave. Réessayez.',
            'phone':          phone_number,
        }

    @classmethod
    def _process_orange_money(cls, payment, phone_number='', **kwargs):
        """
        Simulation Orange Money.
        Production : appeler l'API Orange Money (https://developer.orange.com)
        """
        success, txn_id = cls._simulate('Orange Money')
        return {
            'success':        success,
            'transaction_id': f"OM-{txn_id}",
            'message':        'Paiement Orange Money réussi.' if success else 'Échec Orange Money. Réessayez.',
            'phone':          phone_number,
        }

    @classmethod
    def _process_card(cls, payment, card_data=None, **kwargs):
        """
        Simulation carte bancaire.
        Production : intégrer Stripe (https://stripe.com/docs/api)
        """
        success, txn_id = cls._simulate('Card')
        return {
            'success':        success,
            'transaction_id': f"CARD-{txn_id}",
            'message':        'Paiement par carte réussi.' if success else 'Carte refusée. Vérifiez vos informations.',
        }

    @classmethod
    def _process_cash(cls, payment, **kwargs):
        """Paiement en espèces — toujours en attente de confirmation admin."""
        return {
            'success':        True,
            'transaction_id': f"CASH-{uuid.uuid4().hex[:8].upper()}",
            'message':        'Paiement en espèces enregistré. En attente de confirmation.',
        }