"""L'adresse technique des avis."""
from django.http import JsonResponse

from cantine.outils import ErreurCantine, api, erreur, lire_entier, lire_json
from commandes.api import trouver_la_mienne
from commandes.models import Commande

from .models import Avis


@api("POST", roles=["etudiant"])
def donner(request, commande_id):
    """
    POST /api/commandes/12/avis : note un repas retiré.
    Contenu attendu : {"note": 4, "commentaire": "Très bon"}
    """
    commande = trouver_la_mienne(request, commande_id)
    if commande is None:
        return erreur("Commande introuvable.", 404)
    if commande.etat != Commande.Etat.RETIREE:
        raise ErreurCantine("Tu pourras noter ton repas après l'avoir retiré.")
    contenu = lire_json(request)
    note = lire_entier(contenu.get("note"), "note")
    commentaire = contenu.get("commentaire", "")
    if not 1 <= note <= 5:
        raise ErreurCantine("La note va de 1 à 5.")
    if not isinstance(commentaire, str) or len(commentaire) > 500:
        raise ErreurCantine("Le commentaire est limité à 500 caractères.")
    # Si l'étudiant change d'avis, on remplace l'ancien.
    avis, _ = Avis.objects.update_or_create(commande=commande, defaults={"note": note, "commentaire": commentaire})
    return JsonResponse({"note": avis.note, "commentaire": avis.commentaire}, status=201)
