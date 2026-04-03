from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display   = ['id', 'user', 'vehicle', 'status', 'payment_status', 'total_price', 'created_at']
    list_filter    = ['status', 'payment_status', 'payment_method']
    search_fields  = ['user__email', 'vehicle__brand', 'vehicle__model']
    readonly_fields = ['total_price', 'created_at', 'updated_at']
    ordering       = ['-created_at']