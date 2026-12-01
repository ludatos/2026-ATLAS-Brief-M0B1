# Mise à l'échelle et imputation KNN

## Pourquoi mettre les variables à l'échelle ?

KNN recherche des dossiers « proches » en calculant des distances entre leurs
variables. Sans mise à l'échelle, une variable avec de grands nombres peut
dominer le calcul, simplement à cause de son unité.

## Exemple sans mise à l'échelle

Supposons que l'on compare les dossiers avec deux variables :

| Dossier | Montant demandé | Durée |
|---|---:|---:|
| À compléter | 20 000 € | 24 mois |
| A | 21 000 € | 24 mois |
| B | 20 010 € | 60 mois |

Sans mise à l'échelle, l'écart de montant est de **1 000** pour A, mais
seulement de **10** pour B. Une distance euclidienne brute considérerait
donc B comme plus proche, malgré ses 36 mois d'écart : elle mélangerait
directement des nombres exprimés en euros et en mois.

## Après standardisation

Imaginons que, dans les données, l'écart-type soit de **10 000 €** pour le
montant et de **12 mois** pour la durée :

| Écart avec le dossier à compléter | Montant | Durée |
|---|---:|---:|
| A | 0,1 écart-type | 0 écart-type |
| B | 0,001 écart-type | 3 écarts-types |

Les variables sont maintenant comparées sur une échelle commune. A devient le
voisin le plus proche dans cet exemple. Ces chiffres sont fictifs : les
moyennes et écarts-types réels sont calculés à partir des données.

## Ce que fait `StandardScaler`

Pour chaque valeur, il calcule :

```text
valeur standardisée = (valeur − moyenne de la colonne) / écart-type de la colonne
```

Par exemple, pour une moyenne de 20 000 € et un écart-type de 10 000 € :

```text
21 000 € → (21 000 − 20 000) / 10 000 = 0,1
```

Une valeur standardisée de `0` correspond à la moyenne ; `1` est située un
écart-type au-dessus. La standardisation ne signifie pas que les variables
ont nécessairement la même importance métier.

## Application dans le notebook

1. Standardiser les colonnes numériques ; les valeurs manquantes restent
   manquantes.
2. Appliquer `KNNImputer` avec **5 voisins** sur les valeurs standardisées.
3. Utiliser `inverse_transform` pour ramener les estimations dans leurs unités
   d'origine, comme les euros ou les mois.
4. Reporter uniquement les valeurs imputées dans `df_prepare` : les valeurs
   déjà renseignées ne sont pas remplacées.

La standardisation ne garantit pas une bonne imputation : le choix des
variables compte et `StandardScaler` est sensible aux valeurs extrêmes.
Une ancienneté imputée peut également être fractionnaire et nécessite un
contrôle métier avant son utilisation.

Pour évaluer ultérieurement un modèle, il faudra ajuster le scaler et
l'imputeur sur le **jeu d'entraînement uniquement**, puis appliquer leurs
paramètres au jeu de test. L'ajustement exploratoire sur tout le jeu de données
ne permet pas à lui seul d'évaluer ce futur modèle sans fuite de données.
