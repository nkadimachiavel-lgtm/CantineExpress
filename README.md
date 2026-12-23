# CantineExpress, version 1.0

La plateforme de commande de repas de la cantine : l'étudiant commande sur son
téléphone, choisit son heure et paie à la caisse. Chaque soir, une IA prévoit
les repas du lendemain.

Professeur : MATSOUMBOU Karl, avec la classe de Data Science 2.

## Démarrer

Il faut Python 3.10 ou plus récent, et Internet pour la première installation.

1. Double-clique sur `installer.bat` (une seule fois).
2. Double-clique sur `lancer.bat`. Le site s'ouvre à l'adresse http://127.0.0.1:8000
3. Pour l'arrêter : Ctrl + C dans la fenêtre noire.

Dans VS Code, les mêmes actions sont dans Terminal > Exécuter la tâche.

Comptes d'essai, mot de passe `cantine-demo` : `etudiant`, `cuisinier`, `gerante`.

Pour ouvrir la salle des machines (http://127.0.0.1:8000/admin/), crée ton compte :

```
.venv\Scripts\python.exe manage.py createsuperuser
```

## Les dossiers

| Dossier | Contenu | Qui |
|---|---|---|
| `cantine/` | Réglages, adresses, outils communs | Professeur |
| `comptes/` | Utilisateurs, rôles, connexion | Professeur |
| `menu/` | Plats et menu du jour | Professeur |
| `commandes/` | Créneaux, commandes, règle du dernier plat | Professeur |
| `cuisine/`, `avis/`, `pages/` | Écran cuisine, notes, lien avec les pages | Professeur |
| `previsions/` | Collecte des ventes, programme du soir | Professeur |
| `ia/` | Entraînement, mesure, prévision | Professeur |
| `templates/` | Les pages du site | Équipe Front-end |
| `static/` | Couleurs, photos | Équipes Design et Front-end |
| `donnees/` | Préparation des ventes, graphiques | Équipe Données |
| `tests_equipe/` | Essais | Équipe Tests |
| `design/` | Guide de style, textes | Équipe Design |

Dans chaque module, on lit les fichiers dans cet ordre :
`models.py` (les tables), `services.py` (les règles), puis `api.py` (les adresses).

## Chaque soir

```
.venv\Scripts\python.exe manage.py lancer_ia
```

Le programme collecte les ventes, choisit le meilleur modèle, prévoit le
lendemain et affiche `[OK]` ou `[ATTENTION]` pour chaque contrôle. Tant qu'il y a
moins de 28 jours de vraies ventes, il apprend sur des **ventes inventées** : ses
prévisions servent alors à tester le programme, pas à décider des quantités.

## Essayer sur un téléphone

Le téléphone et l'ordinateur doivent être sur le même Wi-Fi.

1. Trouve l'adresse de l'ordinateur avec `ipconfig` (par exemple 192.168.1.20).
2. Copie `.env.example` sous le nom `.env`, puis écris :
   `CANTINE_ADRESSES=127.0.0.1,localhost,192.168.1.20`
3. Lance `.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000`
4. Sur le téléphone, ouvre http://192.168.1.20:8000

## Pour aller plus loin

- `docs/BRANCHES.md` : la branche de chaque étudiant
- `CONTRIBUER.md` : comment travailler avec Git
- `docs/API.md` : les adresses techniques
- `docs/FORMAT_DES_VENTES.md` : le tableau lu par l'IA
