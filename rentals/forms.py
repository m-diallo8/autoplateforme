from django import forms
from django.core.exceptions import ValidationError
from .models import Rental
import datetime


class RentalForm(forms.ModelForm):
    class Meta:
        model  = Rental
        fields = ['start_date', 'end_date', 'notes']
        widgets = {
            'start_date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d'
            ),
            'end_date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d'
            ),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Date minimum = aujourd'hui
        today = datetime.date.today().strftime('%Y-%m-%d')
        self.fields['start_date'].widget.attrs['min'] = today
        self.fields['end_date'].widget.attrs['min']   = today

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end   = cleaned_data.get('end_date')
        if start and end:
            if end <= start:
                raise ValidationError("La date de fin doit être après la date de début.")
            if start < datetime.date.today():
                raise ValidationError("La date de début ne peut pas être dans le passé.")
        return cleaned_data


class RentalStatusForm(forms.ModelForm):
    class Meta:
        model  = Rental
        fields = ['status', 'payment_status']
        widgets = {
            'status':         forms.Select(attrs={'class': 'form-select'}),
            'payment_status': forms.Select(attrs={'class': 'form-select'}),
        }