"""
Le programme que le professeur lance chaque soir.
Utilisation : python manage.py lancer_ia
              python manage.py lancer_ia --date 2027-01-14
"""
from datetime import date, timedelta

import pandas as pd
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from ia.exemple import ventes_inventees
from ia.prevision import prevoir
from menu.models import MenuDuJour, Plat
from previsions.services import collecter_ventes, enregistrer_previsions, historique, jours_speciaux

JOURS_MINIMUM = 28  # il faut 4 semaines de vraies ventes avant de s'y fier


class Command(BaseCommand):
    help = "Collecte les ventes, entraîne l'IA et prévoit les repas du lendemain."

    def add_arguments(self, parser):
        parser.add_argument("--date", type=date.fromisoformat, help="Le jour à prévoir. Par défaut : demain.")

    def bon(self, message):
        self.stdout.write(self.style.SUCCESS(f"[OK] {message}"))

    def attention(self, message):
        self.stdout.write(self.style.WARNING(f"[ATTENTION] {message}"))

    def handle(self, *args, **options):
        maintenant = timezone.localtime()
        jour = options["date"] or maintenant.date() + timedelta(days=1)

        # 1. Collecter les ventes. On reprend les 7 derniers jours : si le
        #    programme a été oublié un soir, le jour manqué est rattrapé.
        service_fini = maintenant.time() >= settings.CANTINE_FIN_SERVICE
        dernier = maintenant.date() if service_fini else maintenant.date() - timedelta(days=1)
        nombre = sum(collecter_ventes(dernier - timedelta(days=i)) for i in range(7))
        if nombre:
            self.bon(f"Ventes collectées jusqu'au {dernier} ({nombre} lignes sur 7 jours).")
        else:
            self.attention("Aucune vente à collecter sur les 7 derniers jours.")

        # 2. Savoir quels plats prévoir : ceux du menu, sinon tous les plats.
        plats = Plat.objects.filter(type=Plat.Type.PLAT)
        au_menu = MenuDuJour.objects.filter(date=jour).values("plat_id")
        if au_menu:
            plats = plats.filter(id__in=au_menu)
        plats = list(plats.values_list("nom", "prix"))
        if not plats:
            self.attention("Aucun plat dans la base. Lance d'abord : python manage.py creer_demo")
            return

        # 3. Choisir les données : les vraies ventes, ou les données d'essai.
        ventes = pd.DataFrame(historique())
        jours_connus = ventes["date"].nunique() if len(ventes) else 0
        essai = jours_connus < JOURS_MINIMUM
        if essai:
            self.attention(f"{jours_connus} jour(s) de vraies ventes sur {JOURS_MINIMUM} : l'IA utilise des données d'essai.")
            ventes = ventes_inventees(plats, jour)

        # 4. Entraîner, comparer, prévoir, enregistrer.
        examens, feries = jours_speciaux()
        resultats, bilan = prevoir(ventes, jour, plats, examens=jour in examens, ferie=jour in feries)
        enregistrer_previsions(jour, resultats, essai)
        self.bon(f"Modèle retenu : {bilan.nom}. Erreur : {bilan.erreur:.1f} repas par plat "
                 f"(simple moyenne : {bilan.erreur_reference:.1f}).")

        # 5. Contrôler, comme dans la liste « Chaque soir, je fais le point ».
        manquants = {nom for nom, _ in plats} - {r["plat"] for r in resultats}
        if manquants:
            self.attention("Pas de prévision (plat trop nouveau) : " + ", ".join(sorted(manquants)))
        else:
            self.bon("Chaque plat a une prévision.")
        maximum = ventes.groupby("plat")["quantite_vendue"].max()
        etranges = [r["plat"] for r in resultats if r["quantite_prevue"] > 1.5 * maximum[r["plat"]]]
        if etranges:
            self.attention("Quantité trop grande, utilise plutôt la moyenne : " + ", ".join(etranges))
        else:
            self.bon("Aucune quantité n'est anormale.")

        # 6. Afficher le résultat.
        self.stdout.write(f"\nPrévision pour le {jour} :")
        for r in resultats:
            self.stdout.write(f"  {r['plat']:<26} {r['quantite_prevue']:>4} repas   (moyenne : {r['moyenne_reference']})")
