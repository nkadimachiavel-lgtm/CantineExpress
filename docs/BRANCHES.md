# Les branches

Une branche est une copie de travail : chacun modifie la sienne sans gêner les autres.

```
ta branche  →  equipe/...  →  developpement  →  main
(tu codes)    (ton chef      (le professeur   (la version
               vérifie)       vérifie)         qui marche)
```

| Branche | Rôle |
|---|---|
| `main` | La version qui marche. Personne ne travaille directement dessus. |
| `developpement` | Le travail de toutes les équipes, réuni par le professeur. |
| `prof/back-end` et `prof/ia` | Le travail de MATSOUMBOU Karl. |

## `equipe/front-end`, chef de branche : NKOMBO MATSIBA Christ

| Étudiant | Sa branche | Son fichier |
|---|---|---|
| NKOMBO MATSIBA Christ | `front-end/christ-base` | templates/base.html |
| BIKINDOU KUIKAMA Light | `front-end/light-menu` | templates/etudiant/menu.html |
| WAMBA Gemima Julia Christie | `front-end/gemima-plat` | templates/etudiant/plat.html |
| MOUANDA Elohim Winner | `front-end/elohim-panier` | templates/etudiant/panier.html |
| MAHAMBOULT FLORENTHIEL Paul | `front-end/paul-heure` | templates/etudiant/heure.html |
| NKADI Galvani Machiavel | `front-end/machiavel-suivi` | templates/etudiant/suivi.html |
| ONKOUO Emmanuel Fils | `front-end/emmanuel-cuisine-liste` | templates/cuisine/liste.html et _colonnes.html |
| MISSAMOU Dieumerci | `front-end/dieumerci-cuisine-actions` | templates/cuisine/_colonnes.html et liste.html |
| SALLA Joss | `front-end/joss-gerante` | templates/gerante/menu_demain.html |

## `equipe/donnees`, chef de branche : NGAMBALI George Emmanuel

| Étudiant | Sa branche | Son fichier |
|---|---|---|
| NGAMBALI George Emmanuel | `donnees/george-format` | donnees/format_ventes.py |
| LOUKALA Dorelle Audrey | `donnees/dorelle-donnees-essai` | donnees/generer_ventes.py |
| DE-MISS Dios Dorless | `donnees/dios-nettoyage` | donnees/nettoyage.py |
| MBON GAMPOUROU Antonetta Joflène | `donnees/antonetta-variables` | donnees/variables.py |
| NDOUKOULOU Viston Prinsley | `donnees/viston-reference` | donnees/reference.py |
| NGUIMBI Clyde | `donnees/clyde-analyse` | donnees/analyse.py |
| NGOUISSANI Amos Sayez | `donnees/amos-graphiques` | donnees/graphiques.py |

## `equipe/tests`, chef de branche : BISSOUMOUNOU Louange

| Étudiant | Sa branche | Son fichier |
|---|---|---|
| BISSOUMOUNOU Louange | `tests/louange-parcours` | tests_equipe/test_parcours.py et ERREURS.md |
| MATONDO Jemima Benie | `tests/jemima-commandes` | tests_equipe/test_commandes.py |
| MAKOUMBOU TSIMBA Grâce Michelle | `tests/grace-telephones` | tests_equipe/TELEPHONES.md |
| KOKOLO Benjamin | `tests/benjamin-cuisine-gerante` | tests_equipe/test_cuisine_gerante.py |
| MOUANDA Drel Morel | `tests/morel-previsions` | tests_equipe/test_previsions.py |

## `equipe/design`, chef de branche : BRICE-DE-MBILA Venande Reine Monica

| Étudiant | Sa branche | Son fichier |
|---|---|---|
| BRICE-DE-MBILA Venande Reine Monica | `design/monica-style` | static/css/style.css et design/GUIDE_DE_STYLE.md |
| SAMBA Eve Syntiche | `design/eve-ecrans-etudiant` | design/TEXTES.md |
| KIARA RHODE Bénie | `design/benie-cuisine` | design/ECRAN_CUISINE.md |
| BONDA Andéa Sulamithe | `design/andea-photos` | design/PLATS.md et static/img/plats/ |

Emmanuel et Dieumerci partagent deux fichiers : ils se parlent avant de modifier.
Emmanuel commence, Dieumerci ajoute ensuite les boutons.
