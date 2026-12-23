from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Utilisateur


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    """La page où le professeur donne le rôle de cuisinier ou de gérante."""

    list_display = ("username", "first_name", "last_name", "role", "is_active")
    list_filter = ("role", "is_active")
    fieldsets = UserAdmin.fieldsets + (("CantineExpress", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("CantineExpress", {"fields": ("role",)}),)
