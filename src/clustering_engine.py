"""
K-Means Clustering Engine for Geo-Fenced Tourist Risk Segmentation
Includes feature scaling, optimal K diagnostics (Elbow & Silhouette),
K-Means++ training, semantic risk-tier mapping, and PCA projection.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score
from sklearn.decomposition import PCA

from src.config import FEATURE_COLUMNS, RISK_TIER_CONFIG

def evaluate_optimal_k(X_scaled, k_range=range(2, 9)):
    """Computes inertia, silhouette, Davies-Bouldin, and Calinski-Harabasz for k in k_range."""
    diagnostics = []
    for k in k_range:
        km = KMeans(n_clusters=k, init='k-means++', n_init=20, max_iter=300, random_state=42)
        labels = km.fit_predict(X_scaled)
        inertia = float(km.inertia_)
        sil = float(silhouette_score(X_scaled, labels))
        db = float(davies_bouldin_score(X_scaled, labels))
        ch = float(calinski_harabasz_score(X_scaled, labels))
        
        diagnostics.append({
            "k": k,
            "inertia": round(inertia, 2),
            "silhouette_score": round(sil, 4),
            "davies_bouldin_index": round(db, 4),
            "calinski_harabasz_score": round(ch, 2)
        })
    return diagnostics

def compute_centroid_risk_score(centroid_dict):
    """
    Computes a composite risk index from the cluster centroid values
    to deterministically rank clusters from Safe (Tier 1) to Critical (Tier 4).
    """
    # High risk positive contributors:
    # night_movement_ratio, late_night_isolation_index, historical_incident_rate,
    # severe_incident_ratio, mean_response_time_min, police_station_dist_km
    # Negative contributors (protective): lighting_score, cctv_coverage_pct
    risk = (
        centroid_dict["night_movement_ratio"] * 2.5 +
        centroid_dict["late_night_isolation_index"] * 2.0 +
        centroid_dict["historical_incident_rate"] * 1.5 +
        centroid_dict["severe_incident_ratio"] * 2.0 +
        centroid_dict["police_station_dist_km"] * 0.8 +
        (centroid_dict["mean_response_time_min"] / 10.0) * 1.0 -
        (centroid_dict["lighting_score"] / 10.0) * 1.5 -
        (centroid_dict["cctv_coverage_pct"] / 100.0) * 1.5
    )
    return risk

def run_kmeans_clustering(
    features_csv_path="data/processed/tourist_zones_features.csv",
    n_clusters=4,
    models_dir="models",
    reports_dir="reports",
    output_clustered_csv="data/processed/clustered_zones.csv"
):
    print("Loading compiled zone features for clustering...")
    df = pd.read_csv(features_csv_path)
    X = df[FEATURE_COLUMNS].copy()

    # Step 1: Feature Standardization
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Step 2: Optimal K Diagnostics
    print("Evaluating optimal K across range 2-8...")
    diagnostics = evaluate_optimal_k(X_scaled, k_range=range(2, 9))
    
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(models_dir, exist_ok=True)
    
    metrics_path = os.path.join(reports_dir, "cluster_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(diagnostics, f, indent=2)
    print(f"Saved K-selection diagnostics to {metrics_path}")

    # Step 3: Fit K-Means with k=4
    print(f"Fitting K-Means (n_clusters={n_clusters}, init='k-means++', n_init=30, random_state=42)...")
    kmeans = KMeans(n_clusters=n_clusters, init='k-means++', n_init=30, max_iter=400, random_state=42)
    raw_labels = kmeans.fit_predict(X_scaled)

    # Step 4: Semantic Risk Tier Sorting
    # Calculate unscaled cluster centroids
    unscaled_centroids = scaler.inverse_transform(kmeans.cluster_centers_)
    centroid_profiles = []
    for c_idx in range(n_clusters):
        c_vals = {col: float(unscaled_centroids[c_idx][i]) for i, col in enumerate(FEATURE_COLUMNS)}
        risk_score = compute_centroid_risk_score(c_vals)
        centroid_profiles.append({
            "raw_cluster_id": c_idx,
            "risk_score": risk_score,
            "metrics": c_vals
        })

    # Sort clusters in ascending order of risk score (lowest risk -> Tier 1, highest -> Tier 4)
    centroid_profiles.sort(key=lambda x: x["risk_score"])
    
    # Create mapping from raw_cluster_id to sorted tier index (0 to 3)
    raw_to_tier_idx = {}
    tier_mapping = {}
    for tier_rank, item in enumerate(centroid_profiles):
        raw_id = item["raw_cluster_id"]
        raw_to_tier_idx[raw_id] = tier_rank
        config = RISK_TIER_CONFIG[tier_rank]
        tier_mapping[raw_id] = {
            "tier_rank": tier_rank + 1,
            "tier_name": config["tier_name"],
            "badge": config["badge"],
            "color": config["color"],
            "description": config["description"],
            "recommendation": config["action_recommendation"],
            "risk_score": round(item["risk_score"], 4),
            "centroid_metrics": item["metrics"]
        }

    # Map labels to sorted risk tiers
    ordered_tier_indices = np.array([raw_to_tier_idx[label] for label in raw_labels])
    df["raw_cluster"] = raw_labels
    df["risk_tier_rank"] = ordered_tier_indices + 1
    df["risk_tier"] = [RISK_TIER_CONFIG[t]["tier_name"] for t in ordered_tier_indices]
    df["risk_badge"] = [RISK_TIER_CONFIG[t]["badge"] for t in ordered_tier_indices]
    df["risk_color"] = [RISK_TIER_CONFIG[t]["color"] for t in ordered_tier_indices]

    # Step 5: Dimensionality Reduction via PCA for 2D & 3D Visualization
    print("Computing PCA dimensionality reduction (3 components)...")
    pca = PCA(n_components=3, random_state=42)
    X_pca = pca.fit_transform(X_scaled)
    df["pca_x"] = X_pca[:, 0].round(4)
    df["pca_y"] = X_pca[:, 1].round(4)
    df["pca_z"] = X_pca[:, 2].round(4)

    pca_explained_variance = [round(float(v) * 100, 2) for v in pca.explained_variance_ratio_]
    print(f"PCA Explained Variance: PC1={pca_explained_variance[0]}%, PC2={pca_explained_variance[1]}%, PC3={pca_explained_variance[2]}% (Total: {sum(pca_explained_variance):.2f}%)")

    # Step 6: Save models and outputs
    joblib.dump(kmeans, os.path.join(models_dir, "kmeans_model.joblib"))
    joblib.dump(scaler, os.path.join(models_dir, "scaler.joblib"))
    joblib.dump(pca, os.path.join(models_dir, "pca_model.joblib"))

    # Export pure-JSON inference parameters for lightweight runtime prediction
    inference_params = {
        "feature_columns": FEATURE_COLUMNS,
        "scaler_mean": scaler.mean_.tolist(),
        "scaler_scale": scaler.scale_.tolist(),
        "kmeans_centers": kmeans.cluster_centers_.tolist(),
        "pca_mean": pca.mean_.tolist(),
        "pca_components": pca.components_.tolist()
    }
    with open(os.path.join(models_dir, "inference_params.json"), "w") as f:
        json.dump(inference_params, f, indent=2)

    # Save cluster profile metadata for UI & inference
    cluster_profiles_payload = {
        "n_clusters": n_clusters,
        "features": FEATURE_COLUMNS,
        "pca_variance_ratio": pca_explained_variance,
        "pca_total_variance": round(sum(pca_explained_variance), 2),
        "tier_mapping": {str(k): v for k, v in tier_mapping.items()},
        "raw_to_tier": {str(k): v for k, v in raw_to_tier_idx.items()}
    }
    with open(os.path.join(models_dir, "cluster_profiles.json"), "w") as f:
        json.dump(cluster_profiles_payload, f, indent=2)

    df.to_csv(output_clustered_csv, index=False)
    print(f"Saved clustered zones dataset to {output_clustered_csv}")

    # Print summary breakdown
    print("\n" + "="*60)
    print("K-MEANS CLUSTERING SUMMARY BY SAFETY-RISK TIER:")
    print("="*60)
    summary = df.groupby(["risk_tier_rank", "risk_tier"]).agg(
        zones_count=("zone_id", "count"),
        avg_footfall=("footfall_density", "mean"),
        avg_night_ratio=("night_movement_ratio", "mean"),
        avg_incident_rate=("historical_incident_rate", "mean"),
        avg_response_time=("mean_response_time_min", "mean"),
        avg_police_dist=("police_station_dist_km", "mean"),
        avg_lighting=("lighting_score", "mean")
    ).reset_index()
    print(summary.to_string(index=False))
    print("="*60 + "\n")

    return df, kmeans, scaler, pca, diagnostics

if __name__ == "__main__":
    run_kmeans_clustering()
