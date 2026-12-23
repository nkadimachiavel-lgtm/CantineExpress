from django.contrib import admin

from .models import Commande, Creneau, LigneCommande


@admin.register(Creneau)
class CreneauAdmin(admin.ModelAdmin):
    list_display = ("date", "heure", "capacite", "places_prises")
    list_filter = ("date",)


class LigneEnLigne(admin.TabularInline):
    model = LigneCommande
    extra = 0


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ("code", "date", "creneau", "etudiant", "etat")
    list_filter = ("date", "etat")
    inlines = [LigneEnLigne]
