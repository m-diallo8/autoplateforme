from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model  = Order
        fields = ['payment_method', 'notes']
        widgets = {
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'notes':          forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class OrderStatusForm(forms.ModelForm):
    """Formulaire admin pour changer le statut d'une commande."""
    class Meta:
        model  = Order
        fields = ['status', 'payment_status']
        widgets = {
            'status':         forms.Select(attrs={'class': 'form-select'}),
            'payment_status': forms.Select(attrs={'class': 'form-select'}),
        }