from django import forms
from django.contrib.auth.models import User
from .models import UserProfile


class LoginForm(forms.Form):
    email = forms.EmailField(label='Adresse e-mail', widget=forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'email@exemple.com'}))
    password = forms.CharField(label='Mot de passe', widget=forms.PasswordInput(attrs={'autocomplete': 'current-password', 'placeholder': '••••••••'}))


class SignupForm(forms.Form):
    name = forms.CharField(label='Nom complet', max_length=150, widget=forms.TextInput(attrs={'autocomplete': 'name', 'placeholder': 'Votre nom'}))
    email = forms.EmailField(label='Adresse e-mail', widget=forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'email@exemple.com'}))
    phone = forms.CharField(label='Téléphone', max_length=30, required=True, widget=forms.TextInput(attrs={'placeholder': '6 12 34 56 78', 'autocomplete': 'tel'}))
    password = forms.CharField(label='Mot de passe', min_length=8, widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'placeholder': '••••••••'}))

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Cette adresse e-mail est déjà utilisée.')
        return email


class DepositForm(forms.Form):
    OPERATION_CHOICES = [('add', '+'), ('sub', '-')]
    ACCOUNT_CHOICES = [('demo', 'Démo'), ('real', 'Réel')]
    user_id = forms.IntegerField(widget=forms.HiddenInput)
    operation = forms.ChoiceField(choices=OPERATION_CHOICES)
    amount = forms.DecimalField(min_value=1, decimal_places=2)
    account_type = forms.ChoiceField(choices=ACCOUNT_CHOICES, initial='real')


class AssetForm(forms.Form):
    CATEGORY_CHOICES = [('crypto', 'Crypto'), ('forex', 'Forex'), ('stocks', 'Actions'), ('commodities', 'Matières premières')]
    symbol = forms.CharField(max_length=20)
    name = forms.CharField(max_length=100)
    price = forms.DecimalField(min_value=0, decimal_places=8)
    payout_percent = forms.IntegerField(min_value=1, max_value=99, initial=85)
    category = forms.ChoiceField(choices=CATEGORY_CHOICES)
