# Formation - Brief 2 : Vision CLIP

## 1. Objectif et suivi

Ce carnet accompagne le sujet 4 : contrôle et tri automatique de pièces justificatives.
Il rassemble le plan de travail, les questions posées et les commandes utiles.
Nous le compléterons au fil des échanges avec les réponses, les choix et les vérifications effectuées.

- Sujet de référence : [Brief 2](02_Brief_Extension_Services_IA_TOS.md).
- Acquis du premier TP : [FORMATION.md](FORMATION.md).
- Branche dédiée créée pour ce travail : `feat/vision-clip`.
- Situation au 15 novembre 2026 : intégration locale opérationnelle ; validation des conteneurs encore à faire.
- Mode de travail confirmé : implémentation par l'assistant, récapitulatif dans ce carnet et quiz de compréhension.

## 2. Ce que nous allons construire

L'utilisateur choisit la pièce attendue, téléverse une image et lance l'analyse.
Le backend compare cette image à des descriptions avec le modèle préentraîné
`openai/clip-vit-base-patch32`, sans entraînement supplémentaire.
Streamlit affiche la catégorie détectée, les scores et un état de conformité.

Catégories confirmées : `identity card`, `bank statement`, `bank check`, `blank paper`.
Les libellés envoyés au modèle sont en anglais et leur affichage est en français.
Les images JPEG et PNG sont acceptées ; les PDF sont hors périmètre pour cette version.

```text
Navigateur -> Streamlit -> FastAPI -> Service métier CLIP
                                        |
                                Transformers + PyTorch CPU
                                        |
                                Modèle chargé en mémoire

Hugging Face -> téléchargement initial -> cache dans un volume Docker
```

### Contrat attendu par le sujet

- Route : `POST /vision/classify-document`.
- Entrée : image via `UploadFile` et liste de libellés candidats en `multipart/form-data`.
- Schémas de réponse : `DocumentClassScore` et `DocumentClassificationResponse`.
- Champs : `filename`, `detected_document`, `confidence`, `candidates`.
- Chaque candidat contient `label` et `score` ; les scores sont compris entre 0 et 1.
- Succès : HTTP 200 ; entrées invalides : HTTP 422.
- Modèle instancié une fois dans le `lifespan`, pas à chaque requête.
- Nouvelle page Streamlit, tests automatisés et démonstration individuelle de 10 minutes.

### Limites à garder en tête

CLIP classe une image parmi les descriptions proposées. Il ne prouve ni l'authenticité
d'une pièce, ni sa validité administrative et ne réalise pas une extraction OCR structurée.
Un document inconnu peut recevoir malgré tout une catégorie connue.
Les scores dépendent des libellés et ne sont pas des probabilités de fiabilité calibrées.
Les performances CPU et les ressources nécessaires seront mesurées, pas supposées.
Nous utiliserons des pièces fictives ou des spécimens dont les droits autorisent l'usage.

## 3. Plan de travail

Les cases ne seront cochées qu'après réalisation et vérification.

### Étape 1 - Cadrer le fonctionnement

- [x] Confirmer les catégories et la sélection de la pièce attendue.
- [x] Définir les formats acceptés, la taille maximale et les limites de dimensions.
- [x] Choisir le format exact du champ des catégories dans le formulaire HTTP.
- [x] Définir les états : correspondance, non-correspondance, résultat à vérifier.
- [x] Définir une règle d'incertitude à confronter à des exemples, sans seuil arbitraire présenté comme fiable.

Validation : décrire ensemble un parcours réussi, un document inattendu et une entrée invalide.

### Étape 2 - Préparer les dépendances et essayer CLIP seul

- [x] Vérifier l'environnement Python et choisir des versions compatibles.
- [x] Prévoir `transformers`, PyTorch CPU, Pillow et `python-multipart`.
- [x] Mettre à jour les dépendances et le verrouillage avec `uv` selon les choix retenus.
- [x] Télécharger le modèle public et identifier ses fichiers dans le cache.
- [ ] Essayer plusieurs images fictives et observer l'effet des libellés.
- [ ] Compléter les mesures de chargement et d'inférence par une mesure de RAM.

Validation : obtenir et comprendre un classement réel avant d'ajouter la route HTTP.

### Étape 3 - Intégrer le modèle dans le backend

- [x] Créer un module dédié dans le package métier `src/iatos_core/`.
- [x] Encapsuler le chargement, la préparation des images et la classification.
- [x] Instancier le service dans le `lifespan` de FastAPI.
- [x] Réutiliser la même instance entre les requêtes.
- [x] Définir le comportement et les logs en cas d'échec du chargement.

Validation : vérifier que plusieurs requêtes ne rechargent pas le modèle.

### Étape 4 - Ajouter le contrat et la route

- [x] Ajouter les schémas dans [backend/schemas.py](backend/schemas.py), sans casser les contrats existants.
- [x] Ajouter la route dans [backend/main.py](backend/main.py).
- [x] Valider le contenu réel de l'image, pas seulement son extension ou son type déclaré.
- [x] Valider les catégories et renvoyer les scores triés par ordre décroissant.
- [x] Distinguer erreurs d'entrée et erreurs internes sans exposer de détails sensibles.
- [x] Tester le formulaire et le JSON dans Swagger.

Validation : réponses 200 et 422 conformes au contrat.

### Étape 5 - Automatiser les tests

- [x] Ajouter des tests ciblés dans la suite existante.
- [x] Simuler le modèle, y compris son chargement, pour les tests rapides sans téléchargement.
- [x] Tester le contrat JSON, les fichiers absents ou invalides et les catégories invalides.
- [x] Conserver un essai réel du modèle distinct des tests simulés.
- [x] Exécuter toute la suite pour vérifier l'absence de régression.

Validation : `uv run pytest` est vert ; un test simulé ne constitue pas une preuve de qualité de CLIP.

### Étape 6 - Ajouter l'interface et finaliser Docker

- [x] Ajouter la page [de contrôle des documents](frontend/pages/03_Controle_Documents.py).
- [x] Ajouter téléversement, aperçu, pièce attendue et appel HTTP vers le backend.
- [x] Afficher catégorie, jauge, scores et badge ; gérer attente et erreurs.
- [ ] Installer les dépendances du modèle dans l'image backend uniquement.
- [x] Définir `HF_HOME` et un volume nommé persistant pour le cache Hugging Face.
- [ ] Vérifier le premier téléchargement et le rechargement après recréation du conteneur.
- [ ] Préparer la démonstration de 10 minutes : architecture, tests, interface et limites.

Validation : parcours complet dans Docker ; cache conservé et fonctionnalités précédentes opérationnelles.

## 4. Mes questions et les réponses

### Q1 - Pourquoi une branche dédiée ?

