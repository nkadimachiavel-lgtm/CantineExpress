"""Les utilisateurs de la plateforme et leur rôle."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class Utilisateur(AbstractUser):
    """
    On part de l'utilisateur de Django (nom, mot de passe chiffré, connexion)
    et on lui ajoute un rôle. Le rôle décide des pages que la personne peut voir.
    """

    class Role(models.TextChoices):
        ETUDIANT = "etudiant", "Étudiant"
        CUISINIER = "cuisinier", "Cuisinier"
        GERANTE = "gerante", "Gérante"

    # Par défaut, un nouveau compte a le rôle le moins puissant.
    role = models.CharField("rôle", max_length=10, choices=Role.choices, default=Role.ETUDIANT)
