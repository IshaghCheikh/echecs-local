# Échecs en local

Jouer aux échecs dans son navigateur, entièrement en local. Ce dépôt propose une implémentation du jeu d'échecs en python, avec une interface graphique. 

Votre adversaire est un bot à la difficulté paramétrable. La difficulté la plus faible laisse le bot jouer au hasard, les difficultés supérieures utilisent l'algorithme Minimax avec une profondeur de recherche croissante (0, 1, 2 ou 3 demi-coups). Le jeu vous permet de jouer, d'abandonner une partie et d'en recommencer. Il détecte automatiquement les mats et pats.

L'algorithme Minimax explore les coups possibles en partant de l'état du plateau suite au coup du joueur. Chaque nouvel état du plateau est noté par les points de matériel restant, ce qui pénalise une perte de pièce et avantage un gain de pièce. Le bot cherche à maximiser la valeur de son coup, tout en anticipant le fait que le joueur jouera son meilleur coup, qui est le pire coup pour le bot. Pour réduire le nombre de coups à explorer, nous utilisons un élagage alpha-bêta.

Le dépôt est séparé entre le moteur d'échecs `src/jeu` et l'interface web `src/web`. La librairie `python-chess` gère les règles du jeu.

## Installation et lancement

### Installation locale

```bash
git clone https://github.com/IshaghCheikh/echecs-local.git
cd echecs-local
```

Activation Windows
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Activation Linux/MacOS
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Installation des prérequis et lancement du serveur Flask
```bash
python -m pip install -r requirements.txt
python -m src.web.app
```

Le serveur Flask utilise l'adresse par défaut http://127.0.0.1:5000. Arrêtez le serveur avec `Ctrl + C` dans le terminal.

### Docker

Installez et démarrez Docker Desktop ou un moteur compatible avec la commande
`docker`. Avec Colima sur macOS, lancez `colima start`. Python et les dépendances
sont installés dans l’image.

Depuis la racine du dépôt, construisez l’image puis lancez le jeu en local.

```bash
docker build -t echecs-local .
docker run --rm -p 127.0.0.1:5001:5001 echecs-local
```

Ouvrez [le jeu](http://127.0.0.1:5001), saisissez `e2e4` et vérifiez que le bot
répond. Si le port 5001 est occupé, remplacez `127.0.0.1:5001:5001` par
`127.0.0.1:5002:5001` et ouvrez http://127.0.0.1:5002.

Arrêtez le conteneur avec `Ctrl+C`. La partie en cours est perdue à l’arrêt.
Après une modification du code ou des dépendances, relancez les deux commandes.

## Utilisation

Vous jouez avec les pièces blanches contre le bot.

Vos coups doivent être au format UCI (Universal Chess Interface). La saisie doit comporter la case de départ et d'arrivée de la pièce que vous déplacez.

Une fois votre coup saisi, le bot joue et son coup est surligné pour plus de lisibilité.

| Coup | Exemple |
|---|---|
| Avancée d'un pion | `e2e4` |
| Déplacement d'un cavalier | `g1f3` |
| Petit roque | `e1g1` |
| Grand roque | `e1c1` |
| Promotion en dame | `e7e8q` |

Les coups illégaux ou au format invalide sont détectés et refusés par le backend. En cas de saisie d'un tel coup, l'interface vous signale l'erreur et vous pouvez saisir un autre coup.

L'abandon est pris en charge et bloque la saisie des coups. Si vous abandonnez une partie, cliquez sur 'Nouvelle partie' pour relancer le jeu.

## Tests

Des tests unitaires couvrent tous les composants de ce dépôt. Nous utilisons `unittest`. 

Les tests se partagent entre les différents fichiers : 
- 9 tests du moteur
- 3 tests du bot
- 5 tests de l'interface web

Pour exécuter les tests, saisissez cette commande à la racine du projet.
```bash
python -m unittest discover -v
```
