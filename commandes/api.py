"""Les adresses techniques des commandes, pour l'étudiant."""
from django.http import JsonResponse

from cantine.outils import ErreurCantine, api, erreur, jour_de_service, lire_entier, lire_json

from . import services
from .models import Commande


def en_json(commande):
    """Décrit une commande sous une forme simple pour le front-end."""
    return {
        "id": commande.id,
        "code": commande.code,
        "date": commande.date.isoformat(),
        "creneau": f"{commande.creneau.heure:%H:%M}",
        "etat": commande.etat,
        "annulable": commande.annulable,
        "lignes": [
            {"plat": ligne.menu.plat.nom, "quantite": ligne.quantite, "prix": ligne.prix}
            for ligne in commande.lignes.select_related("menu__plat")
        ],
        "total": commande.total,
    }


def trouver_la_mienne(request, commande_id):
    """
    Cherche une commande SEULEMENT parmi celles de la personne connectée.
    Ainsi, changer le numéro dans l'adresse ne montre pas la commande d'un autre.
    """
    return Commande.objects.filter(id=commande_id, etudiant=request.user).first()


@api("GET")
def creneaux(request):
    """GET /api/creneaux : les heures de retrait et les places libres."""
    jour = jour_de_service()
    return JsonResponse(
        {
            "date": jour.isoformat(),
            "creneaux": [
                {"id": c.id, "heure": f"{c.heure:%H:%M}", "places": c.places_libres}
                for c in services.creneaux_ouverts(jour)
            ],
        }
    )


@api("POST", roles=["etudiant"])
def creer(request):
    """
    POST /api/commandes : crée une commande.
    Contenu attendu : {"creneau_id": 2, "lignes": [{"menu_id": 5, "quantite": 1}]}
    """
    contenu = lire_json(request)
    lignes = contenu.get("lignes")
    if not isinstance(lignes, list) or not all(isinstance(l, dict) for l in lignes):
        raise ErreurCantine("« lignes » doit être une liste.")
    quantites = {}
    for ligne in lignes:
        menu_id = lire_entier(ligne.get("menu_id"), "menu_id")
        # Si le même plat est envoyé deux fois, on additionne.
        quantites[menu_id] = quantites.get(menu_id, 0) + lire_entier(ligne.get("quantite"), "quantite")
    commande = services.reserver(request.user, lire_entier(contenu.get("creneau_id"), "creneau_id"), quantites)
    return JsonResponse(en_json(commande), status=201)


@api("GET", roles=["etudiant"])
def detail(request, commande_id):
    """GET /api/commandes/12 : l'état et le code de retrait."""
    commande = trouver_la_mienne(request, commande_id)
    return JsonResponse(en_json(commande)) if commande else erreur("Commande introuvable.", 404)


@api("POST", roles=["etudiant"])
def annuler(request, commande_id):
    """POST /api/commandes/12/annuler : possible seulement avant la préparation."""
    commande = trouver_la_mienne(request, commande_id)
    if commande is None:
        return erreur("Commande introuvable.", 404)
    return JsonResponse(en_json(services.annuler(commande)))
