"""
Le trajet complet, du choix du plat au retrait.
Responsable : BISSOUMOUNOU Louange (chef de branche)

Lancer : python manage.py test tests_equipe
Exemples à lire d'abord : cantine/tests.py et commandes/tests.py
"""
from unittest import skip

from django.test import TestCase


class ParcoursTests(TestCase):
    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_du_menu_au_retrait(self):
        """Un étudiant commande, la cuisine prépare, l’étudiant retire."""
