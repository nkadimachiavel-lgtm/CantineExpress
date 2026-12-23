"""
Le panier de l'étudiant.

Il est gardé dans la session (la mémoire du site pour ce visiteur), sous la
forme {"5": 2} : deux portions du menu numéro 5. Rien n'est réservé tant que
l'étudiant n'a pas confirmé.
"""
from django.conf import settings

from cantine.outils import ErreurCantine
from menu.models import MenuDuJour

CLE = "panier"


def lire(request):
    return request.session.get(CLE, {})


def ajouter(request, menu_id, quantite):
    panier = lire(request)
    nouvelle = panier.get(str(menu_id), 0) + quantite
    if quantite < 1 or nouvelle > settings.CANTINE_QUANTITE_MAX:
        raise ErreurCantine(f"Choisis entre 1 et {settings.CANTINE_QUANTITE_MAX} portions par plat.")
    panier[str(menu_id)] = nouvelle
    request.session[CLE] = panier


def retirer(request, menu_id):
    panier = lire(request)
    panier.pop(str(menu_id), None)
    request.session[CLE] = panier


def vider(request):
    request.session.pop(CLE, None)


def quantites(request):
    """Le format attendu par commandes.services.reserver."""
    return {int(menu_id): quantite for menu_id, quantite in lire(request).items()}


def detail(request, jour):
    """Les lignes du panier et le total, prêts à être affichés."""
    panier = lire(request)
    menus = MenuDuJour.objects.filter(id__in=panier, date=jour, publie=True).select_related("plat")
    lignes = [
        {"menu": m, "quantite": panier[str(m.id)], "sous_total": m.plat.prix * panier[str(m.id)]} for m in menus
    ]
    return lignes, sum(ligne["sous_total"] for ligne in lignes)
