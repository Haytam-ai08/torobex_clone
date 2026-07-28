from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Client(models.Model):
    """Client final li ghadi ywsslou lih l colis (destinataire)."""
    nom = models.CharField("Nom", max_length=150)
    telephone = models.CharField("Téléphone", max_length=20)
    ville = models.CharField("Ville", max_length=100)
    adresse = models.TextField("Adresse")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.nom} - {self.ville}"


class Colis(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('ramasse', 'Ramassé'),
        ('en_transit', 'En transit'),
        ('livre', 'Livré'),
        ('retour', 'Retourné'),
        ('annule', 'Annulé'),
    ]

    proprietaire = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='colis',
        verbose_name="Vendeur"
    )
    client = models.ForeignKey(
        Client, on_delete=models.CASCADE, related_name='colis',
        verbose_name="Client"
    )
    reference = models.CharField("Référence", max_length=30, unique=True, blank=True)
    designation = models.CharField("Désignation produit", max_length=255, blank=True)
    ville = models.CharField("Ville de livraison", max_length=100)
    adresse_livraison = models.TextField("Adresse de livraison", blank=True)
    montant = models.DecimalField("Montant (DH)", max_digits=10, decimal_places=2, default=0)
    frais_livraison = models.DecimalField("Frais de livraison", max_digits=8, decimal_places=2, default=0)
    statut = models.CharField("Statut", max_length=20, choices=STATUT_CHOICES, default='en_attente')
    notes = models.TextField("Notes", blank=True)
    date_creation = models.DateTimeField("Date de création", auto_now_add=True)
    date_maj = models.DateTimeField("Dernière mise à jour", auto_now=True)

    class Meta:
        verbose_name = "Colis"
        verbose_name_plural = "Colis"
        ordering = ['-date_creation']

    def __str__(self):
        return f"Colis #{self.reference}"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"COL-{timezone.now().strftime('%Y%m%d%H%M%S')}"
        super().save(*args, **kwargs)

    @property
    def net_a_payer(self):
        """Montant net après déduction des frais de livraison."""
        return self.montant - self.frais_livraison


class BonLivraison(models.Model):
    """Bon de livraison généré pour un colis."""
    colis = models.OneToOneField(Colis, on_delete=models.CASCADE, related_name='bon_livraison')
    numero = models.CharField("Numéro", max_length=30, unique=True, blank=True)
    livreur = models.CharField("Livreur", max_length=100, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"BL-{self.numero}"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = f"BL-{timezone.now().strftime('%Y%m%d%H%M%S')}"
        super().save(*args, **kwargs)


class Facture(models.Model):
    """Facture liée à un ou plusieurs colis livrés pour un vendeur."""
    proprietaire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='factures')
    numero = models.CharField("Numéro de facture", max_length=30, unique=True, blank=True)
    colis = models.ManyToManyField(Colis, related_name='factures')
    montant_total = models.DecimalField("Montant total", max_digits=10, decimal_places=2, default=0)
    date_creation = models.DateTimeField(auto_now_add=True)
    payee = models.BooleanField("Payée", default=False)

    def __str__(self):
        return f"Facture {self.numero}"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = f"FAC-{timezone.now().strftime('%Y%m%d%H%M%S')}"
        super().save(*args, **kwargs)
