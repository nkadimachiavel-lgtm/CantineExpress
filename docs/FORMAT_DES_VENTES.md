# Le format des ventes

Une ligne = un plat, un jour. L'équipe Données et l'IA utilisent le même format.

| Colonne | Exemple | Explication |
|---|---|---|
| date | 2027-01-14 | Le jour de la vente |
| plat | Poulet à la moambé | Le nom exact du plat dans la base |
| prix | 1500 | En francs CFA |
| examens | False | Vrai pendant une période d'examens |
| ferie | False | Vrai si c'est un jour férié |
| rupture | False | Vrai si le plat était épuisé |
| quantite_vendue | 64 | Le nombre de portions vendues, sans les annulations |

Aucune colonne ne contient le nom ou le téléphone d'un étudiant.
