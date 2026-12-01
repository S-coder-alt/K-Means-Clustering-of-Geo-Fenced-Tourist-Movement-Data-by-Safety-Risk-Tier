"""
SOTA Algorithmic Benchmarking Suite
Compares K-Means++ against Agglomerative, GMM, and DBSCAN on compiled tourist features.
Outputs JSON and CSV benchmark tables.
"""

import os
import sys
import time
import json
import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.mixture import GaussianMixture
from sklearn.metrics import (
    silhouette_score, davies_bouldin_score, calinski_harabasz_score,
    adjusted_rand_score, normalized_mutual_info_score, v_measure_score
)

def run_sota_benchmark():
    print("=" * 70)
    print("  RUNNING STATE-OF-THE-ART (SOTA) ALGORITHMIC BENCHMARK")
    print("=" * 70)
    
    # 1. Load data
    feat_path = "data/processed/tourist_zones_features.csv"
    gt_path = "data/processed/incident_ground_truth.csv"
    
    if not os.path.exists(feat_path) or not os.path.exists(gt_path):
        print("Data files missing. Please run run_pipeline.py first.")
        return

    df = pd.read_csv(feat_path)
    gt = pd.read_csv(gt_path)
    merged = pd.merge(df, gt[['zone_id', 'ground_truth_tier']], on='zone_id')

    feature_cols = [
        'footfall_density', 'avg_dwell_time_min', 'crowd_velocity_kmh', 'movement_entropy',
        'night_movement_ratio', 'peak_rush_ratio', 'late_night_isolation_index',
        'historical_incident_rate', 'severe_incident_ratio', 'mean_response_time_min',
        'police_station_dist_km', 'lighting_score', 'cctv_coverage_pct'
    ]

    X = merged[feature_cols].values
    y_gt = merged['ground_truth_tier'].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 2. Benchmark candidate algorithms
    models = {
        'K-Means++ (Proposed)': KMeans(n_clusters=4, init='k-means++', n_init=30, random_state=42),
        'Agglomerative (Ward)': AgglomerativeClustering(n_clusters=4, linkage='ward'),
        'Gaussian Mixture (GMM)': GaussianMixture(n_components=4, covariance_type='full', random_state=42),
        'DBSCAN (Density-Based)': DBSCAN(eps=2.8, min_samples=3)
    }

    results = []

    for name, model in models.items():
        t0 = time.perf_counter()
        if name == 'Gaussian Mixture (GMM)':
            model.fit(X_scaled)
            labels = model.predict(X_scaled)
        else:
            labels = model.fit_predict(X_scaled)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        
        mask = labels != -1
        n_clusters_found = len(set(labels[mask]))
        
        if n_clusters_found > 1:
            sil = silhouette_score(X_scaled[mask], labels[mask])
            db = davies_bouldin_score(X_scaled[mask], labels[mask])
            ch = calinski_harabasz_score(X_scaled[mask], labels[mask])
            ari = adjusted_rand_score(y_gt[mask], labels[mask])
            nmi = normalized_mutual_info_score(y_gt[mask], labels[mask])
            v_meas = v_measure_score(y_gt[mask], labels[mask])
        else:
            sil, db, ch, ari, nmi, v_meas = -1, -1, -1, -1, -1, -1

        results.append({
            'Model / Architecture': name,
            'Clusters Found': n_clusters_found,
            'Silhouette Score': round(float(sil), 4),
            'Davies-Bouldin': round(float(db), 4),
            'Calinski-Harabasz': round(float(ch), 2),
            'Adjusted Rand Index (ARI)': round(float(ari), 4),
            'Normalized Mutual Info (NMI)': round(float(nmi), 4),
            'V-Measure Score': round(float(v_meas), 4),
            'Execution Latency (ms)': round(float(elapsed_ms), 2)
        })

    res_df = pd.DataFrame(results)
    print("\n" + res_df.to_string(index=False))
    print("=" * 70)
    
    os.makedirs("reports", exist_ok=True)
    res_df.to_csv("reports/sota_benchmark_table.csv", index=False)
    with open("reports/sota_benchmark_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Saved benchmark reports to reports/sota_benchmark_table.csv and reports/sota_benchmark_results.json")

if __name__ == "__main__":
    run_sota_benchmark()
