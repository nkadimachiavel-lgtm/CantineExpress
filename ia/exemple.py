"""
Des ventes INVENTÉES, pour essayer l'IA avant d'avoir de vraies ventes.

Ce petit générateur sert seulement à vérifier que le programme fonctionne.
Les données d'essai de l'équipe Données (donnees/generer_ventes.py) seront
plus réalistes et pourront le remplacer.
"""
from datetime import timedelta

import numpy as np
import pandas as pd

# Du lundi au dimanche : 1.0 = une journée normale.
FORCE_DU_JOUR = [1.05, 1.0, 1.1, 0.95, 0.9, 0.4, 0.3]
SEMAINES = 16


def ventes_inventees(plats, dernier_jour):
    """« plats » est une liste de (nom, prix). Renvoie un tableau au format commun."""
    # Une graine fixe : tout le monde obtient exactement les mêmes nombres.
    hasard = np.random.default_rng(42)
    lignes = []
    for ecart in range(SEMAINES * 7, 0, -1):
        jour = dernier_jour - timedelta(days=ecart)
        examens = (ecart // 7) % 8 == 3  # une semaine d'examens de temps en temps
        for rang, (nom, prix) in enumerate(plats):
            base = 60 - 6 * (rang % 6)
            attendu = base * FORCE_DU_JOUR[jour.weekday()] * (0.8 if examens else 1.0)
            lignes.append(
                {
                    "date": jour,
                    "plat": nom,
                    "prix": prix,
                    "examens": examens,
                    "ferie": False,
                    "rupture": False,
                    "quantite_vendue": int(hasard.poisson(attendu)),
                }
            )
    return pd.DataFrame(lignes)
