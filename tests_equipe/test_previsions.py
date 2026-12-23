"""
Le contrôle des prévisions de l’IA.
Responsable : MOUANDA Drel Morel

Lancer : python manage.py test tests_equipe
Exemples à lire d'abord : cantine/tests.py et commandes/tests.py
"""
from unittest import skip

from django.test import TestCase


class PrevisionsTests(TestCase):
    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_chaque_plat_a_une_prevision(self):
        """Après « lancer_ia », aucun plat du menu n’est oublié."""

    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_aucune_quantite_impossible(self):
        """Aucune quantité négative, ni beaucoup trop grande."""
