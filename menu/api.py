"""Les adresses techniques du menu."""
from django.http import JsonResponse

from cantine.outils import ErreurCantine, api, jour_de_service, lire_date, lire_entier, lire_json

from .services import menu_publie, publier_menu


def en_json(ligne):
    """Décrit une ligne du menu sous une forme simple pour le front-end."""
    plat = ligne.plat
    return {
        "id": ligne.id,  # c'est cet identifiant que l'on commande
        "plat_id": plat.id,
        "nom": plat.nom,
        "type": plat.type,
        "description": plat.description,
        "ingredients": plat.ingredients,
        "prix": plat.prix,
        "photo": plat.photo.url if plat.photo else None,
        "reste": ligne.reste,
        "epuise": ligne.epuise,
    }


@api("GET")
def menu_du_jour(request):
    """GET /api/menu : le menu affiché en ce moment. Pas besoin d'être connecté."""
    jour = jour_de_service()
    return JsonResponse({"date": jour.isoformat(), "plats": [en_json(m) for m in menu_publie(jour)]})


@api("PUT", roles=["gerante"])
def publier(request, jour):
    """
    PUT /api/menus/2027-01-14 : publie le menu.
    Contenu attendu : {"plats": [{"plat_id": 1, "quantite": 64}, ...]}
    """
    plats = lire_json(request).get("plats")
    if not isinstance(plats, list) or not all(isinstance(p, dict) for p in plats):
        raise ErreurCantine("« plats » doit être une liste.")
    quantites = {lire_entier(p.get("plat_id"), "plat_id"): lire_entier(p.get("quantite"), "quantite") for p in plats}
    lignes = publier_menu(lire_date(jour), quantites)
    return JsonResponse({"date": jour, "plats": [en_json(m) for m in lignes]})
