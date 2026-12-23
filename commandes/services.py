"""
Les règles des commandes : la partie la plus importante du back-end.

LE PROBLÈME À RÉSOUDRE : il reste 1 plat et deux étudiants commandent en même
temps. Si l'on fait « je lis le reste, puis j'enlève 1 », les deux lisent « 1 »
et le plat est vendu deux fois.

NOTRE SOLUTION : on demande tout à la base en UNE seule opération :
    « enlève 1, SEULEMENT s'il en reste au moins 1 ».
La base traite les demandes l'une après l'autre. La première réussit, la
seconde ne modifie aucune ligne : on sait alors que le plat est épuisé.
"""
import secrets

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from cantine.outils import ErreurCantine
from menu.models import MenuDuJour, Plat

from .models import Commande, Creneau, LigneCommande

Etat = Commande.Etat

# Les passages autorisés. On ne peut pas sauter une étape ni revenir en arrière.
ETAPE_SUIVANTE = {
    Etat.CONFIRMEE: Etat.EN_PREPARATION,
    Etat.EN_PREPARATION: Etat.PRETE,
    Etat.PRETE: Etat.RETIREE,
}
# Pour chaque état, l'heure à noter.
HEURE_A_NOTER = {
    Etat.EN_PREPARATION: "commencee_le",
    Etat.PRETE: "prete_le",
    Etat.RETIREE: "retiree_le",
}

LETTRES = "ABCDEFGHJKLMNPQRSTUVWXYZ"  # sans I ni O, que l'on confond avec 1 et 0


def creneaux_ouverts(jour):
    """Les heures de retrait d'un jour qui ne sont pas encore passées."""
    return [c for c in Creneau.objects.filter(date=jour) if not c.est_passe]


@transaction.atomic  # si une étape échoue, tout est annulé : rien n'est réservé à moitié
def reserver(etudiant, creneau_id, quantites):
    """
    Crée une commande. « quantites » est un dictionnaire {id du menu: quantité}.
    Renvoie la commande, ou lève une ErreurCantine avec un message clair.
    """
    if not quantites:
        raise ErreurCantine("Le panier est vide.")
    for quantite in quantites.values():
        if not 1 <= quantite <= settings.CANTINE_QUANTITE_MAX:
            raise ErreurCantine(f"Choisis entre 1 et {settings.CANTINE_QUANTITE_MAX} portions par plat.")

    creneau = Creneau.objects.filter(id=creneau_id).first()
    if creneau is None or creneau.est_passe:
        raise ErreurCantine("Cette heure de retrait n'est plus disponible.")

    # Étape 1 : réserver les plats. On les traite toujours dans le même ordre,
    # pour que deux commandes ne s'attendent jamais l'une l'autre.
    lignes, nombre_de_repas = [], 0
    for menu_id, quantite in sorted(quantites.items()):
        menu = (
            MenuDuJour.objects.select_related("plat")
            .filter(id=menu_id, date=creneau.date, publie=True)
            .first()
        )
        if menu is None:
            raise ErreurCantine("Un des plats n'est pas au menu ce jour-là.")
        reserve = MenuDuJour.objects.filter(id=menu_id, publie=True, reste__gte=quantite).update(
            reste=F("reste") - quantite
        )
        if not reserve:
            raise ErreurCantine(f"Il ne reste pas assez de « {menu.plat} ».")
        lignes.append(LigneCommande(menu=menu, quantite=quantite, prix=menu.plat.prix))
        # Une boisson ne demande pas de travail à la cuisine : elle ne prend pas de place.
        if menu.plat.type == Plat.Type.PLAT:
            nombre_de_repas += quantite

    # Étape 2 : réserver la place dans le créneau, avec la même méthode.
    place = Creneau.objects.filter(
        id=creneau.id, places_prises__lte=F("capacite") - nombre_de_repas
    ).update(places_prises=F("places_prises") + nombre_de_repas)
    if not place:
        raise ErreurCantine("Cette heure est complète. Choisis une autre heure.")

    # Étape 3 : enregistrer la commande et ses lignes.
    commande = _creer_avec_code(etudiant, creneau)
    for ligne in lignes:
        ligne.commande = commande
    LigneCommande.objects.bulk_create(lignes)
    return commande


def _creer_avec_code(etudiant, creneau):
    """Crée la commande avec un code de retrait libre, comme « B47 »."""
    for _ in range(50):
        code = f"{secrets.choice(LETTRES)}{secrets.randbelow(100):02d}"
        try:
            # Ce petit bloc permet de réessayer si le code est déjà pris.
            with transaction.atomic():
                return Commande.objects.create(etudiant=etudiant, creneau=creneau, date=creneau.date, code=code)
        except IntegrityError:
            continue
    raise ErreurCantine("Impossible de créer un code de retrait. Réessaie.")


@transaction.atomic
def annuler(commande):
    """Annule une commande si la cuisine n'a pas commencé, et remet les plats en vente."""
    # Même méthode : on annule SEULEMENT si l'état est encore « confirmée ».
    # Deux clics sur « Annuler » ne rendent donc pas les plats deux fois.
    change = Commande.objects.filter(id=commande.id, etat=Etat.CONFIRMEE).update(etat=Etat.ANNULEE)
    if not change:
        raise ErreurCantine("La cuisine a commencé : la commande ne peut plus être annulée.")

    nombre_de_repas = 0
    for ligne in commande.lignes.select_related("menu__plat").order_by("menu_id"):
        MenuDuJour.objects.filter(id=ligne.menu_id).update(reste=F("reste") + ligne.quantite)
        if ligne.menu.plat.type == Plat.Type.PLAT:
            nombre_de_repas += ligne.quantite
    Creneau.objects.filter(id=commande.creneau_id).update(places_prises=F("places_prises") - nombre_de_repas)
    commande.refresh_from_db()
    return commande


def changer_etat(commande, nouvel_etat):
    """Fait avancer une commande d'une étape, et note l'heure."""
    if ETAPE_SUIVANTE.get(commande.etat) != nouvel_etat:
        raise ErreurCantine("Ce changement d'état n'est pas possible.")
    change = Commande.objects.filter(id=commande.id, etat=commande.etat).update(
        etat=nouvel_etat, **{HEURE_A_NOTER[nouvel_etat]: timezone.now()}
    )
    if not change:
        # Quelqu'un d'autre a modifié la commande entre-temps.
        raise ErreurCantine("La commande vient de changer. Recharge la page.")
    commande.refresh_from_db()
    return commande


def commandes_en_cuisine(jour):
    """Les commandes à traiter, rangées par heure de retrait."""
    return (
        Commande.objects.filter(date=jour, etat__in=[Etat.CONFIRMEE, Etat.EN_PREPARATION, Etat.PRETE])
        .select_related("creneau")
        .prefetch_related("lignes__menu__plat")
    )
