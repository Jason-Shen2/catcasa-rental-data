# À pied vers le métro parisien

[Graphique PNG de 1 888 × 1 320 pixels](paris-7-7bis.png) · [Image, légende et tableaux en une archive](paris-metro-7-7bis.zip) · [Comparer d’autres lignes et loyers](https://jason-shen2.github.io/catcasa-rental-data/paris-petit-echantillon.html#metro)

![Sur la 7 ou la 7 bis, les seuils de 5, 10, 15, 20 et 25 minutes donnent respectivement 1, 3, 3, 5 et 5 annonces distinctes.](paris-7-7bis.png)

Le 18 décembre 2026, cinq des huit annonces de longue durée du catalogue parisien de CatCasa affichaient un loyer de 2 000 € mensuels au plus. En passant de dix à quinze minutes de marche, la recherche sur la 7 bis passe de deux à trois résultats. Celui qui s’ajoute figurait déjà sur la 7. En comptant les deux lignes ensemble, on conserve les mêmes trois annonces.

## Comment vérifier les deux calculs

Le [premier tableau](7-7bis.csv) sépare les annonces qui permettent d’atteindre une seule des deux lignes de celles qui permettent d’atteindre les deux. Chaque ligne du tableau se lit indépendamment. La position horizontale des cases ne sert pas à suivre une annonce.

Le [second tableau](120-paires.csv) examine les 120 paires de lignes de métro prises parmi 16 lignes, sans le RER. La colonne `gain_somme` mesure l’augmentation du nombre de résultats des deux listes additionnées. La colonne `gain_distinctes` indique le nombre d’annonces supplémentaires après dédoublonnage. À quinze minutes au lieu de dix, 65 paires gagnent des résultats. Parmi elles, 18 ne gagnent aucune annonce distincte, 33 en gagnent une, 12 en gagnent deux et deux en gagnent trois. Les 55 autres paires conservent les mêmes résultats. Toutes réutilisent le même petit échantillon.

Pour reproduire les deux tableaux hors ligne, lancer `python3 paris-presse/calcul.py` depuis la racine du dépôt. Le [script Python](calcul.py) lit les [7 560 comparaisons agrégées](../docs/paris/paris-line-pairs.csv). La [méthode de collecte](../docs/paris/README.md) détaille les contrôles des pages du catalogue.

## Périmètre

CatCasa a observé les huit annonces d’un même fournisseur, Spacest, entre 16 h 46 et 16 h 48 UTC. Pour chaque annonce et chaque ligne, le calcul retient la station au temps de marche estimé le plus court parmi les accès renseignés. Il divise la distance en mètres par 80 et arrondit à la minute supérieure. Les seuils sont inclusifs. Un identifiant compte une fois par paire. Les résultats ne renseignent ni le nombre de logements physiques disponibles, ni les charges, ni les temps de trajet porte à porte. Ils ne décrivent pas le marché parisien.

Crédit du graphique et des calculs · CatCasa, relevé du 18 décembre 2026.
