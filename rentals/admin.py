from django.contrib import admin
from .models import Rental


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display    = ['id', 'user', 'vehicle', 'start_date', 'end_date', 'total_price', 'status', 'payment_status']
    list_filter     = ['status', 'payment_status']
    search_fields   = ['user__email', 'vehicle__brand', 'vehicle__model']
    readonly_fields = ['total_price', 'created_at', 'updated_at']
    ordering        = ['-created_at']