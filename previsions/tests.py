"""Vérifie la collecte des ventes et le programme du soir."""
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from cantine import fabrique
from commandes.services import annuler, reserver

from .models import Prevision, VenteDuJour
from .services import collecter_ventes


class PrevisionsTests(TestCase):
    def test_la_collecte_ignore_les_annulations_et_ne_compte_pas_double(self):
        menu, creneau, awa = fabrique.menu(quantite=5), fabrique.creneau(), fabrique.compte()
        reserver(awa, creneau.id, {menu.id: 3})
        annuler(reserver(awa, creneau.id, {menu.id: 2}))
        for _ in range(2):  # relancer ne change rien
            collecter_ventes(menu.date)
        vente = VenteDuJour.objects.get()
        self.assertEqual((vente.quantite_vendue, vente.rupture), (3, False))

    def test_la_collecte_note_la_rupture_et_un_plat_sans_vente(self):
        epuise, creneau = fabrique.menu("Un", quantite=2), fabrique.creneau()
        fabrique.menu("Deux")
        reserver(fabrique.compte(), creneau.id, {epuise.id: 2})
        collecter_ventes(epuise.date)
        ventes = {v.plat.nom: (v.quantite_vendue, v.rupture) for v in VenteDuJour.objects.all()}
        self.assertEqual(ventes, {"Un": (2, True), "Deux": (0, False)})

    def test_le_programme_du_soir(self):
        fabrique.menu("Moambé")
        fabrique.menu("Saka-saka")
        sortie = StringIO()
        call_command("lancer_ia", stdout=sortie)
        self.assertEqual(Prevision.objects.filter(date=fabrique.demain(), donnees_essai=True).count(), 2)
        self.assertIn("Chaque plat a une prévision", sortie.getvalue())

        # La gérante voit la prévision, avec l'avertissement « données d'essai ».
        self.client.force_login(fabrique.compte("mireille", "gerante"))
        reponse = self.client.get(f"/api/previsions/{fabrique.demain().isoformat()}").json()
        self.assertTrue(reponse["previsions"][0]["donnees_essai"])
