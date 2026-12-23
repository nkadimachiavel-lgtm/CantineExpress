"""Collecte les ventes pour l'IA, et enregistre ses prévisions."""
from django.db import transaction
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce

from commandes.models import Commande
from menu.models import MenuDuJour, Plat

from .models import JourSpecial, Prevision, VenteDuJour


@transaction.atomic
def collecter_ventes(jour):
    """
    Résume les commandes d'un jour : une ligne par plat du menu.
    On peut la relancer sans risque : elle remplace le résumé, elle ne l'ajoute pas.
    """
    menus = (
        MenuDuJour.objects.filter(date=jour, publie=True, plat__type=Plat.Type.PLAT)
        .select_related("plat")
        .annotate(
            # Les commandes annulées ne comptent pas comme des ventes.
            vendus=Coalesce(
                Sum("lignes__quantite", filter=~Q(lignes__commande__etat=Commande.Etat.ANNULEE)), 0
            )
        )
    )
    for menu in menus:
        VenteDuJour.objects.update_or_create(
            date=jour,
            plat=menu.plat,
            defaults={"prix": menu.plat.prix, "quantite_vendue": menu.vendus, "rupture": menu.epuise},
        )
    return len(menus)


def jours_speciaux():
    """Renvoie deux ensembles de dates : (examens, jours fériés)."""
    examens, feries = set(), set()
    for special in JourSpecial.objects.all():
        (examens if special.type == JourSpecial.Type.EXAMEN else feries).add(special.date)
    return examens, feries


def historique():
    """Toutes les ventes, au format attendu par l'IA (voir docs/FORMAT_DES_VENTES.md)."""
    examens, feries = jours_speciaux()
    return [
        {
            "date": vente.date,
            "plat": vente.plat.nom,
            "prix": vente.prix,
            "examens": vente.date in examens,
            "ferie": vente.date in feries,
            "rupture": vente.rupture,
            "quantite_vendue": vente.quantite_vendue,
        }
        for vente in VenteDuJour.objects.select_related("plat")
    ]


@transaction.atomic
def enregistrer_previsions(jour, resultats, donnees_essai):
    """Enregistre les prévisions. Une nouvelle prévision remplace l'ancienne."""
    plats = {plat.nom: plat for plat in Plat.objects.all()}
    for resultat in resultats:
        Prevision.objects.update_or_create(
            date=jour,
            plat=plats[resultat["plat"]],
            defaults={
                "quantite_prevue": resultat["quantite_prevue"],
                "moyenne_reference": resultat["moyenne_reference"],
                "erreur_habituelle": resultat["erreur_habituelle"],
                "modele": resultat["modele"],
                "donnees_essai": donnees_essai,
            },
        )
