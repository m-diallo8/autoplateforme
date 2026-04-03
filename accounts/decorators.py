import logging
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

logger = logging.getLogger(__name__)


def admin_required(view_func):
    """Accès réservé aux administrateurs. Loggue les tentatives non autorisées."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Connectez-vous pour accéder à cette page.")
            return redirect(f'/comptes/connexion/?next={request.path}')
        if not request.user.is_admin_user:
            logger.warning(
                f"Accès admin refusé : user={request.user.email} "
                f"path={request.path} ip={_get_ip(request)}"
            )
            messages.error(request, "Accès non autorisé.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def client_required(view_func):
    """Accès réservé aux utilisateurs connectés."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Connectez-vous pour continuer.")
            return redirect(f'/comptes/connexion/?next={request.path}')
        return view_func(request, *args, **kwargs)
    return wrapper


def owner_required(model_class, pk_kwarg='pk', user_field='user'):
    """
    Vérifie que l'utilisateur connecté est le propriétaire de l'objet.
    Exemple : @owner_required(Order)
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect(f'/comptes/connexion/?next={request.path}')
            obj_pk = kwargs.get(pk_kwarg)
            try:
                obj = model_class.objects.get(pk=obj_pk)
                owner = getattr(obj, user_field)
                if owner != request.user and not request.user.is_admin_user:
                    logger.warning(
                        f"Accès propriétaire refusé : user={request.user.email} "
                        f"obj={model_class.__name__}#{obj_pk}"
                    )
                    messages.error(request, "Vous n'êtes pas autorisé à accéder à cette ressource.")
                    return redirect('home')
            except model_class.DoesNotExist:
                from django.http import Http404
                raise Http404
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def _get_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')