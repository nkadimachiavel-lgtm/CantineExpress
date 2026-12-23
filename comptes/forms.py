from django.contrib.auth.forms import UserCreationForm

from .models import Utilisateur


class InscriptionForm(UserCreationForm):
    """
    Le formulaire d'inscription. Le rôle n'y est PAS proposé : sinon, un étudiant
    pourrait se déclarer gérante. Seul le professeur change un rôle, dans /admin/.
    """

    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = ("username", "first_name", "last_name")
