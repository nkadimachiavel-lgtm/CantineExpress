"""Vérifie les règles des commandes. Lancer : python manage.py test commandes"""
from datetime import time, timedelta
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from cantine import fabrique
from cantine.outils import ErreurCantine

from .models import Commande
from .services import annuler, changer_etat, reserver


class ReservationTests(TestCase):
    def setUp(self):  # exécuté avant chaque test
        self.awa = fabrique.compte()
        self.menu = fabrique.menu(quantite=3)
        self.creneau = fabrique.creneau(capacite=5)

    def test_une_commande_reserve_les_plats_et_la_place(self):
        commande = reserver(self.awa, self.creneau.id, {self.menu.id: 2})
        self.menu.refresh_from_db()
        self.creneau.refresh_from_db()
        self.assertEqual((self.menu.reste, self.creneau.places_prises), (1, 2))
        self.assertEqual((commande.etat, commande.total), ("confirmee", 3000))
        self.assertRegex(commande.code, r"^[A-Z]\d\d$")

    def test_le_dernier_plat_n_est_pas_vendu_deux_fois(self):
        reserver(self.awa, self.creneau.id, {self.menu.id: 3})
        with self.assertRaisesMessage(ErreurCantine, "Il ne reste pas assez"):
            reserver(self.awa, self.creneau.id, {self.menu.id: 1})
        self.assertEqual(Commande.objects.count(), 1)

    def test_un_creneau_complet_refuse_et_rend_les_plats(self):
        petit = fabrique.creneau(capacite=1, heure=time(12, 30))
        with self.assertRaisesMessage(ErreurCantine, "complète"):
            reserver(self.awa, petit.id, {self.menu.id: 2})
        self.menu.refresh_from_db()
        self.assertEqual(self.menu.reste, 3)  # rien n'est réservé à moitié

    def test_une_boisson_ne_prend_pas_de_place(self):
        jus = fabrique.menu(nom="Jus", type_="boisson")
        reserver(self.awa, self.creneau.id, {jus.id: 2})
        self.creneau.refresh_from_db()
        self.assertEqual(self.creneau.places_prises, 0)

    def test_panier_vide_ou_quantite_impossible(self):
        for quantites in ({}, {self.menu.id: 0}, {self.menu.id: -1}, {self.menu.id: 11}):
            with self.subTest(quantites=quantites), self.assertRaises(ErreurCantine):
                reserver(self.awa, self.creneau.id, quantites)

    def test_menu_d_un_autre_jour_ou_non_publie(self):
        autre = fabrique.menu(nom="Autre", jour=fabrique.demain() + timedelta(days=1))
        with self.assertRaises(ErreurCantine):
            reserver(self.awa, self.creneau.id, {autre.id: 1})
        self.menu.publie = False
        self.menu.save()
        with self.assertRaises(ErreurCantine):
            reserver(self.awa, self.creneau.id, {self.menu.id: 1})

    def test_un_creneau_passe_est_refuse(self):
        hier = timezone.localdate() - timedelta(days=1)
        with self.assertRaisesMessage(ErreurCantine, "plus disponible"):
            reserver(self.awa, fabrique.creneau(jour=hier).id, {self.menu.id: 1})

    def test_le_prix_de_l_ancienne_commande_ne_change_pas(self):
        commande = reserver(self.awa, self.creneau.id, {self.menu.id: 1})
        self.menu.plat.prix = 9999
        self.menu.plat.save()
        self.assertEqual(Commande.objects.get(id=commande.id).total, 1500)

    def test_un_code_deja_pris_est_remplace(self):
        # On force le hasard : A01, puis encore A01, puis A02.
        with patch("commandes.services.secrets.choice", return_value="A"), patch(
            "commandes.services.secrets.randbelow", side_effect=[1, 1, 2]
        ):
            codes = [reserver(self.awa, self.creneau.id, {self.menu.id: 1}).code for _ in range(2)]
        self.assertEqual(codes, ["A01", "A02"])


class EtatTests(TestCase):
    def setUp(self):
        self.menu = fabrique.menu(quantite=3)
        self.creneau = fabrique.creneau()
        self.commande = reserver(fabrique.compte(), self.creneau.id, {self.menu.id: 2})

    def test_annuler_rend_les_plats_une_seule_fois(self):
        annuler(self.commande)
        with self.assertRaises(ErreurCantine):
            annuler(self.commande)
        self.menu.refresh_from_db()
        self.creneau.refresh_from_db()
        self.assertEqual((self.menu.reste, self.creneau.places_prises), (3, 0))

    def test_pas_d_annulation_apres_le_debut(self):
        changer_etat(self.commande, "en_preparation")
        with self.assertRaisesMessage(ErreurCantine, "ne peut plus être annulée"):
            annuler(self.commande)

    def test_les_etapes_se_suivent(self):
        for etat in ("en_preparation", "prete", "retiree"):
            changer_etat(self.commande, etat)
        self.assertIsNotNone(self.commande.commencee_le)
        self.assertIsNotNone(self.commande.retiree_le)

    def test_on_ne_saute_pas_une_etape(self):
        for etat in ("prete", "retiree", "confirmee", "n'importe quoi", None):
            with self.subTest(etat=etat), self.assertRaises(ErreurCantine):
                changer_etat(self.commande, etat)
