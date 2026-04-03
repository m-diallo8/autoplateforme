from rest_framework import viewsets, permissions
from .models import Rental
from .serializers import RentalSerializer


class RentalViewSet(viewsets.ModelViewSet):
    serializer_class = RentalSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Rental.objects.all()
        return Rental.objects.filter(user=user)

    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)