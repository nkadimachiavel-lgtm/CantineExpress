"""Vérifie les règles du menu. Lancer : python manage.py test menu"""
from django.test import TestCase

from cantine import fabrique
from cantine.outils import ErreurCantine
from commandes.services import reserver

from .services import menu_publie, publier_menu


class PublierTests(TestCase):
    def test_changer_la_quantite_garde_les_ventes(self):
        menu = fabrique.menu(quantite=10)
        reserver(fabrique.compte(), fabrique.creneau().id, {menu.id: 4})
        publier_menu(menu.date, {menu.plat_id: 15})
        menu.refresh_from_db()
        self.assertEqual((menu.quantite, menu.reste), (15, 11))
        # On ne peut pas descendre sous les 4 repas déjà commandés.
        with self.assertRaises(ErreurCantine):
            publier_menu(menu.date, {menu.plat_id: 3})

    def test_un_plat_retire_n_est_plus_visible(self):
        un, deux = fabrique.menu("Un"), fabrique.menu("Deux")
        publier_menu(un.date, {un.plat_id: 10})
        self.assertEqual([m.plat.nom for m in menu_publie(un.date)], ["Un"])

    def test_plat_inconnu(self):
        with self.assertRaises(ErreurCantine):
            publier_menu(fabrique.demain(), {999: 5})
