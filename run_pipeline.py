"""
End-to-End Pipeline Runner: K-Means Tourist Movement Risk-Tier Segmentation
INT 396: Unsupervised Machine Learning Project
Executes:
  1. Feature compilation (movement, temporal, incident history)
  2. K-Means clustering & optimal-K diagnostics (Elbow & Silhouette)
  3. Ground-truth validation against historical incident-response logs
"""

import os
import sys
import time

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.data_generator import run_data_generation
from src.feature_engineering import compile_zone_features
from src.clustering_engine import run_kmeans_clustering
from src.validation_engine import run_cluster_validation

def run_full_pipeline():
    start_time = time.time()
    print("=" * 75)
    print("    K-MEANS CLUSTERING OF GEO-FENCED TOURIST MOVEMENT DATA")
    print("                 BY SAFETY-RISK TIER (INT 396)")
    print("=" * 75)
    
    # -------------------------------------------------------------
    # Step 1: Data Synthesis & Feature Compilation
    # -------------------------------------------------------------
    print("\n[STEP 1/3] Compiling Geo-fenced Movement, Temporal, & Incident Features...")
    raw_pings = os.path.join("data", "raw", "raw_movement_pings.csv")
    if not os.path.exists(raw_pings):
        print("  Raw data missing. Synthesizing telemetry and incident records...")
        run_data_generation()
    else:
        print("  Found existing raw telemetry datasets.")
        
    features_df, gt_df = compile_zone_features()
    print(f"  --> Compiled {len(features_df)} tourist zones with {features_df.shape[1]} engineered features.")

    # -------------------------------------------------------------
    # Step 2: Unsupervised K-Means Clustering & Risk-Tier Mapping
    # -------------------------------------------------------------
    print("\n[STEP 2/3] Segmenting Tourist Zones into Safety-Risk Tiers via K-Means...")
    clustered_df, kmeans, scaler, pca, diagnostics = run_kmeans_clustering(n_clusters=4)
    print("  --> K-Means++ converged successfully.")
    print("  --> Clusters sorted into 4 semantic Safety-Risk Tiers (Tier 1 Safe to Tier 4 Critical).")

    # -------------------------------------------------------------
    # Step 3: Cluster Validation against Historical Incident Records
    # -------------------------------------------------------------
    print("\n[STEP 3/3] Validating Clusters against Historical Incident Records...")
    val_report, c_matrix = run_cluster_validation()
    
    elapsed = time.time() - start_time
    print("=" * 75)
    print(f"PIPELINE COMPLETED SUCCESSFULLY IN {elapsed:.2f} SECONDS!")
    print("=" * 75)
    print("Generated Artifacts & Outputs:")
    print("  1. Processed Features:       data/processed/tourist_zones_features.csv")
    print("  2. Clustered Zones:          data/processed/clustered_zones.csv")
    print("  3. Validation Ground Truth:  data/processed/incident_ground_truth.csv")
    print("  4. Saved K-Means Models:     models/kmeans_model.joblib, scaler.joblib, pca_model.joblib")
    print("  5. Validation Reports:       reports/validation_report.json, contingency_matrix.csv")
    print("  6. K-Selection Diagnostics:  reports/cluster_metrics.json")
    print("=" * 75)
    print("To launch the interactive dashboard, run: python app.py")
    print("=" * 75)

if __name__ == "__main__":
    run_full_pipeline()
