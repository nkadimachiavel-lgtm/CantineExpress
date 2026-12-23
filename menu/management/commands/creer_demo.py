"""
Remplit la base avec des plats, un menu, des créneaux et trois comptes d'essai.
Utilisation : python manage.py creer_demo
On peut la relancer sans risque : elle ne crée rien en double.
"""
from datetime import time, timedelta

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from commandes.models import Creneau
from comptes.models import Utilisateur
from menu.models import MenuDuJour, Plat

# nom, type, prix, quantité, photo, description, ingrédients (prix et quantités : exemples)
PLATS = [
    ("Poulet à la moambé", "plat", 1500, 64, "moambe.jpg", "Avec saka-saka et chikwangue", "Poulet, noix de palme, feuilles de manioc, manioc"),
    ("Poisson braisé et riz", "plat", 1500, 38, "poisson.jpg", "Légumes, sauce aux oignons", "Poisson, riz, carotte, oignon"),
    ("Poulet braisé, bananes", "plat", 2000, 37, "poulet.jpg", "Bananes plantains et crudités", "Poulet, banane plantain, tomate, concombre, maïs"),
    ("Saka-saka aux haricots", "plat", 1000, 52, "saka.jpg", "Feuilles de manioc mijotées", "Feuilles de manioc, haricots"),
    ("Brochettes de viande", "plat", 1500, 28, "brochette.jpg", "Bananes plantains, salade", "Viande, banane plantain, tomate, poivron"),
    ("Viande aux petits pois", "plat", 1500, 26, "petitspois.jpg", "Oignons, tomates, poivrons", "Viande, petits pois, oignon, tomate, poivron"),
    ("Cocktail de pastèque", "boisson", 500, 40, "pasteque.jpg", "Citron et menthe", "Pastèque, citron, menthe"),
]
COMPTES = [("etudiant", "etudiant"), ("cuisinier", "cuisinier"), ("gerante", "gerante")]
MOT_DE_PASSE = "cantine-demo"  # seulement pour les essais sur nos ordinateurs


class Command(BaseCommand):
    help = "Crée des données d'essai pour travailler sur son ordinateur."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            # Ces comptes ont un mot de passe connu de tous : jamais en ligne.
            raise CommandError("Cette commande est interdite sur le vrai serveur.")

        for nom, role in COMPTES:
            compte, nouveau = Utilisateur.objects.get_or_create(username=nom, defaults={"role": role})
            if nouveau:
                compte.set_password(MOT_DE_PASSE)  # le mot de passe est chiffré
                compte.save()

        aujourd_hui = timezone.localdate()
        jours = [aujourd_hui, aujourd_hui + timedelta(days=1)]
        for nom, type_, prix, quantite, photo, description, ingredients in PLATS:
            plat, nouveau = Plat.objects.get_or_create(
                nom=nom,
                defaults={"type": type_, "prix": prix, "description": description, "ingredients": ingredients},
            )
            if nouveau:
                with open(settings.BASE_DIR / "static" / "img" / "plats" / photo, "rb") as fichier:
                    plat.photo.save(photo, File(fichier))
            for jour in jours:
                MenuDuJour.objects.get_or_create(
                    date=jour, plat=plat, defaults={"quantite": quantite, "reste": quantite, "publie": True}
                )

        # Un retrait toutes les 10 minutes, de 12 h à 13 h 50.
        for jour in jours:
            for minute in range(0, 120, 10):
                heure = time(12 + minute // 60, minute % 60)
                Creneau.objects.get_or_create(date=jour, heure=heure, defaults={"capacite": 20})

        self.stdout.write(self.style.SUCCESS("Données d'essai prêtes."))
        self.stdout.write(f"Comptes : etudiant, cuisinier, gerante. Mot de passe : {MOT_DE_PASSE}")
