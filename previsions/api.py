"""L'adresse technique des prévisions, pour l'écran de la gérante."""
from django.http import JsonResponse

from cantine.outils import api, lire_date

from .models import Prevision


@api("GET", roles=["gerante"])
def du_jour(request, jour):
    """GET /api/previsions/2027-01-14 : la prévision de chaque plat."""
    previsions = Prevision.objects.filter(date=lire_date(jour)).select_related("plat")
    return JsonResponse(
        {
            "date": jour,
            "previsions": [
                {
                    "plat_id": p.plat_id,
                    "plat": p.plat.nom,
                    "quantite_prevue": p.quantite_prevue,
                    "moyenne_reference": p.moyenne_reference,
                    "erreur_habituelle": p.erreur_habituelle,
                    "modele": p.modele,
                    "donnees_essai": p.donnees_essai,
                }
                for p in previsions
            ],
        }
    )
