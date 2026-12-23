from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import InscriptionForm


def inscription(request):
    """Crée un compte étudiant, puis connecte la personne tout de suite."""
    formulaire = InscriptionForm(request.POST or None)
    if request.method == "POST" and formulaire.is_valid():
        login(request, formulaire.save())
        return redirect("accueil")
    return render(request, "comptes/inscription.html", {"formulaire": formulaire})
