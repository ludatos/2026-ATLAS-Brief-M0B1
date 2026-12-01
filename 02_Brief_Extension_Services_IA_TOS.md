# **Brief 2 : Extension de la Plateforme IA-TOS**

## Intégration Autonome de Briques Hugging Face \- Validation Compétence C6 Niveau 2 (Module 0\)

[Les 4 Sujets d'Extension au Choix	2](#heading=)

[Sujet 1 : Conformité RGPD & Anonymisation de Données Personnelles (NER)	2](#heading=)

[Sujet 2 : Routage Intelligent & Classification Zero-Shot de Tickets Support	4](#heading=)

[Sujet 3 : Dictée Vocale & Transcription de Notes d'Audit (Audio ASR)	6](#heading=)

[Sujet 4 : Contrôle & Tri Automatique de Pièces Justificatives (Vision CLIP)	8](#heading=)

[Modalités d'Évaluation & Soutenance C6 Niveau 2	11](#heading=)

# 

# **Les 4 Sujets d'Extension au Choix**

## **Sujet 1 : Conformité RGPD & Anonymisation de Données Personnelles (NER)**

Le But : Dans le cadre de l'instruction des dossiers de crédit et des litiges clients, la direction juridique exige le respect strict du RGPD. Avant tout archivage ou partage documentaire avec des tiers, la plateforme doit détecter et masquer automatiquement les Données Personnelles Identifiables (PII) : noms d'emprunteurs, entreprises, adresses.

La Description : L'apprenant intègre un modèle de Reconnaissance d'Entités Nommées (NER) issu de Hugging Face. L'API reçoit un texte brut contenant des informations sensibles et renvoie la liste détaillée des entités détectées ainsi que le texte intégral anonymisé où chaque nom est substitué par un marqueur normalisé (\[PER\], \[ORG\], \[LOC\]).

Modèle recommandé & Liens :

* **Modèle standard :** https\://huggingface.co/dslim/bert-base-NER (Multilingue et anglais, \~400 Mo, ultra rapide sur CPU).  
* **Alternative française :** https\://huggingface.co/Jean-Baptiste/camembert-ner (Spécialisé français, \~440 Mo).  
* **Tâche Pipeline HF :** pipeline('ner', model='dslim/bert-base-NER', aggregation\_strategy='simple')

Exemple concret d'exécution du modèle :

| `from transformers import pipelinener = pipeline('ner', model='dslim/bert-base-NER', aggregation_strategy='simple')# Inférence sur un texte contenant des entitésresultat = ner('Monsieur Thomas Martin, cadre chez Atos a Paris, a sollicite un pret a Lyon.')# Affichage des entités extraitesfor e in resultat:    print(f"{e['entity_group']} : '{e['word']}' (Score : {round(e['score'], 3)})")# Résultat produit par le modèle :# PER : 'Thomas Martin' (Score : 0.994)# ORG : 'Atos' (Score : 0.987)# LOC : 'Paris' (Score : 0.998)# LOC : 'Lyon' (Score : 0.997)` |
| :---- |

Cahier des charges des schémas Pydantic à développer :

Vous devez coder vous-même les classes Pydantic dans backend/schemas.py selon les spécifications ci-dessous :

| Classe Pydantic | Attribut | Type | Rôle & Contraintes |
| :---- | :---- | :---- | :---- |
| AnonymizeRequest | texte | str | Texte brut à analyser (longueur min: 5 caractères). |
| EntityItem | entity\_group | str | Catégorie normalisée : 'PER', 'ORG', 'LOC', 'MISC'. |
|  | word | str | Sous-chaîne textuelle de l'entité extraite. |
|  | score | float | Indice de confiance du modèle compris entre 0.0 et 1.0. |
| AnonymizeResponse | original\_length | int | Nombre total de caractères du texte initial. |
|  | entities | list\[EntityItem\] | Liste ordonnée de toutes les entités identifiées. |
|  | anonymized\_text | str | Texte final où chaque entité est remplacée par \[PER\], \[ORG\] ou \[LOC\]. |

Réponse JSON attendue sur l'API (POST /process/anonymize \- Code HTTP 200\) :

| `{  "original_length": 86,  "entities": [    {"entity_group": "PER", "word": "Thomas Martin", "score": 0.994},    {"entity_group": "ORG", "word": "Atos", "score": 0.987},    {"entity_group": "LOC", "word": "Paris", "score": 0.998},    {"entity_group": "LOC", "word": "Lyon", "score": 0.997}  ],  "anonymized_text": "Monsieur [PER], cadre chez [ORG] a [LOC], a sollicite un pret a [LOC]."}` |
| :---- |

* **IHM Streamlit (03\_Anonymisation\_RGPD.py) :** Zone de saisie de texte, restitution des entités sous forme de badges colorés, texte expurgé et bouton de copie.

## **Sujet 2 : Routage Intelligent & Classification Zero-Shot de Tickets Support**

Le But : Le Service Desk et le centre d'assistance client de TOS reçoivent un volume élevé de demandes hétérogènes. L'objectif est d'orienter automatiquement chaque réclamation vers le bon pôle d'experts sans aucun ré-entraînement préalable, même lorsque de nouvelles catégories métier apparaissent au fil du temps.

La Description : L'apprenant exploite un modèle de classification Zero-Shot fondé sur l'inférence en langage naturel (NLI). L'API reçoit le texte d'un ticket ainsi qu'une liste dynamique de catégories cibles. Le modèle calcule la distribution de probabilité et sélectionne le département destinataire avec son indice de certitude.

Modèle recommandé & Liens :

* **Modèle standard :** https\://huggingface.co/MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli (Multilingue et français natif, \~500 Mo).  
* **Alternative légère :** https\://huggingface.co/cmarkea/distilcamembert-base-nli (Version française distillée ultra légère, \~260 Mo).  
* **Tâche Pipeline HF :** pipeline('zero-shot-classification', model='MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli')

Exemple concret d'exécution du modèle :

| `from transformers import pipelineclassifier = pipeline('zero-shot-classification', model='MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli')out = classifier(    'Ma carte bancaire est bloquée au distributeur.',    candidate_labels=['Banque / Paiement', 'Ressources Humaines', 'Informatique / VPN'])print('Labels :', out['labels'])print('Top Score :', round(out['scores'][0], 3))# Résultat produit par le modèle :# Labels : ['Banque / Paiement', 'Ressources Humaines', 'Informatique / VPN']# Top Score : 0.665 (Détecté en tête avec 66.5 % de certitude)` |
| :---- |

Cahier des charges des schémas Pydantic à développer :

| Classe Pydantic | Attribut | Type | Rôle & Contraintes |
| :---- | :---- | :---- | :---- |
| TicketRouteRequest | ticket\_text | str | Texte descriptif de l'incident ou de la demande (longueur min: 10). |
|  | categories | list\[str\] | Liste dynamique des départements ou thèmes cibles (min 2 catégories). |
| CategoryScore | category | str | Libellé de la catégorie évaluée. |
|  | score | float | Probabilité prédite comprise entre 0.0 et 1.0. |
| TicketRouteResponse | top\_category | str | Catégorie ayant obtenu le score le plus élevé. |
|  | confidence | float | Indice de certitude associé à la catégorie retenue. |
|  | distribution | list\[CategoryScore\] | Classement ordonné de toutes les catégories avec leurs probabilités. |

Réponse JSON attendue sur l'API (POST /tickets/route \- Code HTTP 200\) :

| `{  "top_category": "Banque / Paiement",  "confidence": 0.665,  "distribution": [    {"category": "Banque / Paiement", "score": 0.665},    {"category": "Ressources Humaines", "score": 0.178},    {"category": "Informatique / VPN", "score": 0.157}  ]}` |
| :---- |

* **IHM Streamlit (03\_Routage\_Tickets.py) :** Saisie du ticket, sélection dynamique des catégories via st.multiselect, graphique st.bar\_chart des probabilités.

## **Sujet 3 : Dictée Vocale & Transcription de Notes d'Audit (Audio ASR)**

Le But : Sur le terrain ou en agence, les auditeurs et chargés d'affaires de TOS réalisent des entretiens avec les porteurs de projets. Rédiger un compte-rendu textuel au clavier représente une charge administrative chronophage. Le but est d'offrir une fonctionnalité de dictée vocale à chaud capturant la voix au microphone pour la convertir instantanément en texte horodaté.

La Description : L'apprenant encapsule le modèle Whisper Tiny d'OpenAI via Hugging Face. L'interface Streamlit enregistre la voix de l'analyste et envoie les octets du fichier audio à l'API FastAPI. Le microservice exécute la transcription automatique de la parole (ASR) et retourne le texte avec les métadonnées de durée et de temps d'inférence.

Modèle recommandé & Liens :

* **Modèle standard :** https\://huggingface.co/openai/whisper-tiny (Modèle multilingue officiel, seulement 150 Mo, inférence en \< 1 seconde sur CPU).  
* **Tâche Pipeline HF :** pipeline('automatic-speech-recognition', model='openai/whisper-tiny')

Exemple concret d'exécution du modèle :

| `from transformers import pipelineasr = pipeline('automatic-speech-recognition', model='openai/whisper-tiny')# Inférence sur un fichier audio mono 16 kHzout = asr('note_vocale.wav')print('Texte transcrit :', out['text'])# Résultat produit par le modèle :# Texte transcrit : "Note d'audit pour le dossier client 42, le bilan comptable presente une excellente liquidite."` |
| :---- |

Cahier des charges des schémas Pydantic à développer :

Note : La requête HTTP POST /audio/transcribe reçoit un fichier binaire audio via UploadFile (multipart/form-data) de FastAPI. Seul le schéma de réponse est requis :

| Classe Pydantic | Attribut | Type | Rôle & Contraintes |
| :---- | :---- | :---- | :---- |
| AudioTranscribeResponse | filename | str | Nom d'origine du fichier audio envoyé. |
|  | transcription | str | Texte intégral transcrit par le modèle Whisper. |
|  | language | str | Code langue détecté (valeur par défaut : 'fr'). |
|  | execution\_time\_seconds | float | Durée du traitement algorithmique en secondes. |

Réponse JSON attendue sur l'API (POST /audio/transcribe \- Code HTTP 200\) :

| `{  "filename": "enregistrement_note.wav",  "transcription": "Note d'audit pour le dossier client 42, le bilan comptable presente une excellente liquidite.",  "language": "fr",  "execution_time_seconds": 0.82}` |
| :---- |

* **IHM Streamlit (03\_Dictee\_Vocale.py) :** Composant natif st.audio\_input() pour enregistrer sa voix, lecteur audio intégré st.audio(), compte-rendu exportable.

## 

## **Sujet 4 : Contrôle & Tri Automatique de Pièces Justificatives (Vision CLIP)**

Le But : Lors de la constitution d'un dossier de crédit, les clients téléversent leurs pièces justificatives en vrac. Les analystes perdent un temps précieux à vérifier manuellement si le document déposé correspond à la pièce requise. Le but est de créer un contrôleur automatique de pièces par Vision par Ordinateur capable de reconnaître le type de document soumis.

La Description : L'apprenant utilise le modèle multimodal CLIP (Contrastive Language-Image Pre-Training) d'OpenAI. L'API reçoit une image téléversée (carte d'identité, relevé de compte, chèque bancaire, page blanche) et une liste de libellés attendus. Le modèle calcule la similarité sémantique image-texte et renvoie la nature du document identifié avec son indice de certitude.

Modèle recommandé & Liens :

* **Modèle standard :** https\://huggingface.co/openai/clip-vit-base-patch32 (\~300 Mo, modèle multimodal éprouvé, inférence en \< 100 ms sur CPU).  
* **Tâche Pipeline HF :** pipeline('zero-shot-image-classification', model='openai/clip-vit-base-patch32')

Où trouver des données de test (Images de documents) :

Pour tester votre modèle CLIP, vous pouvez vous procurer ou créer des images de test via plusieurs canaux :

* **1\. Datasets Hugging Face :** Sur Hugging Face Datasets : le jeu de données public aharley/rvl\_cdip (https\://huggingface.co/datasets/aharley/rvl\_cdip) ou nielsr/docvqa\_1200\_examples (https\://huggingface.co/datasets/nielsr/docvqa\_1200\_examples) regroupe des milliers de scans de documents classés (factures, formulaires, lettres).  
* **2\. Spécimens du domaine public :** Sur Wikimedia Commons : les banques de spécimens libres de droits (https\://commons.wikimedia.org/wiki/Category:Specimens\_of\_identity\_documents) proposent des images factices de cartes d'identité, passeports d'entraînement, chèques spécimens et relevés de compte.  
* **3\. Création synthétique en Python :** Génération locale immédiate en Python (Pillow) : vous pouvez créer des images de test synthétiques directement dans tests/data/ en 3 lignes de code sans aucun téléchargement externe.

| *`# Script rapide pour générer vos images de test dans tests/data/`*`from PIL import Image, ImageDraw# 1. Image blanche neutre (blank paper)img_blank = Image.new('RGB', (300, 300), color='white')img_blank.save('tests/data/sample_blank.png')# 2. Faux relevé bancaire synthétique (bank statement)img_doc = Image.new('RGB', (400, 500), color='white')d = ImageDraw.Draw(img_doc)d.text((20, 20), 'RELEVE DE COMPTE BANCAIRE / BANK STATEMENT', fill='black')d.text((20, 60), 'Solde crediteur : 4 520,00 EUR', fill='black')img_doc.save('tests/data/sample_rib.png')` |
| :---- |

Exemple concret d'exécution du modèle :

| `from transformers import pipelinefrom PIL import Imageclassifier = pipeline('zero-shot-image-classification', model='openai/clip-vit-base-patch32')# Chargement d'une image de test (ex: scan de document ou image neutre)img = Image.open('specimen_rib.jpg')res = classifier(img, candidate_labels=['identity card', 'bank statement', 'bank check', 'blank paper'])print('Top label :', res[0]['label'])print('Score :', round(res[0]['score'], 3))# Résultat produit par le modèle :# Top label : bank statement# Score : 0.784 (Reconnu comme relevé bancaire avec 78.4 % de certitude)` |
| :---- |

Cahier des charges des schémas Pydantic à développer :

Note : La requête HTTP POST /vision/classify-document reçoit le fichier image via UploadFile (multipart/form-data) de FastAPI. Seul le schéma de réponse est requis :

| Classe Pydantic | Attribut | Type | Rôle & Contraintes |
| :---- | :---- | :---- | :---- |
| DocumentClassScore | label | str | Libellé candidat évalué par le modèle multimodal. |
|  | score | float | Probabilité d'adéquation comprise entre 0.0 et 1.0. |
| DocumentClassificationResponse | filename | str | Nom du fichier image téléversé. |
|  | detected\_document | str | Libellé ayant obtenu la probabilité maximale. |
|  | confidence | float | Indice de certitude de la détection (entre 0.0 et 1.0). |
|  | candidates | list\[DocumentClassScore\] | Distribution complète des scores pour l'ensemble des libellés. |

Réponse JSON attendue sur l'API (POST /vision/classify-document \- Code HTTP 200\) :

| `{  "filename": "specimen_rib.jpg",  "detected_document": "bank statement",  "confidence": 0.784,  "candidates": [    {"label": "bank statement", "score": 0.784},    {"label": "identity card", "score": 0.121},    {"label": "bank check", "score": 0.082},    {"label": "blank paper", "score": 0.013}  ]}` |
| :---- |

* **IHM Streamlit (03\_Controle\_Documents.py) :** Composant st.file\_uploader(), prévisualisation st.image(), badge de validation de conformité et jauge de confiance.

# **Modalités d'Évaluation & Soutenance C6 Niveau 2**

L'évaluation s'effectue sous la forme d'une démonstration individuelle de 10 minutes en direct avec le formateur. L'apprenant doit présenter son code, lancer les tests automatisés et faire une démonstration interactive sur Streamlit.

| Composant évalué | Exigence technique (Niveau 2 C6) | Critère de succès |
| :---- | :---- | :---- |
| 1\. Architecture & Packaging | Création d'un module dédié dans src/iatos\_core/ et instanciation en Singleton dans le lifespan. | Aucun rechargement du modèle par requête |
| 2\. Contrat Pydantic v2 | Conception autonome des Request/Response dans backend/schemas.py selon le cahier des charges. | Documentation Swagger (/docs) interactive et typée |
| 3\. Endpoint FastAPI | Nouvelle route fonctionnelle renvoyant le code HTTP 200 et gérant les erreurs 422\. | Réponse JSON conforme au schéma contractuel |
| 4\. Interface Streamlit | Création de la page frontend/pages/03\_...py connectée au backend. | Restitution visuelle claire (badges, bar chart, audio, image) |
| 5\. Tests Automatisés | Écriture d'un test d'intégration dans tests/ exécuté avec uv run pytest. | Suite de tests 100 % verte |

| \[Conseil de Réussite\] Pour tester vos endpoints avant même de coder Streamlit, utilisez l'interface Swagger native accessible sur http\://localhost:8000/docs. Elle vous permet d'exécuter des requêtes interactives et de valider vos payloads JSON en quelques secondes. |
| :---- |

