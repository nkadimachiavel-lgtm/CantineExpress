"""
Étape 4 de l'IA : mesurer les erreurs, puis choisir.

La MAE (erreur absolue moyenne) répond à une question simple :
« en moyenne, de combien de repas se trompe-t-on pour un plat ? »
"""
from dataclasses import dataclass, field

import pandas as pd

from .decoupage import separer_par_date
from .modeles import REFERENCE, modeles_a_comparer
from .variables import CIBLE, COLONNES, lignes_utilisables


@dataclass
class Bilan:
    """Tout ce qu'il faut savoir sur le choix du modèle."""

    nom: str                 # le modèle retenu
    modele: object           # le modèle entraîné (None pour la simple moyenne)
    erreur: float            # son erreur sur les jours de test
    erreur_reference: float  # l'erreur de la simple moyenne sur les mêmes jours
    erreurs_par_plat: dict = field(default_factory=dict)


def mae(vraies, prevues):
    return float((vraies - prevues).abs().mean())


def predire(modele, tableau):
    """La prévision du modèle, ou la simple moyenne si modele est None."""
    if modele is None:
        return tableau["ventes_meme_jour"]
    # clip(0) : on ne prépare jamais un nombre négatif de repas.
    return pd.Series(modele.predict(tableau[COLONNES]), index=tableau.index).clip(lower=0)


def choisir_modele(tableau):
    """Compare les modèles et garde le meilleur, seulement s'il bat la moyenne."""
    utiles = lignes_utilisables(tableau)
    entrainement, validation, test = separer_par_date(utiles)

    # 1. Chaque modèle apprend sur le passé, puis il est noté sur la validation.
    notes = {}
    for nom, modele in modeles_a_comparer().items():
        modele.fit(entrainement[COLONNES], entrainement[CIBLE])
        notes[nom] = mae(validation[CIBLE], predire(modele, validation))
    nom = min(notes, key=notes.get)  # la plus petite erreur gagne

    # 2. Le gagnant apprend aussi la validation, puis passe l'examen final.
    modele = modeles_a_comparer()[nom]
    connus = pd.concat([entrainement, validation])
    modele.fit(connus[COLONNES], connus[CIBLE])
    erreur = mae(test[CIBLE], predire(modele, test))
    erreur_reference = mae(test[CIBLE], predire(None, test))

    # 3. S'il ne fait pas mieux que la simple moyenne, on garde la moyenne.
    if erreur >= erreur_reference:
        nom, modele, erreur = REFERENCE, None, erreur_reference

    ecarts = (test[CIBLE] - predire(modele, test)).abs()
    par_plat = ecarts.groupby(test["plat"]).mean().to_dict()

    # 4. Avant de prévoir demain, le modèle retenu apprend avec TOUTES les données.
    if modele is not None:
        modele = modeles_a_comparer()[nom]
        modele.fit(utiles[COLONNES], utiles[CIBLE])
    return Bilan(nom, modele, erreur, erreur_reference, par_plat)
