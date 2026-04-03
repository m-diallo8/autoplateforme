from rest_framework import serializers
from .models import Vehicle, VehicleImage


class VehicleImageSerializer(serializers.ModelSerializer):
    class Meta:
        model  = VehicleImage
        fields = ['id', 'image', 'is_main']


class VehicleSerializer(serializers.ModelSerializer):
    images = VehicleImageSerializer(many=True, read_only=True)

    class Meta:
        model  = Vehicle
        fields = [
            'id', 'brand', 'model', 'year', 'price',
            'vehicle_type', 'fuel_type', 'transmission',
            'mileage', 'description', 'is_available',
            'images', 'created_at'
        ]