"""
Les graphiques de la gérante, avec Matplotlib.
Responsable : NGOUISSANI Amos Sayez

À FAIRE :
  1. tracer les ventes par plat ;
  2. tracer le prévu et le vendu ;
  3. donner les graphiques au front-end.

Le format du tableau est expliqué dans docs/FORMAT_DES_VENTES.md.
"""
import pandas as pd


def graphique_ventes_par_plat(ventes: pd.DataFrame, fichier: str) -> None:
    """Enregistre l’image dans « fichier » (par exemple donnees/sorties/ventes.png)."""
    # Écris ton code ici, puis supprime la ligne ci-dessous.
    raise NotImplementedError("À faire")


def graphique_prevu_vendu(tableau: pd.DataFrame, fichier: str) -> None:
    """tableau contient les colonnes : date, quantite_prevue, quantite_vendue."""
    # Écris ton code ici, puis supprime la ligne ci-dessous.
    raise NotImplementedError("À faire")
