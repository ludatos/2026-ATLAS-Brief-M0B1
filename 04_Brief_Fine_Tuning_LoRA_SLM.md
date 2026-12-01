# **Spécialisation de SLM par Fine-Tuning LoRA**

## Adaptation Efficace (PEFT / QLoRA) sur GPU Éphémère & Extraction de Tickets en JSON Strict (Module 1\)

[SLM par Fine-Tuning LoRA	2](#slm-par-fine-tuning-lora)

[Contexte Métier & Enjeu Industriel	2](#contexte-métier-&-enjeu-industriel)

[Compétences du Référentiel Officiel Atlas Visées	2](#compétences-du-référentiel-officiel-atlas-visées)

[Modalités Pédagogiques	3](#modalités-pédagogiques)

[Données Fournies et Schéma JSON Contractuel	3](#données-fournies-et-schéma-json-contractuel)

[Schéma de Sortie Déterministe Pydantic	3](#schéma-de-sortie-déterministe-pydantic)

[Démarche Opérationnelle Pas à Pas	4](#démarche-opérationnelle-pas-à-pas)

[Étape 1 : Diagnostic du Modèle Brut (Baseline Zero-Shot)	4](#étape-1-:-diagnostic-du-modèle-brut-\(baseline-zero-shot\))

[Étape 2 : Configuration QLoRA et Paramétrage PEFT	4](#étape-2-:-configuration-qlora-et-paramétrage-peft)

[Étape 3 : Entraînement Supervisé avec SFTTrainer	4](#étape-3-:-entraînement-supervisé-avec-sfttrainer)

[Étape 4 : Sauvegarde de l'Adaptateur Léger et Évaluation	4](#étape-4-:-sauvegarde-de-l'adaptateur-léger-et-évaluation)

[Livrables Attendus et Critères d'Évaluation	5](#livrables-attendus-et-critères-d'évaluation)

[Livrables Obligatoires	5](#livrables-obligatoires)

[Critères d'Évaluation de la Compétence C5	5](#critères-d'évaluation-de-la-compétence-c5)

[Annexe	6](#annexe)

[Google Collab et installation de modèle	6](#google-collab-et-installation-de-modèle)

[Exemple de Prompt	6](#exemple-de-prompt)

[Exemple de réclamation pour tester	7](#exemple-de-réclamation-pour-tester)

# 

# **SLM par Fine-Tuning LoRA** {#slm-par-fine-tuning-lora}

## **Contexte Métier & Enjeu Industriel** {#contexte-métier-&-enjeu-industriel}

Au sein de la plateforme IA-TOS Intellicenter, le centre de relations clients reçoit chaque jour des milliers de messages libres (déclarations de sinistres urgentes, signalements de prélèvements suspects, contestations d'agios ou demandes d'attestation d'assurance). Aujourd'hui, ces messages textuels non structurés créent des goulots d'étranglement majeurs : les gestionnaires humains passent jusqu'à 40 % de leur temps à qualifier manuellement les dossiers, identifier le niveau d'urgence et extraire les entités clés (montant du litige, identifiant du contrat, date de l'incident).

Utiliser un grand modèle de langage généraliste commercial (type GPT-4 ou Claude 3.5 Sonnet) pour cette tâche présente trois verrous majeurs :

* Coûts financiers prohibitifs : Facturation de millions de tokens par mois pour une tâche d'extraction répétitive.  
* Latence inacceptable : 1 500 à 2 500 millisecondes par appel API, incompatible avec un routage de tickets en flux continu.  
* Instabilité de format : Risque récurrent d'hallucination ou d'omission d'accolades, cassant les parsers Pydantic en aval.

La solution industrielle retenue par IA-TOS consiste à spécialiser un petit modèle de langage souverain (SLM \- Small Language Model) comme Qwen-2.5-0.5B-Instruct ou Qwen-2.5-1.5B-Instruct à l'aide de la méthode LoRA (Low-Rank Adaptation) et de la quantification 4-bit (QLoRA). L'objectif : obtenir un micro-modèle local capable d'extraire instantanément un schéma JSON 100 % valide en moins de 50 millisecondes, tout en s'exécutant sur des ressources de calcul légères et gratuites (GPU Google Colab T4).

## **Compétences du Référentiel Officiel Atlas Visées** {#compétences-du-référentiel-officiel-atlas-visées}

* C5 (Niveau 1\) : Adapter et fine-tuner un modèle de langage pré-entraîné avec la technique LoRA/PEFT en calibrant les hyperparamètres d'apprentissage (rank r, alpha, learning rate, batch size) sur un jeu de données supervisé spécifique.  
* C8 (Niveau 1\) : Évaluer rigoureusement la qualité d'un modèle de génération de texte en mesurant le taux de conformité syntaxique JSON et la fidélité de l'extraction d'entités par rapport à une vérité terrain annotée.

## **Modalités Pédagogiques** {#modalités-pédagogiques}

* Format de travail : Travail individuel ou en binôme.  
* Durée estimée : 2 heures (session de l'après-midi du Module 1).  
* Environnement technique : Google Colab (GPU T4 gratuit), Hugging Face Transformers, PEFT, TRL (SFTTrainer), BitsAndBytes.

# **Données Fournies et Schéma JSON Contractuel** {#données-fournies-et-schéma-json-contractuel}

Le jeu de données fourni dans votre environnement est tickets\_nlp\_dataset.jsonl (120 exemples de réclamations réelles IA-TOS). Chaque ligne comporte une instruction système, le message brut de l'assuré en entrée, et la réponse cible au format JSON strict.

## **Schéma de Sortie Déterministe Pydantic** {#schéma-de-sortie-déterministe-pydantic}

Le SLM fine-tuné doit restituer rigoureusement le JSON suivant, sans aucun texte introductif ni conclusion bavarde :

| `{  "ticket_id": "TCK-1042",  "client_id": "CLI-20412",  "categorie": "fraude_cb",  "urgence": "haute",  "sentiment": "tres_en_colere",  "entites": {    "montant": 1500.0,    "devise": "EUR",    "dossier_concerne": "DOS-10254"  },  "action_sop": "bloquer_carte_et_enquete_fraude"}` |
| :---- |

# **Démarche Opérationnelle Pas à Pas** {#démarche-opérationnelle-pas-à-pas}

## **Étape 1 : Diagnostic du Modèle Brut (Baseline Zero-Shot)** {#étape-1-:-diagnostic-du-modèle-brut-(baseline-zero-shot)}

Sur Google Colab, chargez le modèle de base Qwen-2.5-0.5B-Instruct sans adaptateur. Soumettez-lui 5 réclamations clients en lui demandant de répondre en JSON. Constatez les limites : bavardages de politesse ('Voici le JSON demandé...'), balises Markdown superflues, clés inventées ou oubli d'accolades fermantes rendant le json.loads() impossible.

## **Étape 2 : Configuration QLoRA et Paramétrage PEFT** {#étape-2-:-configuration-qlora-et-paramétrage-peft}

Configurez la quantification 4-bit avec BitsAndBytes (NF4 \- NormalFloat4) et préparez la configuration LoRA :

* Rang LoRA (r \= 16\) : Dimension des matrices de projection de bas rang.  
* Alpha LoRA (lora\_alpha \= 32\) : Facteur d'échelle d'apprentissage de la mise à jour.  
* Modules cibles (target\_modules) : Les projections d'attention \['q\_proj', 'k\_proj', 'v\_proj', 'o\_proj'\].  
* Taux de dropout (lora\_dropout \= 0.05) : Régularisation anti-surapprentissage.

Vérifiez le rapport de paramètres entraînables : moins de 0.8 % des poids du modèle doivent être actifs, ce qui garantit une consommation VRAM inférieure à 4.5 Go \!

## **Étape 3 : Entraînement Supervisé avec SFTTrainer** {#étape-3-:-entraînement-supervisé-avec-sfttrainer}

Utilisez la classe SFTTrainer de la bibliothèque TRL pour exécuter l'apprentissage supervisé sur 3 époques. Appliquez un learning rate de 2e-4 avec un ordonnanceur cosinus (cosine scheduler). Surveillez la courbe de perte (Training Loss) qui doit décroître de façon fluide sous 0.35.

## **Étape 4 : Sauvegarde de l'Adaptateur Léger et Évaluation** {#étape-4-:-sauvegarde-de-l'adaptateur-léger-et-évaluation}

Une fois l'apprentissage terminé, sauvegardez l'adaptateur LoRA avec model.save\_pretrained('lora\_ticket\_qualifier'). Notez l'extrême légèreté du dossier : l'adaptateur ne pèse qu'environ 15 à 25 Mo (contre plusieurs gigaoctets pour un modèle complet) \!

Évaluez le modèle fine-tuné sur 20 tickets de test inédits : calculez le taux de validité JSON (100 % requis) et la précision de classification de la catégorie et du niveau d'urgence.

# **Livrables Attendus et Critères d'Évaluation** {#livrables-attendus-et-critères-d'évaluation}

## **Livrables Obligatoires** {#livrables-obligatoires}

* 1\. Le Notebook ou Notebook Google Colab exécuté de bout en bout avec affichage des courbes d'entraînement et des métriques de test.  
* 2\. Le dossier d'artefact de l'adaptateur LoRA sérialisé (adapter\_model.safetensors et adapter\_config.json).  
* 3\. Un script Python de test d'inférence autonome démontrant le chargement de l'adaptateur et la validation JSON avec json.loads().

## **Critères d'Évaluation de la Compétence C5** {#critères-d'évaluation-de-la-compétence-c5}

* Rigueur du paramétrage QLoRA (30%) : Bonne sélection des couches cibles et respect du budget mémoire GPU T4.  
* Qualité de l'entraînement (30%) : Décroissance régulière de la perte d'apprentissage sans surapprentissage flagrant.  
* Conformité du contrat JSON (30%) : 100 % des sorties de test sont des dictionnaires JSON valides parsables sans erreur.  
* Mesure de latence (10%) : Temps d'inférence moyen inférieur à 100 ms par ticket.

# **Annexe** {#annexe}

## **Google Collab et installation de modèle** {#google-collab-et-installation-de-modèle}

\!pip install \-q transformers accelerate torch

`import json`  
`import torch`  
`from transformers import AutoModelForCausalLM, AutoTokenizer`

`model_id = "Qwen/Qwen2.5-0.5B-Instruct"`

`tokenizer = AutoTokenizer.from_pretrained(model_id)`  
`model = AutoModelForCausalLM.from_pretrained(`  
    `model_id, torch_dtype=torch.float16, device_map="auto"`  
`)`

## **Exemple de Prompt** {#exemple-de-prompt}

`system_prompt = (`  
    `"Tu es un assistant de service client. Extrais les informations de la"`	  
    `" réclamation au format JSON avec les clés : 'categorie', 'numero_commande',"`  
    `" 'urgence' (faible, moyenne, haute) et 'action_demandee'."`  
`)`

`for i, texte in enumerate(reclamations, 1):`  
  `messages = [`  
      `{"role": "system", "content": system_prompt},`  
      `{"role": "user", "content": texte},`  
  `]`

  `prompt = tokenizer.apply_chat_template(`  
      `messages, tokenize=False, add_generation_prompt=True`  
  `)`  
  `inputs = tokenizer([prompt], return_tensors="pt").to(model.device)`

  `# max_new_tokens volontairement limité à 120 pour favoriser la troncature sur les réponses bavardes`  
  `outputs = model.generate(**inputs, max_new_tokens=120, temperature=0.7)`  
  `reponse = tokenizer.decode(`  
      `outputs[0][inputs.input_ids.shape[1] :], skip_special_tokens=True`  
  `)`

## **Exemple de réclamation pour tester** {#exemple-de-réclamation-pour-tester}

`reclamations = [`  
    `(`  
        `"Bonjour, j'ai commandé une cafetière le 12 octobre (commande #8842) et"`  
        `" elle est arrivée avec le verseur cassé. Je veux un remboursement."`  
    `),`  
    `(`  
        `"Cela fait 3 semaines que j'attends mon colis #9910 ! Le suivi ne bouge"`  
        `" plus depuis lundi dernier, c'est inadmissible."`  
    `),`  
    `(`  
        `"Vous m'avez facturé deux fois l'abonnement mensuel ce mois-ci (29,99€"`  
        `" x 2). Merci de recréditer ma carte rapidement."`  
    `),`  
    `(`  
        `"Le pull reçu ne correspond pas à la taille indiquée sur votre site, il"`  
        `" taille beaucoup trop petit. Comment faire un échange ?"`  
    `),`  
    `(`  
        `"Impossible de me connecter à mon espace client depuis votre mise à"`  
        `" jour d'hier, mon mot de passe n'est plus reconnu."`  
    `),`  
`]`

