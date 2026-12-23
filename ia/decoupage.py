"""
Étape 2 de l'IA : séparer les données par date.

  |---- entraînement (70 %) ----|-- validation (15 %) --|-- test (15 %) --|
  passé                                                              récent

- entraînement : le modèle apprend ;
- validation   : on compare les modèles et on choisit ;
- test         : on mesure l'erreur du modèle choisi, sur des jours jamais vus.

On ne mélange jamais au hasard : dans la vraie vie, on prévoit toujours l'avenir.
"""


def separer_par_date(tableau):
    jours = sorted(tableau["date"].unique())
    if len(jours) < 10:
        raise ValueError("Il faut au moins 10 jours de ventes pour entraîner un modèle.")
    debut_validation = jours[int(len(jours) * 0.70)]
    debut_test = jours[int(len(jours) * 0.85)]
    entrainement = tableau[tableau["date"] < debut_validation]
    validation = tableau[(tableau["date"] >= debut_validation) & (tableau["date"] < debut_test)]
    test = tableau[tableau["date"] >= debut_test]
    return entrainement, validation, test
