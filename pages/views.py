"""
Les pages du site. Chaque fonction prépare les informations, puis les donne à
un fichier de templates/ : c'est là que travaille l'équipe front-end.
"""
from datetime import timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from cantine.outils import ErreurCantine, jour_de_service
from commandes.models import Commande
from commandes.services import annuler, changer_etat, commandes_en_cuisine, creneaux_ouverts, reserver
from comptes.droits import role_requis
from menu.models import MenuDuJour, Plat
from menu.services import menu_publie, publier_menu
from previsions.models import Prevision

from . import panier


def entier(texte):
    """Transforme le texte d'un formulaire en nombre, avec un message clair si c'est impossible."""
    try:
        return int(texte)
    except (TypeError, ValueError):
        raise ErreurCantine("Une valeur envoyée n'est pas un nombre.")


# --- Étudiant ---------------------------------------------------------------------


def accueil(request):
    """Le menu du jour. Le cuisinier et la gérante vont directement à leur écran."""
    role = getattr(request.user, "role", None)
    if role == "cuisinier":
        return redirect("cuisine")
    if role == "gerante":
        return redirect("gerante")
    jour = jour_de_service()
    return render(request, "etudiant/menu.html", {"jour": jour, "menus": menu_publie(jour)})


def plat(request, menu_id):
    menu = get_object_or_404(menu_publie(jour_de_service()), id=menu_id)
    return render(request, "etudiant/plat.html", {"menu": menu})


def voir_panier(request):
    lignes, total = panier.detail(request, jour_de_service())
    return render(request, "etudiant/panier.html", {"lignes": lignes, "total": total})


@require_POST
def panier_ajouter(request):
    try:
        panier.ajouter(request, entier(request.POST.get("menu_id")), entier(request.POST.get("quantite", 1)))
    except ErreurCantine as e:
        messages.error(request, str(e))
    return redirect("panier")


@require_POST
def panier_retirer(request):
    try:
        panier.retirer(request, entier(request.POST.get("menu_id")))
    except ErreurCantine as e:
        messages.error(request, str(e))
    return redirect("panier")


@role_requis("etudiant")
def heure(request):
    """Choisir l'heure de retrait, puis commander."""
    jour = jour_de_service()
    if request.method == "POST":
        try:
            commande = reserver(request.user, entier(request.POST.get("creneau_id")), panier.quantites(request))
        except ErreurCantine as e:
            messages.error(request, str(e))
            return redirect("heure")
        panier.vider(request)
        return redirect("suivi", commande_id=commande.id)
    lignes, total = panier.detail(request, jour)
    return render(request, "etudiant/heure.html", {"creneaux": creneaux_ouverts(jour), "lignes": lignes, "total": total})


@role_requis("etudiant")
def suivi(request, commande_id):
    # On cherche seulement parmi les commandes de la personne connectée.
    commande = get_object_or_404(Commande, id=commande_id, etudiant=request.user)
    return render(request, "etudiant/suivi.html", {"commande": commande})


@require_POST
@role_requis("etudiant")
def suivi_annuler(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id, etudiant=request.user)
    try:
        annuler(commande)
        messages.success(request, "Ta commande est annulée.")
    except ErreurCantine as e:
        messages.error(request, str(e))
    return redirect("suivi", commande_id=commande_id)


# --- Cuisine ------------------------------------------------------------------------


def contexte_cuisine():
    """Range les commandes dans les trois colonnes, et compte ce qui reste à préparer."""
    Etat = Commande.Etat
    commandes = list(commandes_en_cuisine(jour_de_service()))
    a_preparer = {}
    for commande in commandes:
        if commande.etat != Etat.PRETE:
            for ligne in commande.lignes.all():
                nom = ligne.menu.plat.nom
                a_preparer[nom] = a_preparer.get(nom, 0) + ligne.quantite
    return {
        "a_commencer": [c for c in commandes if c.etat == Etat.CONFIRMEE],
        "en_preparation": [c for c in commandes if c.etat == Etat.EN_PREPARATION],
        "pretes": [c for c in commandes if c.etat == Etat.PRETE],
        "a_preparer": a_preparer,
    }


@role_requis("cuisinier")
def cuisine(request):
    return render(request, "cuisine/liste.html", contexte_cuisine())


@role_requis("cuisinier")
def cuisine_colonnes(request):
    """Seulement les colonnes : HTMX les recharge sans recharger toute la page."""
    return render(request, "cuisine/_colonnes.html", contexte_cuisine())


@require_POST
@role_requis("cuisinier")
def cuisine_avancer(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id)
    try:
        changer_etat(commande, request.POST.get("etat"))
    except ErreurCantine as e:
        messages.error(request, str(e))
    return redirect("cuisine")


# --- Gérante --------------------------------------------------------------------------


@role_requis("gerante")
def gerante(request):
    """Préparer le menu de demain, avec l'aide des prévisions."""
    demain = timezone.localdate() + timedelta(days=1)
    if request.method == "POST":
        try:
            # Chaque champ du formulaire s'appelle « quantite_<id du plat> ».
            # Un champ vide veut dire : ce plat n'est pas au menu.
            choix = {
                p.id: entier(request.POST[f"quantite_{p.id}"])
                for p in Plat.objects.all()
                if request.POST.get(f"quantite_{p.id}", "").strip()
            }
            publier_menu(demain, choix)
            messages.success(request, "Le menu de demain est publié.")
        except ErreurCantine as e:
            messages.error(request, str(e))
        return redirect("gerante")

    previsions = {p.plat_id: p for p in Prevision.objects.filter(date=demain)}
    menus = {m.plat_id: m for m in MenuDuJour.objects.filter(date=demain, publie=True)}
    plats = [{"plat": p, "prevision": previsions.get(p.id), "menu": menus.get(p.id)} for p in Plat.objects.all()]
    return render(
        request,
        "gerante/menu_demain.html",
        {"demain": demain, "plats": plats, "donnees_essai": any(p.donnees_essai for p in previsions.values())},
    )
