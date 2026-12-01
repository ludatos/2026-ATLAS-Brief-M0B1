-- Validation analytique du Data Mart crédit.
-- Les bornes de taux_endettement sont des fractions : 0.35 = 35 %.

-- 1. Taux d'octroi moyen et montants demandés par tranche d'âge.
SELECT
    CASE
        WHEN client.age < 25 THEN '< 25 ans'
        WHEN client.age < 40 THEN '25-39 ans'
        WHEN client.age < 55 THEN '40-54 ans'
        ELSE '55 ans et plus'
    END AS tranche_age,
    COUNT(*) AS nombre_demandes,
    ROUND(AVG(fait.decision_octroi) * 100.0, 2) AS taux_octroi_pourcent,
    ROUND(SUM(fait.montant_demande), 2) AS montant_total_demande
FROM fct_demandes_credit AS fait
JOIN dim_client AS client ON client.client_key = fait.client_key
GROUP BY
    CASE
        WHEN client.age < 25 THEN '< 25 ans'
        WHEN client.age < 40 THEN '25-39 ans'
        WHEN client.age < 55 THEN '40-54 ans'
        ELSE '55 ans et plus'
    END
ORDER BY MIN(client.age);

-- 2. Score de crédit moyen par situation de logement et type de contrat.
SELECT
    situation.situation_logement,
    situation.type_contrat,
    COUNT(*) AS nombre_demandes,
    ROUND(AVG(fait.score_credit), 2) AS score_credit_moyen
FROM fct_demandes_credit AS fait
JOIN dim_situation_pro AS situation
    ON situation.situation_key = fait.situation_key
GROUP BY situation.situation_logement, situation.type_contrat
ORDER BY situation.situation_logement, situation.type_contrat;

-- 3. Taux de dossiers avec incident précédent selon le seuil de 35 % d'endettement.
SELECT
    CASE
        WHEN fait.taux_endettement > 0.35 THEN '> 35 %'
        ELSE '<= 35 %'
    END AS tranche_endettement,
    COUNT(*) AS nombre_demandes,
    SUM(CASE WHEN historique.incident_precedent <> 'aucun' THEN 1 ELSE 0 END)
        AS dossiers_avec_incident,
    ROUND(
        100.0 * SUM(
            CASE WHEN historique.incident_precedent <> 'aucun' THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS taux_incident_pourcent
FROM fct_demandes_credit AS fait
JOIN dim_historique_financier AS historique
    ON historique.historique_key = fait.historique_key
GROUP BY
    CASE
        WHEN fait.taux_endettement > 0.35 THEN '> 35 %'
        ELSE '<= 35 %'
    END
ORDER BY MIN(fait.taux_endettement);

-- Résultats de validation locale sur le Parquet final via SQLite en mémoire.
-- Ils valident les requêtes et la jointure ; aucune base PostgreSQL n'a été écrite.
--
-- Requête 1
-- tranche_age   | nombre_demandes | taux_octroi_pourcent | montant_total_demande
-- < 25 ans      | 129             | 37.98               | 2001200.00
-- 25-39 ans     | 441             | 39.68               | 6883200.00
-- 40-54 ans     | 493             | 36.11               | 7446600.00
-- 55 ans et plus| 137             | 36.50               | 2222100.00
--
-- Requête 2
-- situation_logement | type_contrat | nombre_demandes | score_credit_moyen
-- INCONNU            | CDD          | 3               | 563.03
-- INCONNU            | CDI          | 15              | 587.33
-- INCONNU            | Independant  | 2               | 624.25
-- INCONNU            | Sans_Emploi  | 2               | 567.05
-- heberge_gratuit    | CDD          | 11              | 592.01
-- heberge_gratuit    | CDI          | 59              | 594.42
-- heberge_gratuit    | INCONNU      | 1               | 716.70
-- heberge_gratuit    | Independant  | 3               | 607.03
-- heberge_gratuit    | Sans_Emploi  | 2               | 567.50
-- locataire          | CDD          | 65              | 601.62
-- locataire          | CDI          | 356             | 597.81
-- locataire          | INCONNU      | 11              | 620.30
-- locataire          | Independant  | 60              | 608.48
-- locataire          | Sans_Emploi  | 19              | 587.30
-- proprietaire       | CDD          | 98              | 600.70
-- proprietaire       | CDI          | 407             | 598.31
-- proprietaire       | INCONNU      | 10              | 598.93
-- proprietaire       | Independant  | 52              | 589.16
-- proprietaire       | Sans_Emploi  | 24              | 613.43
--
-- Requête 3
-- tranche_endettement | nombre_demandes | dossiers_avec_incident | taux_incident_pourcent
-- <= 35 %             | 1055            | 185                    | 17.54
-- > 35 %              | 145             | 30                     | 20.69
