# Échecs et apprentissage par renforcement

Choisissez les deux adversaires et regardez-les jouer en direct. Le dépôt contient **51 versions** du même modèle TD(0), de 120 à 10 120 parties d’entraînement, par pas de 200. Les poids sont fournis, vous pouvez donc lancer un match sans entraîner le bot.

## Voir un match en direct

Utilisez Python 3.12 ou plus récent. Si vous avez déjà installé le projet, lancez simplement `python -m RL.live` depuis la racine du dépôt. Sinon, dans un terminal sous macOS ou Linux, exécutez les commandes suivantes.

```bash
git clone --branch RL https://github.com/IshaghCheikh/echecs-local.git
cd echecs-local
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m RL.live
```

Sous Windows, créez l’environnement avec `py -m venv .venv` et activez-le avec `.\.venv\Scripts\Activate.ps1` dans PowerShell.

1. Gardez le terminal ouvert et ouvrez [le plateau local](http://127.0.0.1:5120/).
2. Sélectionnez une version pour **White** sous le plateau et une pour **Black** au-dessus. Essayez 120 contre 5 120, ou choisissez la même version des deux côtés.
3. Cliquez sur **Start live game**. Chaque modèle calcule son coup en direct. Utilisez **Pause**, **Next move** ou **Speed** pour suivre la partie à votre rythme.
4. Cliquez sur **Swap & restart** pour inverser les couleurs. Changer une version remet le plateau en position initiale et attend votre départ.

Arrêtez le serveur avec `Ctrl+C`. Le serveur fonctionne sur votre ordinateur. Les parties observées ne modifient aucun poids. Les égalités entre plusieurs coups sont départagées au hasard.

## Comment comparer deux versions ?

Un match isolé ne suffit pas pour mesurer les progrès. Sur 150 ouvertures jouées dans les deux sens contre la version à 120 parties, voici les résultats enregistrés avec un demi-point par nulle.

| Version | Victoires | Nulles | Défaites | Score |
| --- | ---: | ---: | ---: | ---: |
| [5 120 parties](checkpoints/match_5000_40000_150.json) | 105 | 124 | 71 | 55,7 % |
| [10 120 parties](checkpoints/match_10000_40000_150.json) | 102 | 126 | 72 | 55,0 % |

Les noms de fichiers indiquent les parties **supplémentaires**. Par exemple, [extra_5000.json](checkpoints/extra_5000.json) correspond aux 120 parties du [modèle initial](weights.json) plus 5 000 nouvelles parties.

## Expériences TD(0)

Exécutez les commandes depuis la racine du dépôt. Pour lancer les tests, utilisez `python -m unittest RL.test_td RL.test_live`. Les expériences restent indépendantes de l’application principale.

- `python -m RL.train` repart des poids initiaux et joue 120 parties. Cette commande
  remplace les poids et le journal training.json.
- `python -m RL.benchmark` compare le modèle au hasard puis aux poids initiaux sur
  60 parties par adversaire, en alternant les couleurs.
- `python -m RL.replay` enregistre une partie sans exploration dans selfplay.pgn et
  selfplay.mp4. La création de la vidéo nécessite rsvg-convert et ffmpeg.

Le score est celui des blancs. Les blancs le maximisent et les noirs le minimisent.
Les sept caractéristiques mesurent les écarts de matériel par type de pièce,
l'occupation du centre et les échecs au roi. Pendant l'entraînement, le bot joue
au hasard dans 20 % des cas. Après chaque demi-coup, il ajuste les poids avec
α = 0,003 et γ = 0,995. La récompense finale vaut +1 pour une victoire blanche,
−1 pour une victoire noire et 0 pour une nulle. La valeur future est alors nulle.

### Entraînement prolongé

- `python -m RL.scale_train --games 10000` ajoute 10 000 parties au modèle de départ.
  Huit processus jouent chacun 25 parties avec leurs propres mises à jour TD(0).
  Toutes les 200 parties, le programme moyenne les huit vecteurs de poids et enregistre
  le résultat dans `checkpoints/extra_*.json`. La commande reprend les lots déjà
  terminés. Le nombre demandé est un total supplémentaire, multiple de 200.
- `python -m RL.compare 200 1000 4000 5000 10000` oppose chaque version au modèle
  de départ sur les mêmes 50 ouvertures aléatoires de quatre demi-coups, avec
  inversion des couleurs. Une nulle rapporte un demi-point.
- `python -m RL.replay --extra 10000` crée une vidéo et un PGN distincts.
