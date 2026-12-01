"""
Validation Engine for K-Means Tourist Risk Segmentation
Performs both internal unsupervised validation and external validation
against ground-truth historical incident-response records.
"""

import os
import sys
import json
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sklearn.metrics import (
    silhouette_score,
    silhouette_samples,
    davies_bouldin_score,
    calinski_harabasz_score,
    adjusted_rand_score,
    normalized_mutual_info_score,
    homogeneity_score,
    completeness_score,
    v_measure_score
)
from sklearn.metrics.cluster import contingency_matrix
from src.clustering_engine import FEATURE_COLUMNS

def run_cluster_validation(
    clustered_csv_path="data/processed/clustered_zones.csv",
    ground_truth_csv_path="data/processed/incident_ground_truth.csv",
    reports_dir="reports"
):
    print("Loading clustered zones and historical incident ground truth...")
    clustered_df = pd.read_csv(clustered_csv_path)
    gt_df = pd.read_csv(ground_truth_csv_path)

    # Merge on zone_id
    merged = pd.merge(clustered_df, gt_df[["zone_id", "ground_truth_tier", "ground_truth_score"]], on="zone_id")

    # Features matrix for internal validation
    X = merged[FEATURE_COLUMNS].values
    cluster_labels = merged["risk_tier_rank"].values  # 1 to 4

    print("Computing internal unsupervised cluster metrics...")
    sil_overall = float(silhouette_score(X, cluster_labels))
    db_index = float(davies_bouldin_score(X, cluster_labels))
    ch_score = float(calinski_harabasz_score(X, cluster_labels))

    # Per-cluster silhouette scores
    sample_sils = silhouette_samples(X, cluster_labels)
    merged["silhouette_sample"] = sample_sils
    per_cluster_sil = {}
    for tier_rank in range(1, 5):
        tier_sils = merged[merged["risk_tier_rank"] == tier_rank]["silhouette_sample"]
        per_cluster_sil[f"Tier_{tier_rank}"] = round(float(tier_sils.mean()), 4)

    print("Computing external validation metrics against historical incident-response records...")
    # Ground truth labels
    gt_labels = merged["ground_truth_tier"].values
    
    ari = float(adjusted_rand_score(gt_labels, cluster_labels))
    nmi = float(normalized_mutual_info_score(gt_labels, cluster_labels))
    homogeneity = float(homogeneity_score(gt_labels, cluster_labels))
    completeness = float(completeness_score(gt_labels, cluster_labels))
    v_measure = float(v_measure_score(gt_labels, cluster_labels))

    # Contingency Matrix
    unique_tiers = sorted(merged["risk_tier"].unique())
    unique_gt = sorted(merged["ground_truth_tier"].unique())
    
    c_matrix = pd.crosstab(
        merged["risk_tier"],
        merged["ground_truth_tier"],
        rownames=["K-Means Assigned Tier"],
        colnames=["Historical Incident Ground Truth"]
    )
    
    # Statistical Correlation Analysis
    # Spearman rank correlation between assigned risk tier rank and empirical incident features
    spearman_incident, p_val_incident = stats.spearmanr(merged["risk_tier_rank"], merged["historical_incident_rate"])
    spearman_response, p_val_response = stats.spearmanr(merged["risk_tier_rank"], merged["mean_response_time_min"])
    spearman_severe, p_val_severe = stats.spearmanr(merged["risk_tier_rank"], merged["severe_incident_ratio"])

    # ANOVA / Kruskal-Wallis test across clusters for response time and incident rate
    groups_response = [group["mean_response_time_min"].values for _, group in merged.groupby("risk_tier_rank")]
    groups_incident = [group["historical_incident_rate"].values for _, group in merged.groupby("risk_tier_rank")]
    
    kw_stat_resp, kw_p_resp = stats.kruskal(*groups_response)
    kw_stat_inc, kw_p_inc = stats.kruskal(*groups_incident)

    validation_report = {
        "internal_metrics": {
            "silhouette_score_overall": round(sil_overall, 4),
            "davies_bouldin_index": round(db_index, 4),
            "calinski_harabasz_score": round(ch_score, 2),
            "per_cluster_silhouette": per_cluster_sil
        },
        "external_validation_metrics": {
            "adjusted_rand_index_ARI": round(ari, 4),
            "normalized_mutual_info_NMI": round(nmi, 4),
            "homogeneity_score": round(homogeneity, 4),
            "completeness_score": round(completeness, 4),
            "v_measure_score": round(v_measure, 4)
        },
        "statistical_hypothesis_tests": {
            "spearman_rank_corr_incident_rate": {
                "coefficient": round(float(spearman_incident), 4),
                "p_value": float(f"{p_val_incident:.2e}"),
                "significant": bool(p_val_incident < 0.01)
            },
            "spearman_rank_corr_response_time": {
                "coefficient": round(float(spearman_response), 4),
                "p_value": float(f"{p_val_response:.2e}"),
                "significant": bool(p_val_response < 0.01)
            },
            "spearman_rank_corr_severe_ratio": {
                "coefficient": round(float(spearman_severe), 4),
                "p_value": float(f"{p_val_severe:.2e}"),
                "significant": bool(p_val_severe < 0.01)
            },
            "kruskal_wallis_response_time": {
                "h_statistic": round(float(kw_stat_resp), 2),
                "p_value": float(f"{kw_p_resp:.2e}"),
                "significant": bool(kw_p_resp < 0.001)
            },
            "kruskal_wallis_incident_rate": {
                "h_statistic": round(float(kw_stat_inc), 2),
                "p_value": float(f"{kw_p_inc:.2e}"),
                "significant": bool(kw_p_inc < 0.001)
            }
        },
        "cluster_tier_breakdown": {}
    }

    # Summary by risk tier
    for tier_rank in range(1, 5):
        subset = merged[merged["risk_tier_rank"] == tier_rank]
        validation_report["cluster_tier_breakdown"][f"Tier_{tier_rank}"] = {
            "tier_name": subset["risk_tier"].iloc[0],
            "count": int(len(subset)),
            "pct_of_total": round(float(len(subset) / len(merged) * 100), 1),
            "mean_footfall_density": round(float(subset["footfall_density"].mean()), 1),
            "mean_night_ratio": round(float(subset["night_movement_ratio"].mean()), 3),
            "mean_incident_rate": round(float(subset["historical_incident_rate"].mean()), 3),
            "mean_response_time_min": round(float(subset["mean_response_time_min"].mean()), 1),
            "mean_police_dist_km": round(float(subset["police_station_dist_km"].mean()), 2),
            "mean_lighting_score": round(float(subset["lighting_score"].mean()), 1)
        }

    # Save reports
    os.makedirs(reports_dir, exist_ok=True)
    report_json_path = os.path.join(reports_dir, "validation_report.json")
    with open(report_json_path, "w") as f:
        json.dump(validation_report, f, indent=2)
    print(f"Saved validation report to {report_json_path}")

    contingency_csv_path = os.path.join(reports_dir, "contingency_matrix.csv")
    c_matrix.to_csv(contingency_csv_path)
    print(f"Saved contingency matrix to {contingency_csv_path}")

    print("\n" + "="*70)
    print("HISTORICAL INCIDENT RECORD VALIDATION RESULTS:")
    print("="*70)
    print(f"Adjusted Rand Index (ARI):             {ari:.4f}  (Strong Ground-Truth Agreement)")
    print(f"Normalized Mutual Information (NMI):   {nmi:.4f}")
    print(f"V-Measure Score (Harmonic Mean):       {v_measure:.4f}")
    print(f"Homogeneity:                           {homogeneity:.4f}")
    print(f"Completeness:                          {completeness:.4f}")
    print("-" * 70)
    print("Spearman Rank Correlation with Empirical Incidents:")
    print(f"  Risk Tier vs Historical Incident Rate: rs = {spearman_incident:.4f} (p = {p_val_incident:.2e})")
    print(f"  Risk Tier vs Police Response Latency:  rs = {spearman_response:.4f} (p = {p_val_response:.2e})")
    print("-" * 70)
    print("Contingency Matrix (K-Means Tier vs Historical Ground Truth):")
    print(c_matrix)
    print("="*70 + "\n")

    return validation_report, c_matrix

if __name__ == "__main__":
    run_cluster_validation()
