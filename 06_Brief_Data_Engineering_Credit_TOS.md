# **Brief 6 : Data Engineering & Schéma en Étoile pour le Scoring Crédit**

## Modélisation Dimensionnelle, Persistance SQLAlchemy & Nettoyage Avancé sur Données Brutes (Module 2\)

[Data Engineering & Schéma en Étoile	2](#data-engineering-&-schéma-en-étoile)

[Contexte Métier & Enjeu Industriel	2](#contexte-métier-&-enjeu-industriel)

[Compétences du Référentiel Officiel Atlas Visées	2](#compétences-du-référentiel-officiel-atlas-visées)

[Étape 1 \- Modélisation en Schéma en Étoile & SQLAlchemy ORM	3](#étape-1---modélisation-en-schéma-en-étoile-&-sqlalchemy-orm)

[Décomposition Faits vs Dimensions	3](#décomposition-faits-vs-dimensions)

[Déclaration du Schéma avec SQLAlchemy ORM	3](#déclaration-du-schéma-avec-sqlalchemy-orm)

[Étape 2 \- Data Preparation Avancée, Format Parquet & Ingestion	4](#étape-2---data-preparation-avancée,-format-parquet-&-ingestion)

[Diagnostic Visuel de Complétude avec Missingno	4](#diagnostic-visuel-de-complétude-avec-missingno)

[Stratégie d'Imputation Intelligente (Smart Imputation)	4](#stratégie-d'imputation-intelligente-\(smart-imputation\))

[Détection et Filtrage des Anomalies Multivariées	5](#détection-et-filtrage-des-anomalies-multivariées)

[Stockage Pivot Apache Parquet & Ingestion Batch dans PostgreSQL	5](#stockage-pivot-apache-parquet-&-ingestion-batch-dans-postgresql)

[Requêtes SQL Analytiques de Validation	5](#requêtes-sql-analytiques-de-validation)

[Livrables Attendus et Critères d'Évaluation	6](#livrables-attendus-et-critères-d'évaluation)

[Livrables Techniques Obligatoires	6](#livrables-techniques-obligatoires)

[Critères d'Évaluation des Compétences	6](#critères-d'évaluation-des-compétences)

# 

# **Data Engineering & Schéma en Étoile** {#data-engineering-&-schéma-en-étoile}

## **Contexte Métier & Enjeu Industriel** {#contexte-métier-&-enjeu-industriel}

Au sein de la plateforme décisionnelle IA-TOS Intellicenter, le service d'octroi de crédits traite des milliers de demandes de financement hebdomadaires. Lors du Module 1, vous avez entraîné des modèles de Machine Learning sur un extrait structuré de données. Cependant, en environnement opérationnel réel, les données collectées par le système d'information bancaire arrivent brutes (RAW) : elles comportent des valeurs manquantes informatives, des incohérences métiers saisies par les utilisateurs, des types de données dégradés, et des profils aberrants indétectables par de simples filtres univariés.

De plus, l'exploitation analytique de fichiers CSV plats monolithiques de plusieurs millions de lignes pose des problèmes critiques en production : redondance massive des libellés textuels, lenteur prohibitive des requêtes temporelles, absence totale d'intégrité référentielle et impossibilité d'auditer les flux pour se conformer aux exigences de l'AI Act.

La direction technique d'IA-TOS exige la mise en place d'un pipeline d'ingénierie complet en deux étapes :

* 1\. Étape 1 (Mardi après-midi) : Concevoir et implémenter un Schéma en Étoile (Star Schema selon Ralph Kimball) persisté dans une base relationnelle PostgreSQL à l'aide de l'ORM SQLAlchemy.  
* 2\. Étape 2 (Mercredi matin) : Développer un pipeline de Data Preparation avancée avec Pandas sur les données brutes (audit missingno, Smart Imputation, détection d'anomalies Isolation Forest), exporter en format pivot Apache Parquet et réaliser l'ingestion massive sécurisée dans PostgreSQL.

## **Compétences du Référentiel Officiel Atlas Visées** {#compétences-du-référentiel-officiel-atlas-visées}

* C3 (Niveau 1+2) : Concevoir et exécuter un pipeline de préparation de données structurées intégrant un audit visuel de complétude, une imputation multivariée intelligente et un filtrage des anomalies multivariées.  
* C2 (Niveau 1\) : Identifier les attributs sensibles, les variables proxies et les anomalies statistiques afin de prévenir les risques de biais dans la chaîne d'alimentation du modèle.

# **Étape 1 \- Modélisation en Schéma en Étoile & SQLAlchemy ORM** {#étape-1---modélisation-en-schéma-en-étoile-&-sqlalchemy-orm}

Dans cette première phase, vous devez décomposer le modèle de données relationnel du crédit en appliquant la méthodologie de modélisation dimensionnelle de Ralph Kimball.

## **Décomposition Faits vs Dimensions** {#décomposition-faits-vs-dimensions}

En répondant aux deux questions fondamentales de Kimball (Qu'est-ce qu'on mesure ? Selon quels axes ?), vous devez structurer votre Data Mart autour d'une table de faits centrale et de trois tables de dimensions :

* Table de Faits 'fct\_demandes\_credit' : stocke les mesures numériques et les clés étrangères. Champs requis : id\_dossier (PK métier), date\_key (FK), client\_key (FK), situation\_key (FK), historique\_key (FK), montant\_demande, duree\_mois, taux\_endettement, score\_credit, decision\_octroi.  
* Dimension 'dim\_client' : stocke le profil démographique du candidat. Champs requis : client\_key (PK technique auto-incrémentée), id\_dossier\_source, age, sexe, statut\_marital, nationalite.  
* Dimension 'dim\_situation\_pro' : stocke le statut professionnel et résidentiel. Champs requis : situation\_key (PK technique), situation\_logement, anciennete\_emploi\_mois, type\_contrat, revenu\_mensuel.  
* Dimension 'dim\_historique\_financier' : stocke les antécédents bancaires. Champs requis : historique\_key (PK technique), epargne\_globale, nb\_credits\_actifs, incident\_precedent.

## **Déclaration du Schéma avec SQLAlchemy ORM** {#déclaration-du-schéma-avec-sqlalchemy-orm}

Dans un module Python schema\_star.py, déclarez vos entités à l'aide de la syntaxe déclarative de SQLAlchemy. Vous devez obligatoirement spécifier les types de données stricts, les contraintes de nullité (nullable=False sur les champs critiques), et les clés étrangères (ForeignKey) reliant les dimensions à la table de faits.

Rédigez la fonction d'initialisation init\_db(engine) qui exécute Base.metadata.create\_all(engine) pour matérialiser physiquement la structure dans votre base PostgreSQL.

# **Étape 2 \- Data Preparation Avancée, Format Parquet & Ingestion** {#étape-2---data-preparation-avancée,-format-parquet-&-ingestion}

Dans cette seconde phase, vous partez du fichier de données brutes non nettoyées credit\_risk\_raw\_dataset.csv pour bâtir la chaîne de transformation et alimenter votre schéma en étoile.

## 

## **Diagnostic Visuel de Complétude avec Missingno** {#diagnostic-visuel-de-complétude-avec-missingno}

Avant toute modification, réalisez un audit visuel rigoureux des données manquantes :

* Générez la matrice de nullité msno.matrix(df) pour identifier si les manques sont dispersés ou concentrés sur des blocs de dossiers.  
* Tracez la heatmap des corrélations de nullité msno.heatmap(df). Analysez si l'absence d'une information (ex. anciennete\_emploi\_mois) est corrélée à une autre variable (ex. type\_contrat Sans\_Emploi).

## 

## **Stratégie d'Imputation Intelligente (Smart Imputation)** {#stratégie-d'imputation-intelligente-(smart-imputation)}

L'imputation naïve par la médiane ou la moyenne fausse la variance statistique et dégrade les scores de détection de risque. Vous devez mettre en œuvre une stratégie multivariée moderne :

* Variables catégorielles : imputation par la modalité la plus fréquente ou création d'une modalité explicite 'INCONNU'.  
* Variables numériques continues : imputation prédictive à l'aide de KNNImputer (k=5 voisins) ou de la méthode MICE (IterativeImputer de Scikit-Learn ou miceforest). Justifiez votre choix dans le compte-rendu.

## 

## **Détection et Filtrage des Anomalies Multivariées** {#détection-et-filtrage-des-anomalies-multivariées}

Les contrôles univariés par écart interquartile (IQR) échouent à détecter les contradictions croisées. Vous devez démontrer ce phénomène sur les données :

* Prouvez que la règle IQR valide des dossiers contradictoires (ex. un candidat de 19 ans déclarant 18 ans d'ancienneté professionnelle).  
* Instanciez un modèle IsolationForest(contamination='auto', random\_state=42) sur l'espace multidimensionnel \[age, anciennete\_emploi\_mois, revenu\_mensuel, taux\_endettement\].  
* Extrayez le score continu via decision\_function. Isolez les observations ayant un score d'anomalie fortement négatif et appliquez un filtrage métier argumenté.

## **Stockage Pivot Apache Parquet & Ingestion Batch dans PostgreSQL** {#stockage-pivot-apache-parquet-&-ingestion-batch-dans-postgresql}

Une fois les données assainies, vous devez sauvegarder le DataFrame dans un fichier pivot credit\_risk\_clean.parquet avec compression Snappy intégrée. Mesurez le ratio de compression et le temps de relecture par rapport au CSV brut.

À l'aide d'un script ingestion\_datamart.py :

* Lisez le fichier Parquet avec Pandas.  
* Découpez le DataFrame pour peupler successivement les tables de dimensions, en générant les clés techniques uniques.  
* Réalisez la jointure de réconciliation pour mapper les clés techniques dans la table de faits fct\_demandes\_credit.  
* Injectez les données en base avec df.to\_sql(..., con=engine, if\_exists='append', index=False).

## **Requêtes SQL Analytiques de Validation** {#requêtes-sql-analytiques-de-validation}

Pour valider l'intérêt opérationnel du schéma en étoile, écrivez et exécutez trois requêtes SQL avec jointure directe :

* 1\. Taux d'octroi moyen et montant total emprunté par tranche d'âge du client.  
* 2\. Répartition du score de crédit moyen selon la situation de logement et le type de contrat.  
* 3\. Taux d'incidents précédents croisé avec le taux d'endettement supérieur à 35 %.

# **Livrables Attendus et Critères d'Évaluation** {#livrables-attendus-et-critères-d'évaluation}

## **Livrables Techniques Obligatoires** {#livrables-techniques-obligatoires}

* 1\. schema\_star.py : Le code SQLAlchemy définissant la structure relationnelle des 4 tables et les clés étrangères.  
* 2\. pipeline\_data\_prep.py (ou notebook) : Le pipeline complet documenté (audit missingno, Smart Imputation, Isolation Forest, export Parquet).  
* 3\. ingestion\_datamart.py : Le script assurant le peuplement ordonné et sécurisé de la base PostgreSQL.  
* 4\. validation\_queries.sql : Le fichier contenant les requêtes SQL analytiques et le résultat de leur exécution.  
* 5\. credit\_risk\_clean.parquet : L'artefact de données propre servant de zone de staging.

## **Critères d'Évaluation des Compétences** {#critères-d'évaluation-des-compétences}

* Conception du Schéma en Étoile (C7 \- 30%) : Respect des principes de Kimball, typage strict sous SQLAlchemy et intégrité référentielle infaillible.  
* Qualité de la Data Preparation (C3 \- 35%) : Pertinence de l'imputation multivariée et rigueur de la détection d'outliers avec Isolation Forest.  
* Maîtrise des flux Parquet & Ingestion SQL (C3 \- 20%) : Utilisation correcte du format colonnaire et robustesse du script d'ingestion.  
* Sensibilité Éthique & Qualité du Code (C2 \- 15%) : Identification des variables proxies et propreté du code Python/SQL.