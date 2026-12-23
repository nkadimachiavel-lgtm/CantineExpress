"""
Les règles du menu.

Un fichier « services » contient les vraies règles de la cantine. Les pages et
les adresses techniques l'appellent toutes : la règle est écrite une seule fois.
"""
from django.db import transaction
from django.db.models import F

from cantine.outils import ErreurCantine

from .models import MenuDuJour, Plat


def menu_publie(jour):
    """Les plats visibles par les étudiants pour ce jour."""
    return MenuDuJour.objects.filter(date=jour, publie=True).select_related("plat")


@transaction.atomic  # soit tout le menu est enregistré, soit rien
def publier_menu(jour, quantites):
    """
    Publie le menu d'un jour. « quantites » est un dictionnaire {id du plat: quantité}.

    Si des repas sont déjà commandés, on les garde : passer de 50 à 60 portions
    ajoute 10 au reste, sans oublier les ventes déjà faites.
    """
    if not quantites:
        raise ErreurCantine("Choisis au moins un plat.")
    connus = set(Plat.objects.filter(id__in=quantites).values_list("id", flat=True))
    if connus != set(quantites):
        raise ErreurCantine("Un des plats n'existe pas.")

    for plat_id, quantite in quantites.items():
        if quantite < 0:
            raise ErreurCantine("Une quantité ne peut pas être négative.")
        ligne, nouvelle = MenuDuJour.objects.get_or_create(
            date=jour,
            plat_id=plat_id,
            defaults={"quantite": quantite, "reste": quantite, "publie": True},
        )
        if nouvelle:
            continue
        ecart = quantite - ligne.quantite
        # Le calcul est fait par la base (F) : une commande passée au même
        # moment n'est donc jamais effacée par notre modification.
        modifiees = MenuDuJour.objects.filter(
            id=ligne.id, quantite=ligne.quantite, reste__gte=max(0, -ecart)
        ).update(quantite=quantite, reste=F("reste") + ecart, publie=True)
        if not modifiees:
            raise ErreurCantine(f"{ligne.plat} : cette quantité est plus petite que les repas déjà commandés.")

    # Un plat retiré de la liste n'est plus visible, mais ses commandes restent.
    MenuDuJour.objects.filter(date=jour).exclude(plat_id__in=quantites).update(publie=False)
    return menu_publie(jour)
