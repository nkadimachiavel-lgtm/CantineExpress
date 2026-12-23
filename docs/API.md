# Les adresses techniques

Toutes commencent par `/api/` et répondent en JSON. En cas de problème, la
réponse est toujours `{"erreur": "un message clair"}`.

| Adresse | Rôle | Qui peut l'appeler |
|---|---|---|
| GET /api/menu | Le menu du jour et les quantités restantes | Tout le monde |
| GET /api/creneaux | Les heures de retrait et les places libres | Tout le monde |
| POST /api/commandes | Créer une commande | Étudiant |
| GET /api/commandes/{id} | L'état et le code de retrait | L'étudiant qui a commandé |
| POST /api/commandes/{id}/annuler | Annuler avant la préparation | L'étudiant qui a commandé |
| POST /api/commandes/{id}/avis | Noter un repas retiré | L'étudiant qui a commandé |
| GET /api/cuisine/commandes | Les commandes du jour, par heure | Cuisinier |
| POST /api/commandes/{id}/etat | Faire avancer une commande | Cuisinier |
| PUT /api/menus/{date} | Publier le menu | Gérante |
| GET /api/previsions/{date} | La prévision par plat | Gérante |

Exemple de contenu pour créer une commande :

```json
{"creneau_id": 2, "lignes": [{"menu_id": 5, "quantite": 1}]}
```

Depuis une page du site, un envoi POST ou PUT doit contenir l'en-tête
`X-CSRFToken`. Le plus simple reste un formulaire avec `{% csrf_token %}`.
