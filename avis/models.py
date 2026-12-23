"""Les avis des étudiants. Ils serviront à l'IA de la version 3.0."""
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from commandes.models import Commande


class Avis(models.Model):
    # OneToOne : une commande reçoit un seul avis.
    commande = models.OneToOneField(Commande, on_delete=models.CASCADE, related_name="avis")
    note = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    commentaire = models.CharField(max_length=500, blank=True)
    donne_le = models.DateTimeField("donné le", auto_now_add=True)

    class Meta:
        verbose_name_plural = "avis"

    def __str__(self):
        return f"{self.note}/5 pour {self.commande.code}"
