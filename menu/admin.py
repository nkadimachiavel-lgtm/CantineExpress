from django.contrib import admin

from .models import MenuDuJour, Plat


@admin.register(Plat)
class PlatAdmin(admin.ModelAdmin):
    list_display = ("nom", "type", "prix")
    list_filter = ("type",)
    search_fields = ("nom",)


@admin.register(MenuDuJour)
class MenuDuJourAdmin(admin.ModelAdmin):
    list_display = ("date", "plat", "quantite", "reste", "publie")
    list_filter = ("date", "publie")
