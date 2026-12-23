"""
Les réglages du projet CantineExpress.

Les valeurs secrètes ne sont JAMAIS écrites ici : elles sont lues dans le
fichier .env, qui reste sur l'ordinateur et ne part pas dans Git.
"""
import os
from datetime import time
from pathlib import Path

# Le dossier principal du projet (celui qui contient manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent


def lire_env(chemin):
    """Lit le fichier .env et place chaque ligne NOM=valeur dans l'environnement."""
    if not chemin.exists():
        return
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        # On saute les lignes vides et les commentaires.
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        nom, valeur = ligne.split("=", 1)
        # setdefault : une valeur déjà donnée par le serveur est gardée.
        os.environ.setdefault(nom.strip(), valeur.strip())


lire_env(BASE_DIR / ".env")

# --- Sécurité -------------------------------------------------------------
# DEBUG affiche les erreurs en détail : utile chez nous, dangereux en ligne.
DEBUG = os.environ.get("CANTINE_DEBUG", "1") == "1"

SECRET_KEY = os.environ.get("CANTINE_CLE_SECRETE", "")
if not SECRET_KEY:
    if not DEBUG:
        # Sur le vrai serveur, on refuse de démarrer sans clé secrète.
        raise RuntimeError("Il manque CANTINE_CLE_SECRETE dans le fichier .env")
    SECRET_KEY = "cle-de-developpement-a-ne-jamais-utiliser-en-ligne"

ALLOWED_HOSTS = [a.strip() for a in os.environ.get("CANTINE_ADRESSES", "").split(",") if a.strip()]

if not DEBUG:
    # En ligne, les cookies ne circulent qu'en HTTPS.
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    CSRF_TRUSTED_ORIGINS = [f"https://{adresse}" for adresse in ALLOWED_HOSTS]

# --- Les parties du projet --------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Nos modules : un dossier = un sujet.
    "comptes",     # les utilisateurs et leurs rôles
    "menu",        # les plats et le menu du jour
    "commandes",   # les créneaux et les commandes
    "avis",        # les notes des étudiants
    "previsions",  # le lien entre la base et l'IA
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "cantine.urls"
WSGI_APPLICATION = "cantine.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],  # le dossier de l'équipe front-end
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# --- Base de données ----------------------------------------------------------
# Sur nos ordinateurs : SQLite, un simple fichier, rien à installer.
# Sur le serveur : PostgreSQL, dès que PG_NOM est rempli dans .env.
if os.environ.get("PG_NOM"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["PG_NOM"],
            "USER": os.environ.get("PG_UTILISATEUR", ""),
            "PASSWORD": os.environ.get("PG_MOT_DE_PASSE", ""),
            "HOST": os.environ.get("PG_SERVEUR", "localhost"),
            "PORT": os.environ.get("PG_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
            "OPTIONS": {
                # Si deux personnes écrivent en même temps, la seconde attend
                # son tour (20 secondes au plus) au lieu de recevoir une erreur.
                "transaction_mode": "IMMEDIATE",
                "timeout": 20,
            },
        }
    }
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Comptes ------------------------------------------------------------------
AUTH_USER_MODEL = "comptes.Utilisateur"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LOGIN_URL = "connexion"
LOGIN_REDIRECT_URL = "accueil"
LOGOUT_REDIRECT_URL = "accueil"

# --- Langue et heure ------------------------------------------------------------
LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Brazzaville"
USE_I18N = True
USE_TZ = True

# --- Fichiers ---------------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "static_en_ligne"
MEDIA_URL = "media/"             # les photos envoyées par la gérante
MEDIA_ROOT = BASE_DIR / "media"

# --- Règles de la cantine -----------------------------------------------------------
CANTINE_FIN_SERVICE = time(14, 0)  # après 14 h, on affiche le menu du lendemain
CANTINE_QUANTITE_MAX = 10          # portions d'un même plat dans une commande
