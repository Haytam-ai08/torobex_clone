from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Colis, Client


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['nom', 'telephone', 'ville', 'adresse']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du client'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '06XXXXXXXX'}),
            'ville': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ville'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ColisForm(forms.ModelForm):
    # champs client saisis directement dans le même formulaire
    client_nom = forms.CharField(label="Nom du client", widget=forms.TextInput(attrs={'class': 'form-control'}))
    client_telephone = forms.CharField(label="Téléphone", widget=forms.TextInput(attrs={'class': 'form-control'}))
    client_adresse = forms.CharField(label="Adresse", widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2}))

    class Meta:
        model = Colis
        fields = ['designation', 'ville', 'adresse_livraison', 'montant', 'frais_livraison', 'statut', 'notes']
        widgets = {
            'designation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du produit'}),
            'ville': forms.TextInput(attrs={'class': 'form-control'}),
            'adresse_livraison': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'montant': forms.NumberInput(attrs={'class': 'form-control'}),
            'frais_livraison': forms.NumberInput(attrs={'class': 'form-control'}),
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
