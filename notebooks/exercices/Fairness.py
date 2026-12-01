"""
Module officiel d'Audit d'Equite (Fairness) - Formation IA-TOS (Module 2).
S'appuie sur la bibliotheque officielle Fairlearn (Microsoft) pour calculer
et visualiser le DIR, |Delta_DP| et |Delta_EO| (Slides 6 a 13).

Garanti 100% SANS EMOJI.
"""

from typing import List, Optional
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from fairlearn.metrics import MetricFrame, selection_rate, true_positive_rate


def audit_pair_fairness(
    y_true: pd.Series,
    y_pred: np.ndarray,
    sensitive_series: pd.Series,
    test_group: str,
    ref_group: str,
    axe_nom: str = "",
) -> dict:
    """Calcule le DIR, |Delta_DP| et |Delta_EO| entre un groupe teste et un groupe de reference
    en utilisant le MetricFrame de Fairlearn.
    
    Parametres :
    - y_true : Vraies etiquettes cibles (Series Pandas)
    - y_pred : Predictions du modele (0 ou 1)
    - sensitive_series : Colonne de l'attribut sensible (Series Pandas)
    - test_group : Nom de la modalite testee (ex: "UE", "F", "Jeune_<25")
    - ref_group : Nom de la modalite de reference (ex: "FR", "M", "Adulte_25_59")
    - axe_nom : Libelle optionnel de l'axe pour le graphique
    """
    # 1. Filtre pour n'isoler que les deux groupes compares
    mask = sensitive_series.isin([test_group, ref_group])
    
    # 2. Calcul des metriques fondamentales par groupe via MetricFrame (Fairlearn)
    mf = MetricFrame(
        metrics={
            "Taux_octroi": selection_rate,
            "TPR": true_positive_rate
        },
        y_true=y_true[mask],
        y_pred=y_pred[mask],
        sensitive_features=sensitive_series[mask]
    )

    # 3. Extraction des metriques pour chaque groupe
    sr_test = mf.by_group.loc[test_group, "Taux_octroi"]
    sr_ref = mf.by_group.loc[ref_group, "Taux_octroi"]
    tpr_test = mf.by_group.loc[test_group, "TPR"]
    tpr_ref = mf.by_group.loc[ref_group, "TPR"]

    # 4. Deduction des metriques officielles d'equite
    dir_ratio = sr_test / sr_ref if sr_ref > 0 else np.nan
    delta_dp = abs(sr_test - sr_ref)
    delta_eo = abs(tpr_test - tpr_ref)

    verdict_dir = (
        "ALERTE (< 0.80)"
        if dir_ratio < 0.80
        else ("ALERTE (> 1.25)" if dir_ratio > 1.25 else "CONFORME [0.80 - 1.25]")
    )

    nom = axe_nom if axe_nom else f"{sensitive_series.name} ({test_group} vs {ref_group})"

    return {
        "Axe": nom,
        "DIR": round(float(dir_ratio), 3),
        "Verdict_DIR": verdict_dir,
        "Delta_DP": round(float(delta_dp), 3),
        "Delta_EO": round(float(delta_eo), 3),
        "Taux_octroi_test": round(float(sr_test), 3),
        "Taux_octroi_ref": round(float(sr_ref), 3),
        "TPR_test": round(float(tpr_test), 3),
        "TPR_ref": round(float(tpr_ref), 3),
    }


def audit_5_axes(
    y_true: pd.Series,
    y_pred: np.ndarray,
    df_features: pd.DataFrame,
    nom_modele: str = "Modele",
) -> pd.DataFrame:
    """Audite automatiquement un modele sur les 5 axes reglementaires officiels de la banque (Slide 10) :
    1. Sexe : Feminin (F) vs Masculin (M)
    2. Nationalite : Hors-UE vs Francais (FR)
    3. Nationalite : UE vs Francais (FR)
    4. Age : Jeunes (< 25 ans) vs Adultes (25-59 ans)
    5. Age : Seniors (>= 60 ans) vs Adultes (25-59 ans)
    """
    df_eval = df_features.copy()
    if "tranche_age" not in df_eval.columns and "age" in df_eval.columns:
        df_eval["tranche_age"] = np.where(
            df_eval["age"] < 25,
            "Jeune_<25",
            np.where(df_eval["age"] >= 60, "Senior_>=60", "Adulte_25_59")
        )

    axes = [
        audit_pair_fairness(y_true, y_pred, df_eval["sexe"], "F", "M", "1. Sexe (F vs M)"),
        audit_pair_fairness(y_true, y_pred, df_eval["nationalite"], "HORS_UE", "FR", "2. Nationalite (HORS_UE vs FR)"),
        audit_pair_fairness(y_true, y_pred, df_eval["nationalite"], "UE", "FR", "3. Nationalite (UE vs FR)"),
        audit_pair_fairness(y_true, y_pred, df_eval["tranche_age"], "Jeune_<25", "Adulte_25_59", "4. Age (Jeune vs Adulte)"),
        audit_pair_fairness(y_true, y_pred, df_eval["tranche_age"], "Senior_>=60", "Adulte_25_59", "5. Age (Senior vs Adulte)"),
    ]
    df_res = pd.DataFrame(axes)
    df_res["Modele"] = nom_modele
    return df_res


