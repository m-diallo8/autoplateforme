from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from .models import Vehicle
from .serializers import VehicleSerializer


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Permission personnalisée DRF :
    - Lecture (GET, HEAD, OPTIONS) : tout le monde
    - Écriture (POST, PUT, PATCH, DELETE) : admins uniquement
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_admin_user
        )


class VehicleViewSet(viewsets.ModelViewSet):
    queryset         = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['brand', 'model', 'description']
    ordering_fields  = ['price', 'year', 'created_at']

    def get_queryset(self):
        """Les non-admins ne voient que les véhicules disponibles."""
        qs = Vehicle.objects.all()
        if not (self.request.user.is_authenticated and self.request.user.is_admin_user):
            qs = qs.filter(is_available=True)
        return qs

    @action(detail=False, methods=['get'], url_path='disponibles',
            permission_classes=[permissions.AllowAny])
    def available(self, request):
        qs = Vehicle.objects.filter(is_available=True)
        return Response(VehicleSerializer(qs, many=True).data)