**Question :** comment travailler sur Vision CLIP de manière isolée ?

La branche `feat/vision-clip` a été créée depuis `feat/M0-Brief-2`.
Une branche isole les futurs commits, mais pas les fichiers non suivis ni toutes les
modifications non commitées : celles-ci peuvent rester présentes lors d'un changement de branche.

### Q2 - La branche précédente a-t-elle été poussée sur GitHub ?

**Question :** est-ce que `feat/M0-Brief-2` existe sur le distant ?

Lors de la vérification, aucun nom `feat/M0-Brief-2` n'a été trouvé sur `origin`.
La référence locale `perso/main` pointait toutefois sur le même commit, `4f45025`.
Il faut distinguer le nom d'une branche publiée et la présence de ses commits sur un autre distant.
Une référence locale de suivi peut être ancienne : vérifier le distant avant de conclure.

### Q3 - Que contient la branche précédente ?

**Question :** quel socle récupérons-nous pour ce nouveau TP ?

Par rapport à la référence `origin/main` examinée : implémentation FastAPI et Streamlit,
Dockerfiles, guide de formation, images Python 3.12 et rotation quotidienne des logs.
Les deux commits observés étaient `fdef414` et `4f45025`. CLIP n'y était pas intégré.

### Q4 - Comment récupérer le modèle ?

**Question :** faut-il télécharger et entraîner CLIP nous-mêmes ?

