"""Le lien entre la base de données et l'IA : ce qu'on lui donne, ce qu'elle rend."""
from django.db import models

from menu.models import Plat


class VenteDuJour(models.Model):
    """Le résumé d'une journée pour un plat. Aucun nom d'étudiant n'y figure."""

    date = models.DateField()
    plat = models.ForeignKey(Plat, on_delete=models.PROTECT, related_name="ventes")
    prix = models.PositiveIntegerField()
    quantite_vendue = models.PositiveIntegerField("quantité vendue")
    # Vrai si le plat était épuisé : la vraie demande était peut-être plus forte.
    rupture = models.BooleanField(default=False)

    class Meta:
        ordering = ["date", "plat__nom"]
        verbose_name = "vente du jour"
        verbose_name_plural = "ventes du jour"
        constraints = [models.UniqueConstraint(fields=["date", "plat"], name="une_vente_par_plat")]

    def __str__(self):
        return f"{self.plat} le {self.date} : {self.quantite_vendue}"


class JourSpecial(models.Model):
    """Les jours d'examens et les jours fériés, ajoutés dans /admin/."""

    class Type(models.TextChoices):
        EXAMEN = "examen", "Examens"
        FERIE = "ferie", "Jour férié"

    date = models.DateField()
    type = models.CharField(max_length=10, choices=Type.choices)

    class Meta:
        ordering = ["date"]
        verbose_name = "jour spécial"
        verbose_name_plural = "jours spéciaux"
        constraints = [models.UniqueConstraint(fields=["date", "type"], name="un_type_par_jour")]

    def __str__(self):
        return f"{self.date} : {self.get_type_display()}"


class Prevision(models.Model):
    """Ce que l'IA prévoit pour un plat et un jour."""

    date = models.DateField()
    plat = models.ForeignKey(Plat, on_delete=models.CASCADE, related_name="previsions")
    quantite_prevue = models.PositiveIntegerField("quantité prévue")
    moyenne_reference = models.PositiveIntegerField("moyenne de référence")
    erreur_habituelle = models.FloatField(help_text="En nombre de repas.")
    modele = models.CharField("modèle", max_length=40)
    # Vrai tant que l'IA apprend sur des ventes inventées. L'écran doit le dire à la gérante.
    donnees_essai = models.BooleanField("données d'essai", default=False)
    calculee_le = models.DateTimeField("calculée le", auto_now=True)

    class Meta:
        ordering = ["date", "plat__nom"]
        verbose_name = "prévision"
        constraints = [models.UniqueConstraint(fields=["date", "plat"], name="une_prevision_par_plat")]

    def __str__(self):
        return f"{self.plat} le {self.date} : {self.quantite_prevue}"
