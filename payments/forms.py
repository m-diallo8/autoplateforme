from django import forms


class WavePaymentForm(forms.Form):
    phone_number = forms.CharField(
        max_length=20,
        label="Numéro de téléphone Wave",
        widget=forms.TextInput(attrs={
            'class':       'form-control form-control-lg',
            'placeholder': '+221 77 000 00 00',
        })
    )


class OrangeMoneyForm(forms.Form):
    phone_number = forms.CharField(
        max_length=20,
        label="Numéro Orange Money",
        widget=forms.TextInput(attrs={
            'class':       'form-control form-control-lg',
            'placeholder': '+221 76 000 00 00',
        })
    )


class CardPaymentForm(forms.Form):
    card_number = forms.CharField(
        max_length=19,
        label="Numéro de carte",
        widget=forms.TextInput(attrs={
            'class':       'form-control',
            'placeholder': '1234 5678 9012 3456',
            'maxlength':   '19',
        })
    )
    card_holder = forms.CharField(
        max_length=100,
        label="Nom du titulaire",
        widget=forms.TextInput(attrs={
            'class':       'form-control',
            'placeholder': 'DUPONT Jean',
        })
    )
    expiry_date = forms.CharField(
        max_length=5,
        label="Date d'expiration",
        widget=forms.TextInput(attrs={
            'class':       'form-control',
            'placeholder': 'MM/AA',
        })
    )
    cvv = forms.CharField(
        max_length=4,
        label="CVV",
        widget=forms.TextInput(attrs={
            'class':       'form-control',
            'placeholder': '123',
        })
    )

    def clean_card_number(self):
        number = self.cleaned_data['card_number'].replace(' ', '')
        if not number.isdigit() or len(number) not in [15, 16]:
            raise forms.ValidationError("Numéro de carte invalide.")
        return number

    def clean_expiry_date(self):
        expiry = self.cleaned_data['expiry_date']
        if len(expiry) != 5 or expiry[2] != '/' or not expiry[:2].isdigit() or not expiry[3:].isdigit():
            raise forms.ValidationError("Format attendu : MM/AA")
        return expiry