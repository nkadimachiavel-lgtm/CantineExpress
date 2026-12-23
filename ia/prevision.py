"""Étape 5 de l'IA : prévoir les ventes d'un jour."""
import pandas as pd

from .evaluation import choisir_modele, predire
from .variables import preparer


def prevoir(ventes, jour, plats, examens=False, ferie=False):
    """
    ventes : le tableau des ventes passées ;
    jour   : le jour à prévoir ;
    plats  : la liste des (nom, prix) au menu ce jour-là.
    Renvoie (liste des prévisions, bilan du modèle).
    """
    # Sécurité : on enlève tout ce qui n'est pas strictement avant le jour prévu.
    dates = pd.to_datetime(ventes["date"])
    passe = ventes[dates < pd.Timestamp(jour)]
    bilan = choisir_modele(preparer(passe))

    # On ajoute une ligne par plat pour le jour à prévoir, avec une vente vide.
    demain = pd.DataFrame(
        [
            {
                "date": jour, "plat": nom, "prix": prix, "examens": examens, "ferie": ferie,
                "rupture": False, "quantite_vendue": float("nan"),
            }
            for nom, prix in plats
        ]
    )
    complet = preparer(pd.concat([passe, demain], ignore_index=True))
    a_prevoir = complet[(complet["date"] == pd.Timestamp(jour)) & complet["ventes_meme_jour"].notna()]
    if a_prevoir.empty:
        return [], bilan

    quantites = predire(bilan.modele, a_prevoir)
    resultats = [
        {
            "plat": ligne["plat"],
            "quantite_prevue": round(float(quantites[indice])),
            "moyenne_reference": round(float(ligne["ventes_meme_jour"])),
            "erreur_habituelle": round(bilan.erreurs_par_plat.get(ligne["plat"], bilan.erreur), 1),
            "modele": bilan.nom,
        }
        for indice, ligne in a_prevoir.iterrows()
    ]
    return resultats, bilan
