from django.contrib import admin

from .models import Avis


@admin.register(Avis)
class AvisAdmin(admin.ModelAdmin):
    list_display = ("commande", "note", "commentaire", "donne_le")
    list_filter = ("note",)