Non pour l'entraînement. Le modèle public est disponible sur
[Hugging Face](https://huggingface.co/openai/clip-vit-base-patch32).
Le pipeline `zero-shot-image-classification` de Transformers peut télécharger ses poids,
sa configuration et ses éléments de prétraitement au premier chargement.
Un jeton n'est normalement pas nécessaire pour ce dépôt public.
Nous vérifierons les versions, les fichiers et l'espace nécessaire lors de l'essai réel.

### Q5 - Où et comment sera-t-il intégré dans mon infrastructure ?

**Question :** faut-il un nouveau conteneur ou passer par Ollama ?

Choix confirmé et testé en local : exécuter CLIP sur CPU directement dans le backend FastAPI existant.
Transformers prépare les entrées ; PyTorch exécute le modèle ; Pillow décode les images.
Streamlit ne fait qu'envoyer le fichier et afficher le résultat. Ollama reste réservé au chatbot.
Aucun service Docker supplémentaire n'est nécessaire pour ce TP.

### Q6 - Où seront stockés les fichiers et seront-ils téléchargés à chaque fois ?

**Point à retenir issu de l'explication d'architecture :** il existe trois niveaux distincts.

| Élément | Emplacement proposé | Cycle de vie |
| --- | --- | --- |
| Bibliothèques Python | Image Docker backend | Installées à la construction |
| Fichiers CLIP | Cache Hugging Face dans un volume | Téléchargés initialement, conservés entre les conteneurs |
| Instance du modèle | Mémoire du processus FastAPI | Chargée au démarrage, réutilisée par les requêtes |

Après redémarrage, la mémoire est perdue mais les fichiers du volume restent disponibles.
Un cache existant n'interdit pas les vérifications réseau. Un mode strictement hors ligne
nécessitera un téléchargement préalable complet et une configuration explicite.
Chaque processus serveur charge sa propre instance : nous commencerons avec un seul processus.

### Q7 - Comment décider qu'une pièce est conforme ?

**Proposition acceptée dans son principe :** comparer la catégorie détectée à une pièce attendue
choisie par l'utilisateur. Un résultat incertain doit rester « à vérifier ».
La règle ci-dessous reste provisoire ; conformité de catégorie ne signifie pas authenticité.

**Règle provisoire implémentée :** revue manuelle si le meilleur score est inférieur à 0,60
ou si l'écart entre les deux premiers scores est inférieur à 0,15. Sinon, comparaison
avec la pièce attendue. Ces deux valeurs sont ajustables dans la barre latérale,
ne sont pas calibrées et ne constituent pas une garantie de fiabilité.

### Q8 - Où trouver les images de test ?

**Question / proposition de l'apprenant :** utiliser la recherche de spécimens sur
[Wikimedia Commons](https://commons.wikimedia.org/w/index.php?search=Specimens_of_identity_documents&title=Special%3AMediaSearch&type=image).

Un spécimen de carte d'identité française a été téléchargé dans
[tests/data/specimen_identity_fr.png](tests/data/specimen_identity_fr.png).
Sa [fiche de provenance et d'attribution](tests/data/README.md) distingue les conditions
de réutilisation de l'image, du document et de la photo. Une image accessible en ligne
n'est pas automatiquement libre de droits. Aucune vraie pièce personnelle n'est nécessaire.

### Q9 - Comment poursuivre l'accompagnement ?

**Choix de l'apprenant :** l'assistant réalise l'implémentation et tient ce carnet à jour.
Un quiz est proposé en fin de séance pour vérifier la compréhension de l'intégration.

### Points éclaircis et questions restantes

- Windows vérifié : Transformers `4.57.6`, PyTorch `2.15.0+cpu`, Streamlit `1.66.1`.
- CPU vérifié : `torch.version.cuda` vaut `None` et le pipeline annonce `cpu`.
- Docker Linux : installation verrouillée préparée, mais construction encore à vérifier.
- Quels exemples permettent d'évaluer les limites de CLIP sur des documents proches ?
- Faut-il fixer une révision du modèle pour rendre le déploiement reproductible ?
- Comment préparer un déploiement sans accès Internet ?

Pour chaque nouvelle question, ajouter : contexte, réponse, décision éventuelle et vérification.
Ne pas transformer une proposition en étape réalisée sans l'avoir testée.

## 5. Mémo des commandes utiles

Commandes à lancer à la racine du projet. Leur présence dans ce mémo ne les exécute pas.
Le bilan des vérifications réellement effectuées figure plus bas.
Les lancements locaux et Docker sont des alternatives : ne pas occuper les mêmes ports deux fois.

### Git : se situer et vérifier les distants

```powershell
git status --short --branch
git branch -avv
git remote -v
git log --oneline origin/main..feat/M0-Brief-2
git diff --stat origin/main...feat/M0-Brief-2
git ls-remote --heads origin refs/heads/feat/M0-Brief-2
git ls-remote --heads perso refs/heads/main
```

Les comparaisons avec `origin/main` utilisent une référence locale, pas une interrogation en direct.
Choisir le bon distant avant un push ; aucun push n'est prévu automatiquement.

### Environnement et tests

```powershell
uv sync --extra dev
uv run python --version
uv run pytest tests/test_vision.py -v
uv run pytest tests/test_fastapi_endpoints.py -v
uv run pytest -v
```

Les dépendances sont déclarées dans [pyproject.toml](pyproject.toml) et verrouillées dans
[uv.lock](uv.lock). `tool.uv.sources` réserve à PyTorch le dépôt CPU officiel sur Windows
et Linux. `uv sync --extra dev --locked` réinstalle cet environnement sans modifier le verrouillage.

```powershell
uv run --locked python -c "import torch; print(torch.__version__); print(torch.version.cuda)"
```

### Lancement local dans deux terminaux

```powershell
uv run uvicorn backend.main:app --reload --port 8000
```

```powershell
uv run streamlit run frontend/app.py
```

- Swagger : http://localhost:8000/docs
- Santé de l'API : http://localhost:8000/health
- Interface : http://localhost:8501
- Page Vision : http://localhost:8501/Controle_Documents

Pour un essai HTTP avec le spécimen téléchargé, depuis PowerShell :

```powershell
curl.exe --fail-with-body "http://localhost:8000/vision/classify-document" -F "file=@tests/data/specimen_identity_fr.png" -F "labels=identity card" -F "labels=bank statement" -F "labels=bank check" -F "labels=blank paper"
```

Chaque catégorie est un champ `labels` répété. Sans ce champ, les quatre catégories
par défaut sont utilisées. Swagger sait maintenant envoyer ces champs grâce à
l'encodage OpenAPI `style: form`, `explode: true`.

### Docker : construire, observer et arrêter

```powershell
docker compose config
docker compose up --build -d
docker compose ps
docker compose logs -f backend
docker compose restart backend
docker compose down
```

`restart` ne reconstruit pas l'image. Après une modification embarquée dans l'image,
utiliser `up --build`. `Ctrl+C` quitte le suivi des logs sans arrêter les services lancés en arrière-plan.
`docker compose down` conserve les volumes nommés ; l'option `-v` les supprimerait,
y compris le cache du modèle : ne pas l'ajouter pour un arrêt courant.

## 6. Journal et prochaine étape

| Date | Échange ou décision | État |
| --- | --- | --- |
| 2026-11-15 | Création de la branche dédiée Vision CLIP | Réalisé |
| 2026-11-15 | Lecture du sujet 4 et identification des livrables | Réalisé |
| 2026-11-15 | Pièce attendue et comparaison avec le résultat | Implémenté avec critères indicatifs ajustables |
| 2026-11-15 | Backend CPU, chargement au démarrage et cache persistant | Local testé ; configuration Docker préparée |
| 2026-11-15 | Création de ce carnet de formation | Réalisé |
| 2026-11-15 | Implémentation du service, de l'API et de Streamlit | Réalisé |
| 2026-11-15 | Essais réels : page blanche et spécimen Wikimedia | HTTP 200, CPU confirmé |
| 2026-11-15 | Parcours navigateur desktop et mobile | Image et résultat affichés, pas de débordement horizontal mobile |
| 2026-11-15 | Correction de l'encodage des catégories Swagger | HTTP 200 obtenu depuis son formulaire |
| 2026-11-15 | Docker Compose | Configuration valide, moteur Docker Desktop indisponible |

**Prochaine séance :** répondre au quiz, démarrer Docker Desktop pour vérifier les
conteneurs et la persistance du volume, puis enrichir les essais avec des relevés et chèques fictifs.

## 7. Récapitulatif de l'implémentation

### Les fichiers et leurs responsabilités

| Fichier | Responsabilité |
| --- | --- |
| [Service Vision](src/iatos_core/ml/vision.py) | Charge CLIP une fois sur CPU ; valide, oriente et convertit l'image en RGB ; trie les scores |
| [Application FastAPI](backend/main.py) | Instancie le service dans le `lifespan`, reçoit le multipart et délègue le calcul à un thread |
| [Schémas](backend/schemas.py) | Définit la réponse et borne les scores entre 0 et 1 |
| [Page Streamlit](frontend/pages/03_Controle_Documents.py) | Envoie l'image et les catégories, affiche aperçu, badge, jauge et distribution |
| [Tests Vision](tests/test_vision.py) | Vérifie le service, l'API, l'encodage Swagger et les trois états de l'interface |
| [Fixtures](tests/conftest.py) | Simule le pipeline pendant les tests, y compris au démarrage |
| [Dockerfile backend](backend/Dockerfile) | Installe le verrouillage avec `uv sync --locked --no-dev` dans une `.venv` interne |
| [Dockerfile frontend](frontend/Dockerfile) | Installe seulement Streamlit et Requests, sans CLIP ni PyTorch |
| [Compose](docker-compose.yml) | Monte le volume nommé `huggingface_cache` dans le backend |

### Validation des entrées et cycle de vie

- JPEG et PNG uniquement, d'après le contenu décodé par Pillow ; une extension `.png` ne suffit pas.
- Limite de traitement : 5 Mio et 16 millions de pixels. Ce n'est pas une limite globale du corps HTTP au niveau d'un proxy.
- Entre 2 et 20 catégories distinctes, de 1 à 100 caractères après suppression des espaces aux extrémités.
- Une entrée invalide reçoit 422 ; une erreur interne gérée reçoit 500 avec un message générique.
- Si l'instance n'est pas disponible, la route prévoit 503. Si le téléchargement initial échoue,
        le démarrage échoue : nous avons choisi de ne pas démarrer silencieusement sans le modèle.
- Le modèle n'est chargé qu'une fois par processus ; arrêter le processus libère sa mémoire.
- Les images envoyées ne sont pas archivées par le service ; le traitement se fait en mémoire.
        Le mécanisme multipart peut toutefois utiliser un fichier temporaire pendant la réception.
- Les seuils et la pièce attendue sont traités dans Streamlit, sans modifier le contrat JSON du sujet.
- Modifier les seuils recalcule le badge sans relancer CLIP. Changer d'image ou de catégories masque les anciens résultats.

### Téléchargement et cache : observations réelles

En local Windows, le cache utilisé est `%USERPROFILE%\.cache\huggingface`.
Dans Docker, `HF_HOME=/app/.cache/huggingface` pointe vers le volume nommé.
**Ces deux caches sont indépendants** : le premier lancement Docker pourra télécharger le modèle à nouveau.
Les poids ne sont ni ajoutés à Git ni embarqués dans l'image Docker.

Le cache CLIP inspecté occupe environ **1,21 Go** : des poids PyTorch et Safetensors ont été
récupérés pendant ces essais. Il ne faut donc pas prévoir l'espace disque uniquement à partir
de l'estimation de 300 Mo du brief. Sous Windows, Hugging Face signale aussi que les liens
symboliques ne sont pas disponibles ; cela n'empêche pas l'exécution, mais peut augmenter l'espace utilisé.
Il n'est pas nécessaire de lancer l'application en administrateur pour ce TP.

Le cache peut toujours entraîner des vérifications réseau. Un mode strictement hors ligne
et le verrouillage d'une révision précise des poids restent des améliorations à étudier.
Le verrouillage des bibliothèques Python ne verrouille pas, à lui seul, la révision du modèle.

### Résultats et vérifications

| Vérification | Observation |
| --- | --- |
| Suite automatisée | `uv run --locked pytest -q` : 45 tests réussis, dont 32 tests Vision ; six avertissements internes Streamlit/Pandas |
| Premier démarrage observé, essai réel | Environ 11,5 secondes ; dépend du réseau et de l'état du cache |
| Inférence page blanche 400 x 500 | Environ 0,38 seconde, meilleur score `blank paper` : 0,4748 |
| Ambiguïté de la page blanche | `bank statement` : 0,4192 ; résultat volontairement « à vérifier » avec les seuils par défaut |
| Spécimen Wikimedia | `identity card` : 0,99392, soit 99,4 % de score relatif ; HTTP 200 depuis Streamlit, curl et Swagger |
| Affichage | Vérifié dans le navigateur à 1440 x 1000 et 390 x 844 ; image chargée |
| CPU | PyTorch `2.15.0+cpu` ; `torch.version.cuda` vaut `None` |
| Docker | `docker compose config --quiet` valide ; construction et redémarrage avec volume non vérifiés |
| RAM | Non mesurée ; ne pas confondre cache disque et mémoire du processus |

Les tests simulent CLIP pour être rapides et ne pas dépendre du réseau ; les essais réels
ci-dessus ont été effectués séparément. Les deux approches sont complémentaires.
Streamlit émet un avertissement de dépréciation Pandas depuis sa bibliothèque de graphiques ;
les tests et le graphique restent fonctionnels. Cela ne démontre pas la qualité métier du modèle
sur un jeu représentatif : il reste à tester davantage de documents et de cas hors catégories.

### Trame de soutenance proposée

1. Une minute : objectif métier et limites de CLIP.
2. Deux minutes : dépendances, téléchargement, cache et chargement unique.
3. Deux minutes : service métier, contrat Pydantic et endpoint dans Swagger.
4. Deux minutes : démonstration Streamlit avec une pièce et un cas incertain.
5. Deux minutes : tests automatisés et distinction entre tests simulés et modèle réel.
6. Une minute : bilan, limites et points Docker restant à vérifier avant la soutenance.

## 8. Quiz de compréhension

Répondre sans relire le récapitulatif, puis confronter les réponses ensemble.
Le retour sur les cinq questions du mini-quiz oral figure ci-dessous ; les autres restent à travailler.

1. Quel composant exécute CLIP : navigateur, Streamlit, FastAPI ou Ollama ?
2. Quelle différence fais-tu entre les dépendances installées, les poids sur disque et le modèle en mémoire ?
3. Que fait le premier démarrage avec un cache vide ? Et un redémarrage avec un cache complet ?
4. Pourquoi instancier CLIP dans le `lifespan` plutôt que dans la fonction de la route ?
5. Pourquoi le cache local Windows n'évite-t-il pas nécessairement un téléchargement dans Docker ?
6. Pourquoi le fichier et les catégories sont-ils envoyés en multipart plutôt qu'en JSON ?
7. Un score de 99,4 % prouve-t-il que la carte est authentique ? Que représente-t-il ici ?
8. Pourquoi faire des tests avec un modèle simulé, puis des essais séparés avec le vrai modèle ?
9. Si la meilleure catégorie a un score de 0,52 et la deuxième de 0,47, quel badge attends-tu avec les seuils par défaut ?
10. Que perd-on en supprimant le volume Docker du cache ? Est-ce la même chose qu'arrêter le backend ?

## 9. Retour sur le mini-quiz du 15 novembre 2026

Ce retour concerne les cinq questions posées dans la conversation, dont la numérotation
diffère du quiz complet ci-dessus. Les réponses de l'apprenant sont résumées, pas citées mot à mot.

### 1. Où s'exécute CLIP ?

**Réponse de l'apprenant :** sur CPU, dans le backend, avec Transformers et les poids
téléchargés ; sans passer par Ollama.

**Retour :** correct. Plus précisément, notre service appelle le pipeline Transformers,
qui prépare les entrées et utilise PyTorch pour exécuter les calculs du modèle sur CPU.
CLIP peut fonctionner sur GPU dans une autre configuration ; le CPU est notre choix de déploiement.

### 2. Poids sur disque et modèle en mémoire

**Réponse de l'apprenant :** les poids sont lus au lancement, puis le modèle fonctionne en mémoire.

**Retour :** correct. Le chargement construit le modèle à partir de sa configuration et
de ses poids. Les requêtes réutilisent cette instance sans relire tous les poids à chaque fois.
Arrêter le processus libère la mémoire, sans supprimer les fichiers du cache disque.

### 3. Pourquoi le lifespan ?

**Réponse de l'apprenant :** pour avoir une instance unique, chargée une seule fois au démarrage.

**Retour :** correct dans notre implémentation. Le `lifespan` organise le démarrage et l'arrêt ;
c'est le stockage et la réutilisation de l'instance par l'application qui assurent le comportement
de singleton. Ce n'est pas une garantie automatique du `lifespan`.
Avec plusieurs processus Uvicorn, chacun chargerait sa propre instance et consommerait sa propre RAM.

### 4. Le cache Windows est-il automatiquement disponible dans Docker ?

**Réponse de l'apprenant :** le volume Docker conserve les poids et évite de les retélécharger
à chaque redéploiement du conteneur.

**Retour :** le rôle de persistance du volume est bien compris, mais cela ne répond pas
entièrement à la question sur le partage du cache Windows. Notre configuration utilise
un volume nommé Docker, pas un montage du dossier de cache Windows.

- Local : `%USERPROFILE%\.cache\huggingface`.
- Conteneur : `/app/.cache/huggingface`, stocké dans le volume nommé `huggingface_cache`.

Ces emplacements sont indépendants : le premier lancement Docker avec un volume vide
peut télécharger à nouveau les poids déjà présents sous Windows. Les déploiements suivants
réutilisent les fichiers si le même volume est conservé et contient les fichiers nécessaires.
Cela n'interdit pas les vérifications réseau ni le téléchargement d'une nouvelle révision.
Une suppression du volume ou un changement de projet Compose peut laisser le nouveau conteneur avec un cache vide.

### 5. Que signifie le score de 99,4 % ?

**Réponse de l'apprenant :** ce score concerne le type de document, pas son authenticité ;
une fausse carte peut être reconnue comme une carte d'identité.

**Retour :** la distinction entre catégorie et authenticité est correcte. La formulation
« à 99 %, c'est une carte d'identité » doit toutefois être évitée : le score n'est pas
une probabilité de bonne classification calibrée sur nos documents.

Formulation à retenir : **parmi les descriptions proposées, le modèle attribue le score
relatif le plus élevé à « carte d'identité », avec une valeur de 0,994.** Modifier les
catégories ou leur formulation peut modifier ce score, même si l'image ne change pas.
Cela ne garantit ni la catégorie réelle, ni l'authenticité, ni la validité administrative.

### Bilan

Le fonctionnement général est compris : exécution dans le backend, séparation disque/RAM
et réutilisation du modèle. Les deux points à consolider sont l'indépendance des caches
Windows/Docker et l'interprétation relative, non calibrée, du score CLIP.

### Question d'application - Conteneur recréé, volume conservé

**Question :** après suppression du conteneur backend mais conservation de son volume,
faut-il retélécharger les poids, charger le modèle en RAM, ou les deux ?

**Réponse de l'apprenant :** charger le modèle en RAM.

**Retour :** correct, si le volume contient déjà les fichiers nécessaires à la version
du modèle utilisée. Le nouveau processus reconstruit son instance en mémoire depuis
le cache persistant. Des vérifications réseau restent possibles, mais il n'est pas
nécessaire de retélécharger les poids déjà disponibles. La distinction entre la durée
de vie du conteneur, des fichiers du volume et de la RAM est comprise sur ce cas.

### Question d'application - Classement incertain

**Exemple initial donné par l'assistant :** premier score de 0,62 et deuxième de 0,59.

**Réponse de l'apprenant :** « À vérifier - Classement incertain ».

**Retour sur la condition du code :** correct. Le premier score dépasse le minimum
de 0,60, mais l'écart de 0,03 est inférieur au minimum de 0,15. Le `or` suffit donc
à déclencher la revue manuelle avant la comparaison avec la pièce attendue.

**Correction de l'exemple :** ces deux valeurs totalisent 1,21 et ne peuvent pas provenir
de la distribution normalisée de notre pipeline CLIP. L'exemple était mal choisi par
l'assistant ; la réponse de l'apprenant sur la logique conditionnelle reste correcte.
Le quiz utilise désormais 0,52 et 0,47, avec 0,01 restant pour les autres catégories.
Dans cet exemple cohérent, le score minimal et la marge sont tous deux insuffisants.

**Nuance sur les réglages par défaut :** dans une distribution normalisée, un premier
score d'au moins 0,60 implique un deuxième score d'au plus 0,40, donc une marge d'au
moins 0,20. Le seuil de marge de 0,15 n'ajoute donc pas de restriction à celui du score
avec les réglages actuels. Il peut devenir discriminant si les seuils sont modifiés.

## 10. Nombre de catégories et dilution des scores

**Question de l'apprenant :** avec plus de dix catégories, les scores risquent-ils
d'être trop faibles puisque la somme ne peut pas dépasser 1 ?

**Réponse :** oui, une dilution est possible, mais il n'existe pas de limite particulière
à dix catégories. Dans notre pipeline CLIP, les scores sont normalisés par un softmax
sur les catégories proposées : leur somme vaut 1, aux arrondis numériques près.
Ce ne sont pas des probabilités indépendantes de présence de chaque type de document.

- Avec dix catégories également compatibles avec l'image, les scores sont proches de 10 % chacun.
- Avec vingt catégories également compatibles, ils sont proches de 5 % chacun.
- Cela ne borne pas le meilleur score à 5 % : avec vingt catégories, on peut par exemple
        avoir une catégorie à 81 % et dix-neuf autres à 1 % chacune, soit 100 % au total.

À image, modèle et descriptions inchangés, ajouter des catégories augmente le dénominateur
du softmax : les scores des anciennes catégories diminuent, parfois de façon négligeable
si les nouvelles sont très peu compatibles. Ajouter des catégories proches, comme des
variantes synonymes de « carte d'identité », peut répartir davantage le score entre elles.
Renommer les descriptions peut aussi changer les similarités et le classement.

**Conséquence pour l'application :** notre seuil de score de 0,60 n'a pas une signification
universelle. Il faut l'évaluer, ainsi que la marge, sur des exemples représentatifs avec
les catégories et formulations réellement utilisées. Ajouter des catégories ne justifie
pas automatiquement de baisser le seuil : il faut vérifier l'effet sur les erreurs et
la revue manuelle. Aucune règle ni aucun seuil du code n'a été changé pendant cet échange.

## 11. Sur quels documents peut-on attendre des résultats fiables ?

**Question de l'apprenant :** sait-on sur quels types de documents le modèle peut être
utilisé pour obtenir des résultats fiables ?

### Ce que disent les sources officielles

Sources consultées le 15 novembre 2026 :

- [Fiche Hugging Face du modèle utilisé](https://huggingface.co/openai/clip-vit-base-patch32).
- [Model card officielle OpenAI](https://github.com/openai/CLIP/blob/main/model-card.md).

CLIP est un modèle généraliste entraîné sur des paires image-texte issues d'Internet,
pas un classificateur spécialisé dans nos pièces justificatives. Les sources décrivent
des évaluations sur de nombreux jeux de vision, dont des tâches liées à l'OCR, mais
ne donnent pas de liste de cartes d'identité, chèques et relevés bancaires accompagnée
de garanties de performance pour notre contexte.

Les auteurs présentent le modèle comme un résultat de recherche, et non comme un système
validé pour un déploiement général. Ils demandent des tests approfondis dans le domaine cible
avec une liste de classes fixe et signalent notamment des limites sur les distinctions fines.
Ils précisent aussi l'absence d'entraînement et d'évaluation ciblés sur les langues autres
que l'anglais. Utiliser des libellés anglais ne suffit donc pas à valider des documents français.

### Ce que nous savons pour notre application

| Cas | État des connaissances |
| --- | --- |
| Spécimen français téléchargé | Classification correcte observée sur cette image ; pas une validation de toutes les cartes d'identité |
| Page blanche synthétique | Catégorie correcte en tête, mais proche du relevé bancaire : résultat incertain |
| Chèques et relevés bancaires | Catégories prévues, mais performance réelle pas encore évaluée sur un ensemble représentatif |
| Factures, formulaires, attestations et autres pages de texte | Pas de fiabilité établie ; confusions possibles entre mises en page proches, à mesurer |
| Authenticité, validité ou exactitude des informations | Non vérifiées par notre classification CLIP |

**Hypothèse à tester, pas résultat acquis :** des catégories aux apparences globales distinctes
pourraient être plus faciles à séparer que des documents dont la différence dépend de petites
lignes de texte ou de champs précis. Un scan net n'est toutefois pas une garantie de succès.

### Comment établir une fiabilité mesurée

1. Définir les catégories, les formulations et les erreurs acceptables pour l'usage métier.
2. Constituer un lot exploratoire de plusieurs dizaines d'images par catégorie, si possible,
        avec différents modèles de documents, langues, prises de vue et qualités de scan.
        Cet ordre de grandeur sert à commencer, pas à certifier une fiabilité en production.
3. Inclure des documents hors catégories, des photos sans document et des entrées dégradées.
        Une catégorie « autre » éventuelle ne garantit pas, à elle seule, le rejet des inconnus.
4. Utiliser une partie des exemples pour choisir les formulations et les seuils ; conserver
        un jeu de test indépendant, sans duplicatas ni variantes du même original entre les deux.
5. Mesurer la matrice de confusion, la précision et le rappel par catégorie, puis la proportion
        de documents envoyés en revue et le taux d'erreur parmi les décisions acceptées automatiquement.
6. Documenter les conditions où le système fonctionne, ses échecs et les limites statistiques
        des mesures. Un score CLIP élevé ne remplace jamais cette évaluation.

**Décision à ce stade :** conserver CLIP pour le TP et comme aide au pré-tri avec revue
humaine. Nous n'avons pas encore de preuve de fiabilité métier suffisante pour automatiser
la validation de pièces. Si la distinction dépend surtout du texte, envisager séparément
une comparaison avec OCR et classification textuelle, ou un modèle documentaire spécialisé,
à évaluer lui aussi. Aucun changement de modèle ni de code source n'a été réalisé ici.

## 12. Âge du modèle et alternatives interchangeables

**Questions de l'apprenant :** de quand date ce modèle ? Existe-t-il des modèles plus
fiables que l'on pourrait brancher sans modifier le code ?

### Date et limites de la comparaison

La fiche de `openai/clip-vit-base-patch32` indique **janvier 2021**.
Une mise à jour récente des fichiers du dépôt ne signifie pas nécessairement que le
modèle a été réentraîné ou que ses performances ont changé.

Il existe des alternatives plus récentes et des variantes plus grandes, mais nous
n'avons pas mesuré leur fiabilité sur nos pièces justificatives. Une meilleure
performance sur un benchmark généraliste ne prouve pas une meilleure performance
sur des cartes françaises, des chèques ou des relevés bancaires.

### Candidats à comparer, sans les installer pour le moment

| Candidat | Intérêt | Conséquence pour notre application |
| --- | --- | --- |
| `openai/clip-vit-large-patch14` | Variante CLIP plus grande, à comparer à notre baseline | Même tâche Transformers et scores softmax ; davantage de ressources à prévoir et seuils à réévaluer |
| `google/siglip2-base-patch16-224` | Famille SigLIP 2 publiée en février 2025, multilingue, candidate à une comparaison moderne | Même tâche documentée, mais scores sigmoid ; vérifier les dépendances, les temps CPU et les seuils |
| `google/siglip2-so400m-patch14-384` | Variante SigLIP 2 plus grande et à résolution supérieure | Coût CPU et mémoire potentiellement important ; ne pas la choisir uniquement sur sa taille |

Les fiches SigLIP 2 montrent explicitement l'utilisation de
`pipeline(task="zero-shot-image-classification", model=...)`.
Leur compatibilité est donc documentée, mais le téléchargement et l'inférence de ces
alternatives n'ont pas été testés dans notre environnement pendant cet échange.
Des variantes NaFlex existent aussi pour mieux préserver le ratio d'image et adapter
la résolution ; elles mériteraient une étude séparée pour les pages de documents.

### Peut-on vraiment ne rien changer au code ?

**Pas actuellement au sens strict.** Le nom du modèle est une constante `MODEL_ID`
dans [le service Vision](src/iatos_core/ml/vision.py). Changer de modèle demande donc
au minimum de modifier cette valeur aujourd'hui.

Une petite évolution future pourrait lire ce nom dans une variable d'environnement,
par exemple `VISION_MODEL_ID`, en conservant CLIP par défaut. Après cette adaptation,
un modèle compatible pourrait être sélectionné par configuration puis redémarrage,
sans réécrire les routes ni les schémas JSON. Les messages qui nomment explicitement
CLIP, les dépendances du prétraitement et les tests devront aussi rester cohérents.
Avec Docker, il faut recréer le conteneur pour appliquer un changement d'environnement
Compose ; un simple `docker compose restart` ne suffit pas à appliquer cette modification.

### Attention : même interface ne signifie pas mêmes scores

- CLIP utilise un **softmax** sur les catégories : la somme des scores vaut 1.
- SigLIP/SigLIP 2 utilisent des scores **sigmoid** par paire image-texte : leur somme
        n'est pas contrainte à 1. Les explications précédentes sur la dilution par softmax
        concernent notre CLIP actuel, pas tous les modèles de classification zero-shot.
- Les scores restent entre 0 et 1, ce qui permet de conserver la structure de réponse,
        mais un score de 0,60 n'a pas la même interprétation d'un modèle à l'autre.
- Ni softmax ni sigmoid ne garantissent une probabilité de fiabilité calibrée sur nos documents.

Il faut donc réévaluer les seuils, la marge et les erreurs métier après un remplacement,
même si aucun changement de structure d'API n'est nécessaire.

### Recommandation et sources

Conserver CLIP comme référence du TP, puis comparer en premier **SigLIP 2 Base** sur
les mêmes images, catégories et conditions CPU, avec des seuils évalués séparément.
Ne pas comparer les modèles sur la seule hauteur du score affiché.
Pour une première comparaison limitée à la famille CLIP, essayer ViT-L/14 est une
autre possibilité, sans présumer du gain sur nos documents.

- [Date et fiche de CLIP ViT-B/32](https://huggingface.co/openai/clip-vit-base-patch32).
- [CLIP ViT-L/14](https://huggingface.co/openai/clip-vit-large-patch14).
- [SigLIP 2 Base](https://huggingface.co/google/siglip2-base-patch16-224).
- [SigLIP 2 So400m](https://huggingface.co/google/siglip2-so400m-patch14-384).
- [Documentation Transformers : SigLIP 2, pipeline et sigmoid](https://huggingface.co/docs/transformers/v4.57.1/en/model_doc/siglip2).

**État :** recherche et documentation uniquement ; aucun remplacement du modèle ni
changement du code source. Le choix par variable d'environnement reste une proposition.

## 13. Découpler l'application avec une architecture hexagonale

**Question de l'apprenant :** peut-on limiter le couplage entre les controllers et le
backend, comme dans une architecture hexagonale utilisée en Java ?

### Clarifier l'objectif

Les controllers FastAPI font déjà partie du backend : l'objectif n'est donc pas de
supprimer toute dépendance entre eux et le backend, mais de contrôler leur direction.
Le cœur applicatif ne doit connaître ni FastAPI, ni Streamlit, ni Transformers.
Les adaptateurs dépendent des contrats du cœur, pas l'inverse.
Le controller peut connaître un cas d'usage et ses types sans connaître son moteur ML concret.

### Couplage actuel observé

- [backend/main.py](backend/main.py) réunit les routes HTTP, le cycle de vie, les variables
        globales des services et leur construction concrète.
- La route Vision importe directement `DocumentClassifier`, ainsi que des constantes
        et une exception depuis le module qui intègre Transformers.
- [Le service Vision actuel](src/iatos_core/ml/vision.py) sépare déjà le traitement de
        FastAPI, mais rassemble politique de validation, décodage Pillow et exécution Hugging Face.
- Les [schémas Pydantic HTTP](backend/schemas.py) sont déjà distincts du service métier ;
        cette séparation est à conserver.

Déplacer les routes dans plusieurs fichiers améliorerait la lisibilité, mais ne suffirait
pas à inverser les dépendances.

### Architecture cible proposée pour Vision uniquement

```text
Adaptateur entrant HTTP
Route FastAPI : UploadFile / Form / schemas Pydantic / codes HTTP
                                                                                                 |
                                                                                                 v
Cas d'usage : ClassifyDocument
Politique applicative, types de resultat et erreurs independantes du transport
                                                                                                 |
                                                                                                 v
Port sortant : DocumentClassificationPort
                                                                                                 ^
                                                                                                 |
Adaptateur sortant : HuggingFaceDocumentClassifier
Pillow / Transformers / PyTorch / CLIP ou autre modele compatible

Composition root : configuration + lifespan
Construit l'adaptateur, l'injecte dans le cas d'usage, expose le cas d'usage aux routes
```

Les flèches entre le cas d'usage, le port et l'adaptateur représentent les dépendances
du code. À l'exécution, le cas d'usage appelle bien l'adaptateur injecté à travers le port.
Le frontend reste un client HTTP : il n'importe pas le cœur Python du backend.

### Correspondance avec les habitudes Java

| Habitude Java | Équivalent Python proposé |
| --- | --- |
| Controller REST | Route FastAPI dans un `APIRouter` |
| Service applicatif | Classe de cas d'usage avec dépendances reçues au constructeur |
| Interface de port | `typing.Protocol`, contrat structurel sans héritage obligatoire |
| Adaptateur technique | Classe utilisant Transformers/Pillow et satisfaisant le port |
| DTO HTTP | Modèles Pydantic dans le backend |
| Types du cœur | Types Python indépendants du framework, par exemple des dataclasses |
| Configuration et injection Spring | Assemblage explicite au démarrage et `Depends` côté FastAPI |

`Protocol` aide à vérifier les contrats par analyse de types ; ce n'est pas un conteneur
d'injection et cela ne garantit pas à lui seul la qualité des résultats ou les invariants à l'exécution.
Il n'est pas nécessaire d'introduire un framework d'injection supplémentaire.

### Répartition des responsabilités

- **Route HTTP :** reçoit et ferme le fichier, limite la lecture, convertit les entrées,
        appelle le cas d'usage et traduit les résultats ou exceptions en réponses HTTP.
- **Cas d'usage :** applique les règles applicatives sur les catégories et orchestre la
        classification. Il reçoit des octets et des types Python, jamais un `UploadFile` ou une image PIL.
- **Port sortant :** décrit une opération de classification et ses résultats, sans exposer
        de pipeline, de tenseur ou de classe Transformers. Il précise les invariants attendus,
        notamment le tri, les bornes des scores et leur sémantique.
- **Adaptateur Hugging Face :** décode et valide techniquement l'image, applique les
        prétraitements nécessaires au modèle et convertit ses sorties vers les types du cœur.
        Il traduit aussi ses erreurs techniques en exceptions applicatives prévues par le contrat.
- **Composition root :** choisit l'implémentation et le modèle à partir de la configuration,
        charge une seule instance par processus dans le `lifespan` et l'injecte dans le cas d'usage.

Les schémas HTTP restent hors du cœur ; le controller effectue le mapping plutôt que de
faire retourner directement un `DocumentClassificationResponse` au service applicatif.
Les exceptions du cœur ne contiennent pas de code HTTP ; la traduction en 422, 503 ou 500
appartient à l'adaptateur entrant.

### Une migration proportionnée au TP

1. Commencer par Vision, sans refactoriser le chatbot, le crédit et le sentiment.
2. Définir les types, les erreurs, le port et le cas d'usage ; les regrouper au départ
         si leur taille ne justifie pas plusieurs fichiers.
3. Extraire l'intégration Hugging Face vers un adaptateur qui préserve le comportement actuel.
4. Extraire la route vers un `APIRouter` et lui injecter le cas d'usage via `Depends`.
5. Centraliser l'assemblage au démarrage, sans les variables globales de service utilisées
         directement par la route Vision. Une instance dans `app.state`, obtenue par une fonction
         de dépendance FastAPI, convient à cette portée de vie.
6. Conserver l'URL, le multipart, le JSON, les erreurs et le chargement unique attendus par le TP.
7. Ajouter les tests du cas d'usage avec un faux port, adapter les tests HTTP par injection
         et conserver des tests séparés de l'adaptateur et du modèle réel.

Validation visée : un test du cas d'usage ne charge ni FastAPI ni Transformers ; les
tests HTTP remplacent le cas d'usage ou le port, sans patcher le pipeline interne.
Les tests existants restent une référence comportementale, mais ceux qui ciblent les
anciens chemins internes devront être adaptés.

### Ce que cela permet, et ce que cela ne garantit pas

Un autre moteur local ou distant peut implémenter le même port sans modifier le cas
d'usage ni le contrat HTTP, à condition de respecter les invariants définis.
Un modèle compatible Transformers peut aussi réutiliser le même adaptateur par configuration.
En revanche, la différence softmax/sigmoid et les seuils métier ne disparaissent pas
grâce à une interface : il faut gérer cette sémantique explicitement et réévaluer les seuils.
Les règles de badge vivent actuellement dans Streamlit ; les centraliser dans un nouveau
cas d'usage de contrôle serait une évolution distincte, pas une conséquence automatique du refactoring.

**Recommandation :** adopter une architecture hexagonale légère sur Vision, puis décider
si son extension aux autres services apporte un bénéfice réel. Pas de nouveau microservice,
pas d'interface par classe ni de couche supplémentaire sans responsabilité claire.
**État :** proposition discutée et consignée ; aucun refactoring du code source effectué.

## 14. Présentation de soutenance - 16 novembre 2026

Le fichier [PowerPoint Vision CLIP Atos, formes éditables](Presentation_Vision_CLIP_IA-TOS_Atos_Formes.pptx)
reprend l'ordre et le minutage de l'ancien deck : 9 diapositives, **10 minutes**.
Il est construit avec le template et les layouts du skill `atos-pptx`, avec des notes
orateur, **67 formes PowerPoint natives modifiables** et une seule image (le spécimen).
Les versions précédentes sont conservées sous leurs noms d'origine.

| Partie | Diapositives | Durée |
| --- | --- | --- |
| Couverture | 1 | 0 min 35 |
| Rappel API et parcours de requête | 2 à 3 | 2 min 20 |
| CLIP, Transformers, cycle de vie et réponse | 4 à 7 | 5 min 15 |
| Docker et bilan | 8 à 9 | 1 min 50 |

Les notes détaillent le temps de parole, les transitions, le parcours d'une requête
et les limites à annoncer. Le spécimen Wikimedia est inclus avec son attribution
renvoyant à [sa documentation](tests/data/README.md).

Le fichier a été vérifié structurellement : 9 layouts attendus du template Atos, 600 secondes
de notes cumulées, 67 formes modifiables, aucun objet hors cadre et archive PPTX valide.
Il n'a pas été exporté en PDF
ni prévisualisé dans PowerPoint/LibreOffice, car aucun moteur de rendu n'était disponible
dans l'environnement. Les tests Docker restent par ailleurs non effectués faute de
moteur Docker démarré.

À la demande de l'apprenant, le skill local `atos-pptx` a été complété avec une règle
« visuel d'abord » pour les decks techniques : trois visuels minimum à partir de 8 slides,
diagrammes et graphiques composés de formes natives éditables, sous règles de marque et avec
storyboard qui nomme chaque visuel. Les objets sont des formes informatives, pas de la décoration.

### Question - À quel moment les téléchargements ont-ils lieu ?

**Question de l'apprenant :** le modèle est-il téléchargé pendant le build de l'image ou
quand le conteneur est instancié ?

**Réponse : il faut distinguer les fichiers téléchargés.**

- **Pendant le build de l'image backend :** `uv sync --locked --no-dev` installe les
        dépendances Python, notamment Transformers et PyTorch CPU. Le Dockerfile télécharge
        aussi le lexique VADER avec NLTK.
- **Au démarrage de l'application dans le conteneur :** le `lifespan` construit
        `DocumentClassifier`, qui appelle `pipeline(...)`. Si les fichiers CLIP sont absents
        du cache, Hugging Face télécharge alors poids, configuration et préprocesseur.
- **Quand le cache existe déjà :** le pipeline réutilise les fichiers présents dans le
        volume `huggingface_cache`, puis construit l'instance en RAM. Il peut quand même faire
        des vérifications réseau, et une nouvelle révision demandera de nouveaux fichiers.

Le montage du volume par Docker Compose est disponible avant le démarrage de l'application.
Le Dockerfile ne contient pas de commande qui pré-télécharge CLIP : les poids ne sont
donc pas embarqués dans l'image. Le premier démarrage avec un volume vide requiert Internet.
**État vérifié :** le code établit ce comportement, mais le build et le démarrage Docker
réels restent à tester lorsque le moteur Docker sera disponible.

### Question - Pourquoi l'appel de téléchargement n'apparaît-il pas dans le constructeur ?

**Question de l'apprenant :** dans `DocumentClassifier`, le constructeur appelle `pipeline(...)`,
mais aucun appel `download` n'est visible.

**Explication vérifiée dans Transformers 4.57.6 :** `pipeline` est une fonction fabrique.
Quand on lui transmet un identifiant de modèle sous forme de chaîne, elle résout la
configuration puis délègue le chargement à `model_class.from_pretrained(...)`.
Pour ce pipeline image, elle charge également le préprocesseur d'image avec
`AutoImageProcessor.from_pretrained(...)`. Ces `from_pretrained` consultent le cache
Hugging Face et récupèrent depuis le Hub les fichiers manquants.

Le téléchargement n'est donc pas écrit directement dans notre constructeur : il est
déclenché indirectement par l'appel à `pipeline(...)`. Si les fichiers sont déjà dans
le cache configuré par `HF_HOME`, ils sont réutilisés ; sinon, le premier chargement
les télécharge. Le pipeline lui-même est construit immédiatement et conservé dans
`self._classifier`.

Chaîne d'appels : `lifespan` FastAPI → `DocumentClassifier()` →
`pipeline(..., model=MODEL_ID)` → `from_pretrained(...)` → cache local / Hub Hugging Face.

Référence contrôlée localement : source de `transformers.pipeline` et de
`infer_framework_load_model` dans Transformers 4.57.6. Aucun changement de code source
n'a été fait pour cette explication.

### Question - Est-on maître du téléchargement du modèle ?

**Question de l'apprenant :** puisque le téléchargement est déclenché par Transformers,
peut-on décider comment et quand récupérer le modèle ?

**Réponse :** l'appel actuel délègue le téléchargement au pipeline et à Hugging Face Hub,
mais cela ne retire pas le contrôle au projet. Il peut être exercé par configuration ou
par une étape de préparation explicite.

- **Quel modèle :** changer l'identifiant `MODEL_ID` ; le paramètre `revision` de
        `pipeline` peut désigner un commit précis, plutôt que suivre implicitement la branche par défaut.
- **Où se trouve le cache :** `HF_HOME` est déjà configuré dans Docker Compose ;
        `cache_dir` peut aussi être transmis aux appels de chargement via `model_kwargs`.
- **Quand télécharger :** le comportement courant vérifie/télécharge au chargement du
        pipeline au démarrage de l'application. Une étape de préparation peut pré-télécharger
        une révision fixée avant de lancer l'API.
- **Interdire le réseau :** après préparation complète du cache, `local_files_only=True`
        peut imposer le chargement depuis les fichiers locaux ; un cache incomplet fait alors
        échouer le démarrage au lieu de télécharger.
- **Emplacement préparé :** il est possible de charger un chemin local du modèle plutôt
        qu'un identifiant Hub. Il faut alors inclure tous les fichiers requis, pas uniquement
        les poids : configuration et processeur d'image compris.

Exemple conceptuel, non appliqué au code du projet :

```python
pipeline(
                "zero-shot-image-classification",
                model="openai/clip-vit-base-patch32",
                revision="<commit Hugging Face validé>",
                device=-1,
                model_kwargs={"local_files_only": True},
)
```

Dans notre configuration actuelle, l'identifiant et la révision ne sont pas fixés par
une variable d'environnement et le mode hors ligne n'est pas activé. Le stockage persistant
du cache évite de redownloader les fichiers déjà présents, mais ne garantit pas à lui seul
un démarrage hors ligne ou une révision reproductible. Les options ci-dessus sont des leviers
possibles, pas des changements déjà réalisés.