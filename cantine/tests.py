"""Vérifie toutes les adresses techniques et les droits de chaque rôle."""
from django.test import TestCase
from unittest.mock import patch

from cantine import fabrique
from commandes.models import Commande


class ApiTests(TestCase):
    def setUp(self):
        # Pour les tests, le jour de service est toujours demain.
        for module in ("menu.api", "commandes.api", "cuisine.api", "pages.views"):
            faux = patch(f"{module}.jour_de_service", fabrique.demain)
            faux.start()
            self.addCleanup(faux.stop)
        self.etudiant = fabrique.compte("awa")
        self.cuisinier = fabrique.compte("paul", "cuisinier")
        self.gerante = fabrique.compte("mireille", "gerante")
        self.menu = fabrique.menu()
        self.creneau = fabrique.creneau()

    def envoyer(self, adresse, contenu=None, methode="post"):
        return getattr(self.client, methode)(adresse, contenu or {}, content_type="application/json")

    def commander(self):
        self.client.force_login(self.etudiant)
        contenu = {"creneau_id": self.creneau.id, "lignes": [{"menu_id": self.menu.id, "quantite": 1}]}
        return self.envoyer("/api/commandes", contenu)

    def test_le_trajet_complet(self):
        self.assertEqual(self.client.get("/api/menu").json()["plats"][0]["reste"], 10)
        self.assertEqual(self.client.get("/api/creneaux").json()["creneaux"][0]["heure"], "12:20")
        reponse = self.commander()
        self.assertEqual(reponse.status_code, 201)
        numero = reponse.json()["id"]

        self.client.force_login(self.cuisinier)
        self.assertEqual(len(self.client.get("/api/cuisine/commandes").json()["commandes"]), 1)
        for etat in ("en_preparation", "prete", "retiree"):
            self.assertEqual(self.envoyer(f"/api/commandes/{numero}/etat", {"etat": etat}).status_code, 200)

        self.client.force_login(self.etudiant)
        self.assertEqual(self.client.get(f"/api/commandes/{numero}").json()["etat"], "retiree")
        self.assertEqual(self.envoyer(f"/api/commandes/{numero}/avis", {"note": 5}).status_code, 201)
        self.assertEqual(self.envoyer(f"/api/commandes/{numero}/avis", {"note": 6}).status_code, 400)

    def test_chacun_reste_dans_son_role(self):
        numero = self.commander().json()["id"]
        # L'étudiant ne touche ni à la cuisine, ni au menu, ni aux prévisions.
        self.assertEqual(self.client.get("/api/cuisine/commandes").status_code, 403)
        self.assertEqual(self.envoyer(f"/api/commandes/{numero}/etat", {"etat": "prete"}).status_code, 403)
        self.assertEqual(self.envoyer("/api/menus/2027-01-14", {"plats": []}, "put").status_code, 403)
        self.assertEqual(self.client.get("/api/previsions/2027-01-14").status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(f"/api/commandes/{numero}").status_code, 401)

    def test_on_ne_voit_pas_la_commande_d_un_autre(self):
        numero = self.commander().json()["id"]
        self.client.force_login(fabrique.compte("curieux"))
        self.assertEqual(self.client.get(f"/api/commandes/{numero}").status_code, 404)
        self.assertEqual(self.envoyer(f"/api/commandes/{numero}/annuler").status_code, 404)
        self.assertEqual(self.client.get(f"/suivi/{numero}/").status_code, 404)
        self.assertEqual(Commande.objects.get().etat, "confirmee")

    def test_un_contenu_faux_donne_une_erreur_claire(self):
        self.client.force_login(self.etudiant)
        for contenu in ("pas du json", "[1]", '{"lignes": 3}', '{"lignes": [1]}', '{"lignes": [{"menu_id": "a"}]}',
                        '{"creneau_id": null, "lignes": []}', '{"creneau_id": 1, "lignes": [{"menu_id": 1, "quantite": true}]}'):
            with self.subTest(contenu=contenu):
                reponse = self.client.post("/api/commandes", contenu, content_type="application/json")
                self.assertEqual(reponse.status_code, 400)
                self.assertIn("erreur", reponse.json())
        self.assertEqual(self.client.get("/api/commandes").status_code, 405)

    def test_publier_le_menu(self):
        self.client.force_login(self.gerante)
        adresse = f"/api/menus/{fabrique.demain().isoformat()}"
        contenu = {"plats": [{"plat_id": self.menu.plat_id, "quantite": 25}]}
        self.assertEqual(self.envoyer(adresse, contenu, "put").json()["plats"][0]["reste"], 25)
        self.assertEqual(self.envoyer("/api/menus/demain", contenu, "put").status_code, 400)

    def test_le_site_page_par_page(self):
        """Le même trajet, mais par les pages et les formulaires."""
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get(f"/plat/{self.menu.id}/").status_code, 200)
        self.client.post("/panier/ajouter/", {"menu_id": self.menu.id, "quantite": 2})
        self.assertContains(self.client.get("/panier/"), "3000")
        self.assertRedirects(self.client.get("/heure/"), "/compte/connexion/?next=/heure/")
        self.client.force_login(self.etudiant)  # se connecter garde le panier
        self.client.post("/panier/ajouter/", {"menu_id": self.menu.id, "quantite": 2})
        self.assertEqual(self.client.get("/heure/").status_code, 200)
        self.client.post("/heure/", {"creneau_id": self.creneau.id})
        commande = Commande.objects.get()
        self.assertContains(self.client.get(f"/suivi/{commande.id}/"), commande.code)
        self.assertEqual(self.client.get("/cuisine/").status_code, 403)

        self.client.force_login(self.cuisinier)
        self.assertRedirects(self.client.get("/"), "/cuisine/")
        self.assertContains(self.client.get("/cuisine/colonnes/"), commande.code)
        self.client.post(f"/cuisine/{commande.id}/avancer/", {"etat": "en_preparation"})
        commande.refresh_from_db()
        self.assertEqual(commande.etat, "en_preparation")

        self.client.force_login(self.gerante)
        self.assertEqual(self.client.get("/gerante/").status_code, 200)
        self.client.post("/gerante/", {f"quantite_{self.menu.plat_id}": "30"})
        self.menu.refresh_from_db()
        self.assertEqual(self.menu.quantite, 30)

    def test_l_inscription_ne_donne_jamais_un_role_puissant(self):
        self.client.post("/compte/inscription/", {
            "username": "nouveau", "first_name": "N", "last_name": "N", "role": "gerante",
            "password1": "un-bon-secret-27", "password2": "un-bon-secret-27",
        })
        from comptes.models import Utilisateur

        self.assertEqual(Utilisateur.objects.get(username="nouveau").role, "etudiant")
