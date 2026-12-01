# Storyboard — Vision CLIP dans IA-TOS, version Atos

**Intention :** conserver le récit et le rythme de l’ancienne présentation de 9 slides ; appliquer le template officiel Atos sans ajouter de slides de chapitre qui changeraient sa progression.

**Template :** `.github/skills/atos-pptx/assets/atos-template.pptx`.  
**Règles :** placeholders et layouts du template ; polices et footer hérités du master ; diagrammes et barres composés de formes PowerPoint natives, modifiables.  
**Durée :** 10:00, notes orateur reprises et actualisées à partir de l’ancien deck.  
**État des preuves :** 45 tests et parcours local API/Streamlit testés ; Compose valide ; Docker build et démarrage en conteneur non testés.

## Slide 1 — Cover

- **Layout :** 0 — Cover 1
- **Titre :** Du fichier reçu à la pièce classée
- **Sous-titre :** Intégrer Vision CLIP dans la plateforme IA-TOS
- **Date :** Novembre 2026
- **Durée :** 0:35

## Slide 2 — Rappel API

- **Layout :** 19 — Content 1
- **Titre :** Le socle applicatif : une API entre deux mondes
- **Sous-titre :** Interface Streamlit → HTTP → backend FastAPI → package métier `iatos_core`.
- **Visuel principal :** diagramme horizontal éditable à trois blocs Streamlit → FastAPI → `iatos_core`, avec HTTP/JSON sur la flèche et les responsabilités sous chaque bloc ; palette officielle Atos, angles droits.
- **Notes :** rappeler la structure du premier TP et situer la route Vision dans le service existant.
- **Durée :** 1:15

## Slide 3 — Parcours de la requête

- **Layout :** 36 — Two column
- **Titre :** Une requête traverse l’API avant d’atteindre le modèle
- **Sous-titre :** `POST /vision/classify-document`, image JPEG/PNG en multipart.
- **Colonne gauche :** upload ; validation du contenu ; JPEG/PNG, taille et dimensions ; réponse HTTP 200/422.
- **Colonne droite — Visuel :** cinq étapes verticales éditables ; chevrons orientés vers le bas dans une gouttière à droite, sans recouvrement des libellés : fichier → validation → RGB → inférence CPU → réponse JSON triée.
- **Notes :** suivre le parcours de l’image du frontend au service et revenir au contrat HTTP 200/422.
- **Durée :** 1:05

## Slide 4 — Vision zero-shot

- **Layout :** 47 — Blue box content
- **Titre :** CLIP ne lit pas un formulaire : il rapproche image et texte
- **Sous-titre :** Vision-language · zero-shot · sans réentraînement.
- **Visuel principal :** schéma éditable spécimen → comparaison CLIP image/texte → candidats ; conserver le spécimen comme image réelle et attribuée, avec attribution visible « Wikimedia Commons · © European Union, 1998-2026 ».
- **Encadré :** quatre catégories du TP ; Transformers prépare ; PyTorch exécute sur CPU.
- **Note de prudence :** classement relatif, sans OCR ni contrôle d’authenticité.
- **Notes :** expliquer le principe du classement image-texte et rappeler que le score ne certifie pas la pièce.
- **Durée :** 1:15

## Slide 5 — Transformers

- **Layout :** 36 — Two column
- **Titre :** Transformers simplifie le chargement et l’inférence
- **Sous-titre :** Le pipeline réunit modèle, prétraitement, inférence et post-traitement.
- **Colonne gauche :** tâche `zero-shot-image-classification` ; modèle `openai/clip-vit-base-patch32` ; CPU avec `device=-1` ; pipeline conservé dans `self._classifier`.
- **Colonne droite — Visuel :** diagramme éditable de `pipeline()` vers `model_class.from_pretrained(...)` et `AutoImageProcessor.from_pretrained(...)`, puis cache / Hub.
- **Notes :** montrer pourquoi aucun `download()` n’apparaît directement dans le constructeur et que le pipeline est créé au démarrage du service.
- **Durée :** 1:30

## Slide 6 — Cycle de vie

- **Layout :** 19 — Content 1
- **Titre :** Trois durées de vie, trois emplacements
- **Sous-titre :** Dépendances au build · poids sur disque · instance en RAM.
- **Visuel principal :** diagramme éditable en trois couches alignées : dépendances dans l’image ; poids sur disque dans le cache ; instance CLIP en RAM par processus.
- **Texte d’accompagnement :** Windows et Docker ont des caches distincts ; à l’arrêt la RAM disparaît, le volume conservé garde les poids.
- **Notes :** expliquer ce qui survit à un redémarrage : l’arrêt libère la RAM, tandis que le volume conserve les fichiers si celui-ci est gardé.
- **Durée :** 1:15

## Slide 7 — Contrat et résultat

- **Layout :** 36 — Two column
- **Titre :** Le contrat reste simple ; la prudence métier reste nécessaire
- **Colonne gauche :** extrait JSON des champs `filename`, `detected_document`, `confidence`, `candidates` ; HTTP 200/422.
- **Colonne droite — Visuel :** graphique éditable en barres des scores observés sur la page blanche synthétique, valeurs exactes et catégories, pour montrer un cas ambigu.
- **Note de prudence :** score de 99,4 % sur une image unique, pas une mesure de fiabilité.
- **Notes :** montrer les observations réelles et expliquer que le score dépend des candidats ; type détecté ne signifie pas authenticité.
- **Durée :** 1:15

## Slide 8 — Docker

- **Layout :** 19 — Content 1
- **Titre :** Docker sépare les dépendances du cache de poids
- **Sous-titre :** Frontend Streamlit · backend FastAPI/CLIP · volume `huggingface_cache`.
- **Visuel principal :** schéma éditable frontend → backend FastAPI/CLIP ↔ volume `huggingface_cache`, surmonté d’une séquence build → premier démarrage → redémarrage.
- **Annotations :** dépendances installées au build ; poids récupérés au démarrage si cache vide ; cache Windows indépendant.
- **Statut :** `docker compose config` validé ; build et redémarrage non testés.
- **Notes :** distinguer build et démarrage de l’application. La configuration Compose est validée, mais aucun build ou redémarrage Docker n’a été exécuté faute de moteur disponible.
- **Durée :** 1:10

## Slide 9 — Bilan

- **Layout :** 39 — Three column heading
- **Titre :** Résultat : un parcours testé, une limite connue, une suite claire
- **Sous-titre :** Le classement de catégorie ne vérifie pas l’authenticité.
- **Visuel principal :** trois KPI du template — 45 tests ; HTTP 200 ; 0,38 s observée sur l’image blanche synthétique.
- **Texte d’accompagnement :** Docker build et RAM à valider ; architecture hexagonale légère proposée comme évolution.
- **Notes :** conclure par les résultats, les limites et les prochaines vérifications.
- **Durée :** 0:40

## Vérification

- Total : **9 diapositives / 10:00**, comme l’ancienne présentation.
- Ordre conservé : couverture, rappel API, parcours API, CLIP, Transformers, cycle de vie, résultat, Docker, bilan.
- Layouts de contenu Atos variés ; aucune slide chapitre ajoutée.
- 67 formes PowerPoint éditables ; seule l’image réelle du spécimen est une image.
- Pas de footer ni de police forcés ; texte placé dans les placeholders.
- Dernières précisions `from_pretrained`, contrôle du cache, build vs démarrage et statut Docker intégrées aux slides existantes.
