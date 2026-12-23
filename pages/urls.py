from django.urls import path

from . import views

urlpatterns = [
    # Étudiant
    path("", views.accueil, name="accueil"),
    path("plat/<int:menu_id>/", views.plat, name="plat"),
    path("panier/", views.voir_panier, name="panier"),
    path("panier/ajouter/", views.panier_ajouter, name="panier_ajouter"),
    path("panier/retirer/", views.panier_retirer, name="panier_retirer"),
    path("heure/", views.heure, name="heure"),
    path("suivi/<int:commande_id>/", views.suivi, name="suivi"),
    path("suivi/<int:commande_id>/annuler/", views.suivi_annuler, name="suivi_annuler"),
    # Cuisine
    path("cuisine/", views.cuisine, name="cuisine"),
    path("cuisine/colonnes/", views.cuisine_colonnes, name="cuisine_colonnes"),
    path("cuisine/<int:commande_id>/avancer/", views.cuisine_avancer, name="cuisine_avancer"),
    # Gérante
    path("gerante/", views.gerante, name="gerante"),
]
