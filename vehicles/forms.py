from django import forms
from .models import Vehicle, VehicleImage


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = [
            'brand', 'model', 'year', 'price', 'vehicle_type',
            'fuel_type', 'transmission', 'mileage', 'description', 'is_available'
        ]
        widgets = {
            'brand':        forms.TextInput(attrs={'class': 'form-control'}),
            'model':        forms.TextInput(attrs={'class': 'form-control'}),
            'year':         forms.NumberInput(attrs={'class': 'form-control'}),
            'price':        forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'vehicle_type': forms.Select(attrs={'class': 'form-select'}),
            'fuel_type':    forms.Select(attrs={'class': 'form-select'}),
            'transmission': forms.Select(attrs={'class': 'form-select'}),
            'mileage':      forms.NumberInput(attrs={'class': 'form-control'}),
            'description':  forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class VehicleImageForm(forms.ModelForm):
    class Meta:
        model = VehicleImage
        fields = ['image', 'is_main']
        widgets = {
            'image':   forms.FileInput(attrs={'class': 'form-control'}),
            'is_main': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }