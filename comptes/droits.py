"""Protège les pages : chaque page est réservée à certains rôles."""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def role_requis(*roles):
    """
    Exemple : @role_requis("cuisinier")
    - pas connecté  : on envoie vers la page de connexion ;
    - mauvais rôle  : la page est refusée (erreur 403) ;
    - bon rôle      : la page s'affiche.
    """

    def decorateur(vue):
        @wraps(vue)
        def enveloppe(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.role not in roles:
                raise PermissionDenied
            return vue(request, *args, **kwargs)

        return enveloppe

    return decorateur
