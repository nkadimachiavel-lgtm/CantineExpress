"""Étape 3 de l'IA : les modèles à comparer."""
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from .variables import COLONNES_NOMBRES, COLONNES_TEXTE

REFERENCE = "moyenne_reference"  # le nom donné à la simple moyenne


def _preparation():
    """
    Un modèle ne sait pas lire « Poulet à la moambé ». OneHotEncoder crée une
    colonne 0/1 par plat et par jour. handle_unknown="ignore" évite une panne
    si un nouveau plat arrive.
    """
    return ColumnTransformer(
        [("texte", OneHotEncoder(handle_unknown="ignore"), COLONNES_TEXTE)],
        remainder="passthrough",
    )


def modeles_a_comparer():
    """
    - Régression linéaire : additionne l'effet du plat, du jour, des examens...
      Simple et rapide.
    - Forêt aléatoire : 200 arbres de décision qui votent. Elle peut trouver
      des effets combinés, mais elle demande plus de données.
    """
    return {
        "regression_lineaire": make_pipeline(_preparation(), LinearRegression()),
        "foret_aleatoire": make_pipeline(
            _preparation(),
            # min_samples_leaf=5 : évite d'apprendre par cœur des cas isolés.
            RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42),
        ),
    }
