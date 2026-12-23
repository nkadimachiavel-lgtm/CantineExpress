"""Petits outils partagés par toutes les adresses techniques."""
import json
from datetime import date, timedelta
from functools import wraps

from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone


class ErreurCantine(Exception):
    """Une règle de la cantine n'est pas respectée. Le message est montré à l'utilisateur."""


def erreur(message, code=400):
    """Fabrique une réponse d'erreur, toujours sous la même forme."""
    return JsonResponse({"erreur": message}, status=code)


def lire_json(request):
    """Lit le contenu JSON envoyé par le front-end."""
    try:
        contenu = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        raise ErreurCantine("Le contenu envoyé n'est pas du JSON valide.")
    if not isinstance(contenu, dict):
        raise ErreurCantine("Le contenu envoyé doit être un objet JSON.")
    return contenu


def lire_entier(valeur, nom):
    """Vérifie qu'une valeur reçue est un vrai nombre entier (True n'en est pas un)."""
    if isinstance(valeur, bool) or not isinstance(valeur, int):
        raise ErreurCantine(f"« {nom} » doit être un nombre entier.")
    return valeur


def lire_date(texte):
    """Transforme « 2027-01-14 » en date."""
    try:
        return date.fromisoformat(texte)
    except ValueError:
        raise ErreurCantine("La date doit avoir la forme 2027-01-14.")


def jour_de_service():
    """Le jour affiché aux étudiants : aujourd'hui, ou demain une fois le service fini."""
    maintenant = timezone.localtime()
    if maintenant.time() < settings.CANTINE_FIN_SERVICE:
        return maintenant.date()
    return maintenant.date() + timedelta(days=1)


def api(methode, roles=None):
    """
    Décorateur placé au-dessus de chaque adresse technique. Il vérifie :
      1. la méthode (GET, POST ou PUT) ;
      2. la connexion et le rôle, si « roles » est donné ;
      3. et il transforme une ErreurCantine en réponse JSON propre.
    """

    def decorateur(vue):
        @wraps(vue)
        def enveloppe(request, *args, **kwargs):
            if request.method != methode:
                reponse = erreur(f"Cette adresse accepte seulement {methode}.", 405)
                reponse["Allow"] = methode
                return reponse
            if roles is not None:
                if not request.user.is_authenticated:
                    return erreur("Connecte-toi d'abord.", 401)
                if request.user.role not in roles:
                    return erreur("Tu n'as pas le droit de faire cela.", 403)
            try:
                return vue(request, *args, **kwargs)
            except ErreurCantine as e:
                return erreur(str(e))

        return enveloppe

    return decorateur
