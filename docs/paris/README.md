# Paris · Marcher jusqu’au métro

[Comparer deux lignes](https://jason-shen2.github.io/catcasa-rental-data/paris-petit-echantillon.html#metro) · [English](https://jason-shen2.github.io/catcasa-rental-data/paris-petit-echantillon.html#metro-en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/paris-petit-echantillon.html#metro-zh) · [Tableau CSV](paris-line-pairs.csv) · [Guide illustré de cinq pages](https://jason-shen2.github.io/catcasa-rental-data/paris/catcasa-paris-jussieu-fr.pdf)

Le [document publié sur LinkedIn](https://fr.linkedin.com/posts/catcasa_%C3%A9tudier-%C3%A0-jussieu-se-loger-sur-la-7-ou-activity-7539736964392976384-vuxL) reprend le trajet vers Jussieu. Le PDF ci-dessus se télécharge sans compte. Les deux liens donnent accès au même guide.

## Quelles annonces permettent de rejoindre Jussieu ?

Pour une personne qui étudie à Sorbonne Université sur le [campus Pierre et Marie Curie](https://www.math.sorbonne-universite.fr/localisation/), la station Jussieu est desservie par les lignes 7 et 10. La 7 bis permet une correspondance avec la 7 à Louis Blanc. Les [données d’Île-de-France Mobilités](https://data.iledefrance-mobilites.fr/explore/dataset/emplacement-des-gares-idf/) et les fiches de [Louis Blanc](https://www.bonjour-ratp.fr/stations-metro/louis-blanc/) et de [la ligne 7](https://www.bonjour-ratp.fr/lignes-metro/ligne-7/) permettent de vérifier les stations.

CatCasa a observé huit annonces de longue durée à Paris le 18 décembre 2026 UTC. Pour un loyer de 2 000 € maximum, voici le nombre d’annonces selon le temps de marche estimé jusqu’à la station la plus proche de chaque ligne.

| Marche | 7 | 7 bis | En commun | Annonces distinctes |
|---|---:|---:|---:|---:|
| 5 min au plus | 1 | 1 | 1 | 1 |
| 10 min au plus | 2 | 2 | 1 | 3 |
| 15 min au plus | 2 | 3 | 2 | 3 |
| 20 min au plus | 4 | 4 | 3 | 5 |
| Sans seuil de marche | 4 | 5 | 4 | 5 |

À quinze minutes, la recherche le long de la 7 bis gagne une annonce. Elle était déjà dans les résultats de la 7. Cette hausse du nombre de résultats sur une ligne laisse donc inchangée la liste des trois annonces à visiter. Vérifier le changement de train et le temps à pied sur place avant de retenir un trajet.

## Méthode

- [Annonces consultables à Paris](https://catcasa.io/fr/paris) et [sources de contrôle](sources.csv). Les pages changent au fil des annonces. Un nouveau relevé peut donner un résultat différent.
- Les quatre studios et quatre appartements de Spacest ont été observés entre 16 h 46 et 16 h 48 UTC. Ce relevé est distinct de celui des prix du 17 décembre. Les loyers affichés ne suffisent pas à connaître le coût avec charges. Les identifiants dédoublonnent les annonces, sans établir le nombre de logements physiques ni la disponibilité.
- Pour les 818 accès aux stations associés aux annonces, le champ de durée correspondait à la distance en mètres divisée par 80, arrondie à la minute supérieure. Un même nom de station peut revenir plusieurs fois pour une annonce. On retient la durée minimale par annonce et par ligne. Les 89 associations obtenues ne représentent pas 89 logements.
- Le choix porte sur 16 lignes de métro et cinq lignes de RER du filtre CatCasa. La table contient 210 paires non ordonnées, six plafonds de loyer et six seuils de marche. Les temps s’arrêtent à la station. Pour aller en cours, il faut encore ajouter l’attente, les trajets en train, les correspondances et la marche sur le campus. Une station absente des données de CatCasa ne peut pas être comptée.
- Le relevé a été contrôlé avec 37 requêtes publiques. Les listes de Paris en français, anglais, italien et chinois donnaient les mêmes huit annonces et les mêmes durées minimales par ligne. Les 21 filtres individuels, les sept pages de lignes disponibles et cinq combinaisons de lignes ou budgets ont été comparés par identifiant. Le seuil de marche supplémentaire est appliqué par cet outil de recherche.

## Dictionnaire

| Colonnes | Signification |
|---|---|
| date_utc, sample_ads | Jour du relevé et taille de l’échantillon avant tout filtre |
| ceiling_eur, within_budget | Plafond de loyer mensuel inclus et nombre d’annonces à ce prix ou moins, avant de filtrer les lignes |
| walk_limit_min | Marche maximale estimée jusqu’à une station de chaque ligne, en minutes incluses |
| line_a, line_b | Deux lignes du filtre, M pour métro |
| hits_a, hits_b | Nombre d’annonces sur les lignes A et B après application des seuils, doublons entre les lignes compris |
| both | Nombre d’annonces qui satisfont aux deux recherches |
| distinct_ids | Union, soit hits_a + hits_b − both |

La valeur `all` signifie que le plafond considéré ne s’applique pas. Les 7 560 lignes sont des combinaisons de filtres sur le même échantillon. Elles ne s’additionnent pas. Aucune adresse de logement, coordonnée, photo ou donnée de contact ne figure dans les tableaux.

Pour contrôler la table hors ligne, à la racine du dépôt, lancer `python3 -B paris_access.py`. Cette commande ne sollicite aucun réseau et ne modifie pas les fichiers.
