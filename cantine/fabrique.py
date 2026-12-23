"""
Fabrique de données pour les TESTS seulement.
Chaque test repart d'une base vide : ces fonctions la remplissent en une ligne.
"""
from datetime import time, timedelta

from django.utils import timezone

from commandes.models import Creneau
from comptes.models import Utilisateur
from menu.models import MenuDuJour, Plat


def demain():
    # On teste toujours sur demain : les créneaux ne sont donc jamais passés.
    return timezone.localdate() + timedelta(days=1)


def compte(nom="awa", role="etudiant"):
    return Utilisateur.objects.create_user(username=nom, password="motdepasse-test", role=role)


def menu(nom="Moambé", quantite=10, prix=1500, type_="plat", jour=None):
    plat = Plat.objects.create(nom=nom, prix=prix, type=type_)
    return MenuDuJour.objects.create(
        date=jour or demain(), plat=plat, quantite=quantite, reste=quantite, publie=True
    )


def creneau(capacite=20, heure=time(12, 20), jour=None):
    return Creneau.objects.create(date=jour or demain(), heure=heure, capacite=capacite)
