"""
Les cas difficiles des commandes.
Responsable : MATONDO Jemima Benie

Lancer : python manage.py test tests_equipe
Exemples à lire d'abord : cantine/tests.py et commandes/tests.py
"""
from unittest import skip

from django.test import TestCase


class CommandesTests(TestCase):
    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_dernier_plat(self):
        """Deux étudiants veulent le dernier plat : un seul l’obtient."""

    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_heure_complete(self):
        """Une heure complète refuse une nouvelle commande."""

    @skip("À faire")  # supprime cette ligne quand ton test est écrit
    def test_annulation_avant_et_apres(self):
        """Possible avant la préparation, refusée après."""
