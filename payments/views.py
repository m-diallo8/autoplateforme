"""
Vues de paiement pour AutoPlateforme
Gestion des paiements Wave, Orange Money, Carte bancaire et espèces
"""

import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.views.decorators.http import require_http_methods

from orders.models import Order
from rentals.models import Rental
from .forms import WavePaymentForm, OrangeMoneyForm, CardPaymentForm
from .services import PaymentService

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS UTILITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def _get_target(payment_type, pk, user, check_owner=True):
    """
    Récupère la commande ou la réservation selon le type de paiement.
    
    Args:
        payment_type (str): 'order' ou 'rental'
        pk (int): Identifiant de la commande/réservation
        user: Utilisateur connecté
        check_owner (bool): Vérifier que l'utilisateur est le propriétaire
    
    Returns:
        tuple: (objet, montant_total)
    
    Raises:
        Http404: Si l'objet n'existe pas
        PermissionDenied: Si l'utilisateur n'est pas autorisé (si check_owner=True)
    """
    if payment_type == 'order':
        if check_owner:
            obj = get_object_or_404(Order, pk=pk, user=user)
        else:
            obj = get_object_or_404(Order, pk=pk)
            if obj.user != user:
                logger.warning(
                    f"Tentative accès paiement non autorisé : "
                    f"user={user.email} order={pk}"
                )
                raise PermissionDenied(
                    "Vous n'êtes pas autorisé à payer cette commande."
                )
        return obj, obj.total_price
    
    elif payment_type == 'rental':
        if check_owner:
            obj = get_object_or_404(Rental, pk=pk, user=user)
        else:
            obj = get_object_or_404(Rental, pk=pk)
            if obj.user != user:
                logger.warning(
                    f"Tentative accès paiement non autorisé : "
                    f"user={user.email} rental={pk}"
                )
                raise PermissionDenied(
                    "Vous n'êtes pas autorisé à payer cette réservation."
                )
        return obj, obj.total_price
    
    else:
        raise Http404("Type de paiement inconnu.")


def _get_redirect_url(payment_type, pk):
    """
    Retourne l'URL de redirection appropriée selon le type.
    
    Args:
        payment_type (str): 'order' ou 'rental'
        pk (int): Identifiant de l'objet
    
    Returns:
        str: Nom de l'URL
    """
    return 'order_detail' if payment_type == 'order' else 'rental_detail'


def _get_form_class(method):
    """
    Retourne la classe de formulaire correspondant à la méthode de paiement.
    
    Args:
        method (str): 'wave', 'orange_money', 'card', 'cash'
    
    Returns:
        Form class or None: Classe de formulaire ou None
    """
    form_classes = {
        'wave': WavePaymentForm,
        'orange_money': OrangeMoneyForm,
        'card': CardPaymentForm,
    }
    return form_classes.get(method)


def _extract_payment_data(method, form):
    """
    Extrait les données de paiement du formulaire.
    
    Args:
        method (str): Méthode de paiement
        form: Formulaire validé
    
    Returns:
        tuple: (phone_number, card_data)
    """
    phone_number = ''
    card_data = None
    
    if method in ('wave', 'orange_money') and form:
        phone_number = form.cleaned_data.get('phone_number', '')
    elif method == 'card' and form:
        card_data = {
            'number': form.cleaned_data.get('card_number'),
            'holder': form.cleaned_data.get('card_holder'),
            'expiry': form.cleaned_data.get('expiry_date'),
            'cvv': form.cleaned_data.get('cvv'),
        }
    
    return phone_number, card_data


def _update_target_status(target, payment_type, method):
    """
    Met à jour le statut de l'objet après paiement réussi.
    
    Args:
        target: Commande ou réservation
        payment_type (str): 'order' ou 'rental'
        method (str): Méthode de paiement utilisée
    """
    target.payment_status = 'paid'
    target.status = 'confirmed'
    
    if hasattr(target, 'payment_method'):
        target.payment_method = method
    
    target.save()


# ═══════════════════════════════════════════════════════════════════════════
# VUES DE PAIEMENT
# ═══════════════════════════════════════════════════════════════════════════

