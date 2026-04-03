from rest_framework import serializers
from .models import Rental


class RentalSerializer(serializers.ModelSerializer):
    user_email      = serializers.CharField(source='user.email',      read_only=True)
    vehicle_label   = serializers.CharField(source='vehicle.__str__', read_only=True)
    duration_days   = serializers.SerializerMethodField()

    class Meta:
        model  = Rental
        fields = [
            'id', 'user_email', 'vehicle_label', 'vehicle',
            'start_date', 'end_date', 'duration_days',
            'total_price', 'status', 'payment_status',
            'notes', 'created_at'
        ]
        read_only_fields = ['total_price']

    def get_duration_days(self, obj):
        return obj.get_duration_days()