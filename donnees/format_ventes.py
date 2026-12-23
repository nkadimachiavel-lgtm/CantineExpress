"""
Le format commun des ventes, et sa vérification.
Responsable : NGAMBALI George Emmanuel (chef de branche)

À FAIRE :
  1. fixer le format du tableau avec le professeur ;
  2. répartir le travail de l’équipe ;
  3. vérifier le tableau final.

Le format du tableau est expliqué dans docs/FORMAT_DES_VENTES.md.
"""
import pandas as pd

# Les colonnes obligatoires. Ne pas changer sans en parler au professeur : l’IA les lit.
COLONNES = ["date", "plat", "prix", "examens", "ferie", "rupture", "quantite_vendue"]


def verifier(ventes: pd.DataFrame) -> list[str]:
    """Renvoie la liste des problèmes trouvés. Liste vide = le tableau est bon."""
    # Écris ton code ici, puis supprime la ligne ci-dessous.
    raise NotImplementedError("À faire")
