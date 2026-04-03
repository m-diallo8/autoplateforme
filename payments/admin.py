from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display   = ['id', 'user', 'method', 'amount', 'status',
                      'payment_type', 'transaction_id', 'created_at']
    list_filter    = ['status', 'method', 'payment_type']
    search_fields  = ['user__email', 'transaction_id', 'phone_number']
    readonly_fields = ['transaction_id', 'raw_response', 'created_at', 'updated_at']
    ordering       = ['-created_at']