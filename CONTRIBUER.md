# Comment travailler sur le projet

## Chaque jour, en 5 gestes

1. **Aller sur ta branche** (son nom est dans `docs/BRANCHES.md`). Dans VS Code, clique
   sur le nom de la branche en bas à gauche, ou tape :
   ```
   git switch front-end/light-menu
   ```
2. **Récupérer le travail des autres :**
   ```
   git fetch
   git merge origin/developpement
   ```
3. **Coder**, dans ton fichier seulement. Cherche « À FAIRE » pour trouver tes tâches.
4. **Vérifier :** menu Terminal > Exécuter la tâche > « 3. Lancer les tests ».
5. **Enregistrer et envoyer :**
   ```
   git add .
   git commit -m "Menu : affiche les photos des plats"
   git push
   ```

Quand ta partie est prête, ouvre sur GitHub une « pull request » de ta branche
vers la branche de ton équipe. Ton chef de branche la relit.

## Les règles

- Un commit = une seule idée, avec un message clair.
- On ne travaille jamais directement sur `main` ni sur `developpement`.
- On ne met jamais de mot de passe ni de clé dans le code.
- Tu es bloqué depuis 30 minutes ? Demande à ton chef de branche.
- Tu dois changer le fichier d'un autre ? Parle-lui d'abord.
