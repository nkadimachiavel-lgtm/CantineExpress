"""
Étape 1 de l'IA : préparer les colonnes que le modèle va lire.

RÈGLE D'OR : pour prévoir jeudi, on n'utilise que ce qui était connu AVANT
jeudi. Sinon le modèle « triche » : il paraît très bon chez nous, puis il se
trompe dans la vraie vie.
"""
import pandas as pd

# Les colonnes lues par le modèle, séparées en deux familles.
COLONNES_TEXTE = ["plat", "jour_semaine"]
COLONNES_NOMBRES = ["prix", "examens", "ferie", "ventes_meme_jour"]
COLONNES = COLONNES_TEXTE + COLONNES_NOMBRES
CIBLE = "quantite_vendue"  # ce que l'on veut prévoir


def preparer(ventes):
    """Ajoute « jour_semaine » et « ventes_meme_jour » au tableau des ventes."""
    tableau = ventes.copy()
    tableau["date"] = pd.to_datetime(tableau["date"])
    tableau = tableau.sort_values(["plat", "date"]).reset_index(drop=True)
    tableau["jour_semaine"] = tableau["date"].dt.dayofweek  # 0 = lundi, 6 = dimanche

    # Si un plat était épuisé, on ne connaît pas la vraie demande : on ne
    # compte pas ce jour dans les moyennes (where le remplace par un vide).
    fiables = tableau[CIBLE].astype("float64").where(~tableau["rupture"].astype(bool))

    # Moyenne des 4 derniers mêmes jours (les 4 derniers jeudis, par exemple).
    # shift(1) décale d'une ligne : le jour à prévoir n'est jamais compté.
    meme_jour = fiables.groupby([tableau["plat"], tableau["jour_semaine"]]).transform(
        lambda serie: serie.shift(1).rolling(4, min_periods=1).mean()
    )
    # Pas encore de jeudi connu ? On prend la moyenne passée du plat.
    moyenne_plat = fiables.groupby(tableau["plat"]).transform(
        lambda serie: serie.shift(1).expanding(min_periods=1).mean()
    )
    tableau["ventes_meme_jour"] = meme_jour.fillna(moyenne_plat)
    # Le modèle lit des nombres : vrai devient 1, faux devient 0.
    tableau["examens"] = tableau["examens"].astype(int)
    tableau["ferie"] = tableau["ferie"].astype(int)
    return tableau


def lignes_utilisables(tableau):
    """Garde les lignes où la vraie demande et la moyenne passée sont connues."""
    return tableau[~tableau["rupture"].astype(bool) & tableau["ventes_meme_jour"].notna()]
