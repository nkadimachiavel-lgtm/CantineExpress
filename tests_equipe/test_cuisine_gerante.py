"""
Les écrans de la cuisine et de la gérante.
Responsable : KOKOLO Benjamin

Lancer : python manage.py test tests_equipe
Exemples à lire d'abord : cantine/tests.py et commandes/tests.py
"""
from unittest import skip

from django.test import TestCase


class CuisineGeranteTests(TestCase):
    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_ordre_des_commandes(self):
        """Les commandes sont rangées par heure de retrait."""

    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_publication_du_menu(self):
        """Un menu publié est visible par les étudiants."""

    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_pages_interdites_aux_etudiants(self):
        """Un étudiant ne voit ni la cuisine, ni la page de la gérante."""
