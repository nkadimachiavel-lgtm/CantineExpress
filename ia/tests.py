"""Vérifie l'IA. Lancer : python manage.py test ia"""
from datetime import date, timedelta

import pandas as pd
from django.test import SimpleTestCase

from .decoupage import separer_par_date
from .exemple import ventes_inventees
from .prevision import prevoir
from .variables import lignes_utilisables, preparer

PLATS = [("Moambé", 1500), ("Saka-saka", 1000)]
JOUR = date(2027, 1, 14)


class IaTests(SimpleTestCase):
    def setUp(self):
        self.ventes = ventes_inventees(PLATS, JOUR)

    def test_une_prevision_par_plat_jamais_negative(self):
        resultats, bilan = prevoir(self.ventes, JOUR, PLATS)
        self.assertEqual({r["plat"] for r in resultats}, {"Moambé", "Saka-saka"})
        self.assertTrue(all(r["quantite_prevue"] >= 0 for r in resultats))
        # Le modèle retenu ne fait jamais moins bien que la simple moyenne.
        self.assertLessEqual(bilan.erreur, bilan.erreur_reference)

    def test_l_ia_ne_regarde_pas_l_avenir(self):
        """Ajouter des ventes folles APRÈS le jour prévu ne doit rien changer."""
        avant, _ = prevoir(self.ventes, JOUR, PLATS)
        futur = self.ventes.tail(4).assign(date=JOUR + timedelta(days=2), quantite_vendue=99999)
        apres, _ = prevoir(pd.concat([self.ventes, futur]), JOUR, PLATS)
        self.assertEqual(avant, apres)

    def test_la_moyenne_n_utilise_que_le_passe(self):
        jeudis = [date(2027, 1, 7) + timedelta(weeks=i) for i in range(3)]
        ventes = pd.DataFrame({"date": jeudis, "plat": "A", "prix": 1, "examens": False, "ferie": False,
                               "rupture": [False, True, False], "quantite_vendue": [10, 1, 50]})
        moyennes = preparer(ventes)["ventes_meme_jour"].tolist()
        self.assertTrue(pd.isna(moyennes[0]))   # rien avant le premier jeudi
        self.assertEqual(moyennes[1:], [10, 10])  # le jour de rupture (1) est ignoré

    def test_le_decoupage_respecte_les_dates(self):
        a, b, c = separer_par_date(lignes_utilisables(preparer(self.ventes)))
        self.assertLess(a["date"].max(), b["date"].min())
        self.assertLess(b["date"].max(), c["date"].min())

    def test_un_plat_jamais_vendu_n_a_pas_de_prevision(self):
        resultats, _ = prevoir(self.ventes, JOUR, PLATS + [("Nouveau", 500)])
        self.assertNotIn("Nouveau", {r["plat"] for r in resultats})