@login_required
@require_http_methods(["GET"])
def payment_choose(request, payment_type, pk):
    """
    Page de choix de la méthode de paiement.
    
    Args:
        payment_type (str): 'order' ou 'rental'
        pk (int): Identifiant de la commande/réservation
    
    Méthodes HTTP autorisées: GET uniquement
    """
    # Récupération de la cible (commande ou réservation)
    target, amount = _get_target(payment_type, pk, request.user)
    
    # Vérification si déjà payé
    if target.payment_status == 'paid':
        messages.info(request, "Cette transaction est déjà payée.")
        return redirect(_get_redirect_url(payment_type, pk), pk=pk)
    
    # Affichage du template de choix
    return render(request, 'payments/choose.html', {
        'target': target,
        'amount': amount,
        'payment_type': payment_type,
        'pk': pk,
    })


@login_required
@require_http_methods(["GET", "POST"])
def payment_process(request, payment_type, pk, method):
    """
    Traitement du paiement selon la méthode choisie.
    
    Args:
        payment_type (str): 'order' ou 'rental'
        pk (int): Identifiant de la commande/réservation
        method (str): 'wave', 'orange_money', 'card', 'cash'
    
    Méthodes HTTP autorisées: GET (affichage formulaire) et POST (soumission)
    """
    # Méthodes de paiement autorisées
    ALLOWED_METHODS = ['wave', 'orange_money', 'card', 'cash']
    
    if method not in ALLOWED_METHODS:
        raise Http404("Méthode de paiement invalide.")
    
    # Récupération de la cible
    target, amount = _get_target(payment_type, pk, request.user)
    
    # Vérification si déjà payé
    if target.payment_status == 'paid':
        messages.info(request, "Cette transaction est déjà payée.")
        return redirect(_get_redirect_url(payment_type, pk), pk=pk)
    
    # Récupération du formulaire approprié
    FormClass = _get_form_class(method)
    
    # Traitement POST
    if request.method == 'POST':
        form = FormClass(request.POST) if FormClass else None
        
        # Validation du formulaire (sauf pour cash qui n'a pas de formulaire)
        if (method == 'cash') or (form and form.is_valid()):
            
            # Extraction des données de paiement
            phone_number, card_data = _extract_payment_data(method, form)
            
            # Appel au service de paiement
            result = PaymentService.process(
                user=request.user,
                amount=amount,
                method=method,
                payment_type=payment_type,
                order_id=pk if payment_type == 'order' else None,
                rental_id=pk if payment_type == 'rental' else None,
                phone_number=phone_number,
                card_data=card_data,
            )
            
            if result['success']:
                # Mise à jour du statut de la commande/réservation
                _update_target_status(target, payment_type, method)
                
                # Log du succès
                logger.info(
                    f"Paiement réussi : user={request.user.email} "
                    f"method={method} amount={amount} "
                    f"txn={result['payment'].transaction_id}"
                )
                
                # Message de succès
                messages.success(
                    request,
                    f"✅ Paiement réussi ! "
                    f"Référence : {result['payment'].transaction_id}"
                )
                
                # Redirection vers la page de succès
                return redirect('payment_success', pk=result['payment'].pk)
            
            else:
                # Log de l'échec
                logger.warning(
                    f"Paiement échoué : user={request.user.email} "
                    f"method={method} error={result['message']}"
                )
                
                # Message d'erreur
                messages.error(request, f"❌ Paiement échoué : {result['message']}")
                
                # Redirection pour réessayer
                return redirect('payment_process', 
                              payment_type=payment_type, pk=pk, method=method)
        
        # Formulaire invalide
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    
    # GET - Affichage du formulaire
    else:
        form = FormClass() if FormClass else None
    
    # Rendu du template de traitement
    return render(request, 'payments/process.html', {
        'form': form,
        'method': method,
        'target': target,
        'amount': amount,
        'payment_type': payment_type,
        'pk': pk,
    })


@login_required
def payment_success(request, pk):
    """
    Page de confirmation après un paiement réussi.
    
    Args:
        pk (int): Identifiant du paiement
    """
    from .models import Payment
    
    payment = get_object_or_404(Payment, pk=pk, user=request.user)
    
    logger.info(f"Affichage page succès paiement : user={request.user.email} payment={pk}")
    
    return render(request, 'payments/success.html', {'payment': payment})


@login_required
def payment_history(request):
    """
    Historique des paiements de l'utilisateur connecté.
    """
    from .models import Payment
    
    payments = Payment.objects.filter(user=request.user).order_by('-created_at')
    
    logger.debug(f"Historique paiements consulté : user={request.user.email} count={payments.count()}")
    
    return render(request, 'payments/history.html', {'payments': payments})