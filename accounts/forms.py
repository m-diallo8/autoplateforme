from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser
import re
from django.core.exceptions import ValidationError


class RegisterForm(UserCreationForm):
    """Formulaire d'inscription client."""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'votre@email.com'
        })
    )
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Prénom'
        })
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom'
        })
    )
    phone = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+221 77 000 00 00'
        })
    )
    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirmer le mot de passe'
        })
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        # L'email sert de username également
        user.username = self.cleaned_data['email']
        user.role = 'client'
        if commit:
            user.save()
        return user
    
    def clean_email(self):
        email = self.cleaned_data.get('email', '').lower().strip()
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("Un compte existe déjà avec cette adresse email.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone:
            # Accepte formats : +221XXXXXXXXX, 77XXXXXXX, etc.
            if not re.match(r'^\+?[\d\s\-]{8,20}$', phone):
                raise ValidationError("Numéro de téléphone invalide.")
        return phone

    def clean_first_name(self):
        name = self.cleaned_data.get('first_name', '').strip()
        if len(name) < 2:
            raise ValidationError("Le prénom doit contenir au moins 2 caractères.")
        if not re.match(r'^[a-zA-ZÀ-ÿ\s\-]+$', name):
            raise ValidationError("Le prénom ne doit contenir que des lettres.")
        return name.capitalize()

    def clean_last_name(self):
        name = self.cleaned_data.get('last_name', '').strip()
        if len(name) < 2:
            raise ValidationError("Le nom doit contenir au moins 2 caractères.")
        if not re.match(r'^[a-zA-ZÀ-ÿ\s\-]+$', name):
            raise ValidationError("Le nom ne doit contenir que des lettres.")
        return name.upper()


class LoginForm(AuthenticationForm):
    """Formulaire de connexion par email."""
    username = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'votre@email.com',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )


class ProfileUpdateForm(forms.ModelForm):
    """Formulaire de mise à jour du profil."""
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'phone']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'phone':      forms.TextInput(attrs={'class': 'form-control'}),
        }