"""Toutes les adresses techniques, au même endroit. Elles répondent en JSON."""
from django.urls import path

from avis import api as avis
from commandes import api as commandes
from cuisine import api as cuisine
from menu import api as menu
from previsions import api as previsions

urlpatterns = [
    # Pour l'étudiant
    path("menu", menu.menu_du_jour, name="api_menu"),
    path("creneaux", commandes.creneaux, name="api_creneaux"),
    path("commandes", commandes.creer, name="api_commande_creer"),
    path("commandes/<int:commande_id>", commandes.detail, name="api_commande_detail"),
    path("commandes/<int:commande_id>/annuler", commandes.annuler, name="api_commande_annuler"),
    path("commandes/<int:commande_id>/avis", avis.donner, name="api_avis"),
    # Pour la cuisine
    path("cuisine/commandes", cuisine.liste, name="api_cuisine"),
    path("commandes/<int:commande_id>/etat", cuisine.changer_etat, name="api_commande_etat"),
    # Pour la gérante
    path("menus/<str:jour>", menu.publier, name="api_menu_publier"),
    path("previsions/<str:jour>", previsions.du_jour, name="api_previsions"),
]
