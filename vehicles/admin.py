from django.contrib import admin
from .models import Vehicle, VehicleImage


class VehicleImageInline(admin.TabularInline):
    model  = VehicleImage
    extra  = 1
    fields = ['image', 'is_main']


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display   = ['brand', 'model', 'year', 'price', 'vehicle_type', 'fuel_type', 'is_available']
    list_filter    = ['vehicle_type', 'fuel_type', 'transmission', 'is_available']
    search_fields  = ['brand', 'model']
    list_editable  = ['is_available']
    inlines        = [VehicleImageInline]
    ordering       = ['-created_at']