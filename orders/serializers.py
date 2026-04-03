from rest_framework import serializers
from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    user_email    = serializers.CharField(source='user.email',         read_only=True)
    vehicle_label = serializers.CharField(source='vehicle.__str__',    read_only=True)

    class Meta:
        model  = Order
        fields = [
            'id', 'user_email', 'vehicle_label', 'vehicle',
            'status', 'payment_method', 'payment_status',
            'total_price', 'notes', 'created_at'
        ]
        read_only_fields = ['total_price', 'user_email', 'vehicle_label']