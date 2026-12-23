from django.contrib import admin

from .models import JourSpecial, Prevision, VenteDuJour


@admin.register(VenteDuJour)
class VenteDuJourAdmin(admin.ModelAdmin):
    list_display = ("date", "plat", "quantite_vendue", "rupture")
    list_filter = ("date", "plat")


@admin.register(JourSpecial)
class JourSpecialAdmin(admin.ModelAdmin):
    list_display = ("date", "type")


@admin.register(Prevision)
class PrevisionAdmin(admin.ModelAdmin):
    list_display = ("date", "plat", "quantite_prevue", "moyenne_reference", "modele", "donnees_essai")
    list_filter = ("date",)
