"""Les adresses techniques de la cuisine. Ce dossier utilise les tables de « commandes »."""
from django.http import JsonResponse

from cantine.outils import api, erreur, jour_de_service, lire_json
from commandes.api import en_json
from commandes.models import Commande
from commandes.services import changer_etat as faire_avancer
from commandes.services import commandes_en_cuisine


@api("GET", roles=["cuisinier"])
def liste(request):
    """GET /api/cuisine/commandes : les commandes du jour, rangées par heure."""
    jour = jour_de_service()
    return JsonResponse({"date": jour.isoformat(), "commandes": [en_json(c) for c in commandes_en_cuisine(jour)]})


@api("POST", roles=["cuisinier"])
def changer_etat(request, commande_id):
    """
    POST /api/commandes/12/etat : fait avancer la commande.
    Contenu attendu : {"etat": "en_preparation"}, puis "prete", puis "retiree".
    """
    commande = Commande.objects.filter(id=commande_id).first()
    if commande is None:
        return erreur("Commande introuvable.", 404)
    return JsonResponse(en_json(faire_avancer(commande, lire_json(request).get("etat"))))
