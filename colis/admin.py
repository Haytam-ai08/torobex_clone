from django.contrib import admin
from .models import Client, Colis, BonLivraison, Facture


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('nom', 'telephone', 'ville', 'created_at')
    search_fields = ('nom', 'telephone', 'ville')


@admin.register(Colis)
class ColisAdmin(admin.ModelAdmin):
    list_display = ('reference', 'client', 'ville', 'montant', 'statut', 'proprietaire', 'date_creation')
    list_filter = ('statut', 'ville')
    search_fields = ('reference', 'client__nom')


@admin.register(BonLivraison)
class BonLivraisonAdmin(admin.ModelAdmin):
    list_display = ('numero', 'colis', 'livreur', 'date_creation')


@admin.register(Facture)
class FactureAdmin(admin.ModelAdmin):
    list_display = ('numero', 'proprietaire', 'montant_total', 'payee', 'date_creation')
    list_filter = ('payee',)
