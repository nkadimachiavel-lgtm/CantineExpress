"""Les créneaux de retrait et les commandes."""
from datetime import datetime

from django.conf import settings
from django.db import models
from django.utils import timezone

from menu.models import MenuDuJour


class Creneau(models.Model):
    """Une heure de retrait, avec un nombre limité de repas."""

    date = models.DateField()
    heure = models.TimeField("heure de retrait")
    capacite = models.PositiveIntegerField("nombre maximum de repas")
    places_prises = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["date", "heure"]
        verbose_name = "créneau"
        verbose_name_plural = "créneaux"
        constraints = [
            models.UniqueConstraint(fields=["date", "heure"], name="un_creneau_par_heure"),
            # La base refuse elle-même plus de repas que la capacité.
            models.CheckConstraint(
                condition=models.Q(places_prises__lte=models.F("capacite")), name="creneau_pas_depasse"
            ),
        ]

    def __str__(self):
        return f"{self.date} à {self.heure:%H:%M}"

    @property
    def places_libres(self):
        return self.capacite - self.places_prises

    @property
    def est_passe(self):
        """Vrai si l'heure de retrait est déjà dépassée."""
        moment = timezone.make_aware(datetime.combine(self.date, self.heure))
        return moment <= timezone.now()


class Commande(models.Model):
    """La commande d'un étudiant, de la confirmation au retrait."""

    class Etat(models.TextChoices):
        CONFIRMEE = "confirmee", "Confirmée"
        EN_PREPARATION = "en_preparation", "En préparation"
        PRETE = "prete", "Prête"
        RETIREE = "retiree", "Retirée"
        ANNULEE = "annulee", "Annulée"

    etudiant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="commandes")
    creneau = models.ForeignKey(Creneau, on_delete=models.PROTECT, related_name="commandes")
    # La date est recopiée du créneau pour que la base garantisse un code unique par jour.
    date = models.DateField()
    code = models.CharField("code de retrait", max_length=4)
    etat = models.CharField("état", max_length=15, choices=Etat.choices, default=Etat.CONFIRMEE)
    creee_le = models.DateTimeField("créée le", auto_now_add=True)
    # Ces trois heures serviront à l'IA du temps d'attente, en version 2.0.
    commencee_le = models.DateTimeField("commencée le", null=True, blank=True)
    prete_le = models.DateTimeField("prête le", null=True, blank=True)
    retiree_le = models.DateTimeField("retirée le", null=True, blank=True)

    class Meta:
        ordering = ["creneau__date", "creneau__heure", "id"]
        constraints = [models.UniqueConstraint(fields=["date", "code"], name="code_unique_par_jour")]

    def __str__(self):
        return f"{self.code} ({self.get_etat_display()})"

    @property
    def total(self):
        """Le montant à payer à la caisse."""
        return sum(ligne.sous_total for ligne in self.lignes.all())

    @property
    def annulable(self):
        return self.etat == self.Etat.CONFIRMEE


class LigneCommande(models.Model):
    """Un plat dans une commande."""

    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="lignes")
    menu = models.ForeignKey(MenuDuJour, on_delete=models.PROTECT, related_name="lignes")
    quantite = models.PositiveIntegerField()
    # Le prix est recopié : si la gérante le change demain, l'ancienne commande reste juste.
    prix = models.PositiveIntegerField()

    class Meta:
        verbose_name = "ligne de commande"
        verbose_name_plural = "lignes de commande"

    def __str__(self):
        return f"{self.quantite} × {self.menu.plat}"

    @property
    def sous_total(self):
        return self.prix * self.quantite
