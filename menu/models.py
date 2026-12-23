"""Les plats de la cantine et le menu de chaque jour."""
from django.db import models


class Plat(models.Model):
    """Un plat que la cantine sait préparer. Il existe même quand il n'est pas au menu."""

    class Type(models.TextChoices):
        PLAT = "plat", "Plat"
        BOISSON = "boisson", "Boisson"

    nom = models.CharField(max_length=80, unique=True)
    type = models.CharField(max_length=10, choices=Type.choices, default=Type.PLAT)
    description = models.CharField(max_length=250, blank=True)
    ingredients = models.CharField("ingrédients principaux", max_length=250, blank=True)
    prix = models.PositiveIntegerField("prix en francs CFA")
    photo = models.ImageField(upload_to="plats/", blank=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class MenuDuJour(models.Model):
    """Un plat proposé un jour précis, avec le nombre de portions."""

    date = models.DateField()
    plat = models.ForeignKey(Plat, on_delete=models.PROTECT, related_name="menus")
    quantite = models.PositiveIntegerField("quantité préparée")
    reste = models.PositiveIntegerField("quantité restante")
    publie = models.BooleanField("publié", default=False)

    class Meta:
        ordering = ["date", "plat__type", "plat__nom"]
        verbose_name = "menu du jour"
        verbose_name_plural = "menus du jour"
        constraints = [
            # Un plat apparaît une seule fois par jour.
            models.UniqueConstraint(fields=["date", "plat"], name="un_plat_par_jour"),
            # La base refuse elle-même un reste plus grand que la quantité.
            models.CheckConstraint(condition=models.Q(reste__lte=models.F("quantite")), name="reste_possible"),
        ]

    def __str__(self):
        return f"{self.plat} le {self.date} ({self.reste}/{self.quantite})"

    @property
    def epuise(self):
        return self.reste == 0