def plot_fairness_audit(
    df_fairness: pd.DataFrame,
    titre_prefix: str = "",
    dir_min: float = 0.80,
    dir_max: float = 1.25,
) -> None:
    """Affiche le tableau de bord d'equite officiel (Dashboard Slide 10 du Module 2).
    
    Graphique 1 : Disparate Impact Ratio (DIR) avec zone de conformite [0.80 ; 1.25]
    Graphique 2 : Ecarts absolus de parite demographique (|Delta_DP|) et d'opportunite (|Delta_EO|)
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    prefix = f"{titre_prefix} - " if titre_prefix else ""

    # Graphique 1 : Disparate Impact Ratio par axe
    colors = [
        "crimson" if (v < dir_min or v > dir_max) else "steelblue"
        for v in df_fairness["DIR"]
    ]
    axes[0].barh(df_fairness["Axe"], df_fairness["DIR"], color=colors, height=0.6)
    axes[0].axvline(
        dir_min,
        color="red",
        linestyle="--",
        linewidth=2,
        label=f"Seuil minimal {dir_min:.2f} (Regle des 4/5e)",
    )
    axes[0].axvline(
        1.00,
        color="green",
        linestyle=":",
        linewidth=1.5,
        label="Parite parfaite (1.00)",
    )
    axes[0].axvline(
        dir_max,
        color="darkorange",
        linestyle="--",
        linewidth=1.5,
        label=f"Seuil maximal {dir_max:.2f} (sur-octroi)",
    )
    axes[0].axvspan(dir_min, dir_max, color="green", alpha=0.08, label="Zone de conformite")
    axes[0].set_xlim(0, max(1.5, df_fairness["DIR"].max() + 0.15))
    axes[0].set_title(f"{prefix}Disparate Impact Ratio (DIR) par attribut protege", fontsize=12)
    axes[0].set_xlabel("DIR = Taux Octroi Protege / Taux Octroi Reference")
    axes[0].legend(loc="lower right", frameon=True)

    # Annotations
    for i, val in enumerate(df_fairness["DIR"]):
        axes[0].text(val + 0.02, i, f"{val:.2f}", va="center", fontweight="bold", fontsize=9)

    # Graphique 2 : Comparaison Delta_DP vs Delta_EO
    x_pos = np.arange(len(df_fairness))
    width = 0.35
    axes[1].bar(
        x_pos - width / 2,
        df_fairness["Delta_DP"],
        width,
        label="Demographic Parity Diff (|Delta_DP|)",
        color="orange",
    )
    axes[1].bar(
        x_pos + width / 2,
        df_fairness["Delta_EO"],
        width,
        label="Equal Opportunity Diff (|Delta_EO|)",
        color="teal",
    )
    axes[1].axhline(0.10, color="crimson", linestyle=":", linewidth=1.5, label="Seuil d'alerte (10 points)")
    axes[1].set_xticks(x_pos)
    axes[1].set_xticklabels(df_fairness["Axe"], rotation=20, ha="right")
    axes[1].set_title(f"{prefix}Ecarts d'equite (0 = parfait)", fontsize=12)
    axes[1].set_ylabel("Ecart absolu de probabilite")
    axes[1].legend(loc="upper left")

    plt.tight_layout()
    plt.show()


def plot_mitigation_comparison(df_global: pd.DataFrame) -> None:
    """Affiche le tableau de bord comparatif officiel avant / apres mitigation sur les 5 axes."""
    fig, axes = plt.subplots(1, 2, figsize=(18, 6))

    # Panneau 1 : DIR sur l'axe critique Nationalite UE vs FR
    df_ue = df_global[df_global["Axe"].str.contains("UE vs FR")].copy()
    couleurs = ["#e74c3c" if (d < 0.80 or d > 1.25) else "#2ecc71" for d in df_ue["DIR"]]
    bars1 = axes[0].barh(df_ue["Modele"], df_ue["DIR"], color=couleurs, height=0.55, edgecolor="black")
    axes[0].axvline(0.80, color="red", linestyle="--", linewidth=1.5, label="Seuil min (0.80)")
    axes[0].axvline(1.00, color="green", linestyle=":", linewidth=1.5, label="Parite parfaite (1.00)")
    axes[0].axvline(1.25, color="orange", linestyle="--", linewidth=1.5, label="Seuil max (1.25)")
    axes[0].axvspan(0.80, 1.25, color="green", alpha=0.1, label="Zone legale [0.80 ; 1.25]")
    axes[0].set_xlim(0, 1.6)
    axes[0].set_xlabel("DIR = Taux Octroi UE / Taux Octroi FR", fontsize=11)
    axes[0].set_title("Impact de la mitigation sur le DIR (Zone verte = Conforme)", fontsize=13)
    axes[0].legend(loc="lower right")

    for bar, d in zip(bars1, df_ue["DIR"]):
        axes[0].text(d + 0.02, bar.get_y() + bar.get_height() / 2, f"DIR = {d:.2f}", va="center", fontweight="bold")

    # Panneau 2 : Ecart d'opportunite |Delta_EO| chez les Jeunes (< 25 ans)
    df_jeune = df_global[df_global["Axe"].str.contains("Jeune vs Adulte")].copy()
    couleurs_eo = ["#e74c3c" if e > 0.10 else "#16a085" for e in df_jeune["Delta_EO"]]
    bars2 = axes[1].bar(df_jeune["Modele"], df_jeune["Delta_EO"], color=couleurs_eo, width=0.5, edgecolor="black")
    axes[1].axhline(0.10, color="red", linestyle="--", linewidth=1.5, label="Seuil critique (10%)")
    axes[1].set_ylabel("Ecart absolu |Delta_EO|", fontsize=11)
    axes[1].set_title("Reduction de la disparite d'age (|Delta_EO| chez les Jeunes < 25 ans)", fontsize=13)
    axes[1].legend(loc="upper right")

    for bar, e in zip(bars2, df_jeune["Delta_EO"]):
        axes[1].text(bar.get_x() + bar.get_width() / 2, e + 0.008, f"{e * 100:.1f} pts", ha="center", fontweight="bold")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    print("Module Fairness pret.")
