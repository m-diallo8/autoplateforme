import time
import logging
from django.core.cache import cache
from django.http import HttpResponse

logger = logging.getLogger(__name__)


class RateLimitMiddleware:
    """
    Limite le nombre de requêtes POST par IP.
    Protection contre le brute-force sur login/paiement.
    Limite : 20 requêtes POST par minute par IP.
    """
    LIMIT    = 20
    WINDOW   = 60   # secondes
    EXEMPT   = ['/admin/']   # URLs exemptées

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == 'POST':
            # Vérifier si l'URL est exemptée
            if any(request.path.startswith(e) for e in self.EXEMPT):
                return self.get_response(request)

            ip  = self._get_client_ip(request)
            key = f'rate_limit:{ip}'

            # Récupérer ou initialiser le compteur
            data = cache.get(key, {'count': 0, 'start': time.time()})

            # Réinitialiser si la fenêtre est expirée
            if time.time() - data['start'] > self.WINDOW:
                data = {'count': 0, 'start': time.time()}

            data['count'] += 1
            cache.set(key, data, self.WINDOW)

            if data['count'] > self.LIMIT:
                logger.warning(f"Rate limit dépassé pour IP : {ip} sur {request.path}")
                return HttpResponse(
                    "Trop de requêtes. Réessayez dans quelques instants.",
                    status=429,
                    content_type='text/plain'
                )

        return self.get_response(request)

    @staticmethod
    def _get_client_ip(request):
        """Récupère l'IP réelle même derrière un proxy."""
        x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded:
            return x_forwarded.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '0.0.0.0')


class SecurityHeadersMiddleware:
    """
    Ajoute des headers de sécurité supplémentaires à chaque réponse.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options']        = 'DENY'
        response['Referrer-Policy']        = 'strict-origin-when-cross-origin'
        response['Permissions-Policy']     = 'geolocation=(), microphone=(), camera=()'
        return response