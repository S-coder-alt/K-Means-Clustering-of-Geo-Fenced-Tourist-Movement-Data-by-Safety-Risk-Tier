"""
Automated Pipeline & API Integration Verification Test Suite
Tests data files, model inference, validation metrics, and Flask endpoints.
"""

import os
import sys
import json
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import pandas as pd
from app import app
from src.predictor import ZoneRiskPredictor
from src.config import FEATURE_COLUMNS

class TestTouristRiskPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        cls.predictor = ZoneRiskPredictor()

    def test_01_processed_datasets_exist(self):
        """Verifies all required processed CSV files exist with expected columns."""
        feat_path = os.path.join(BASE_DIR, "data", "processed", "tourist_zones_features.csv")
        clust_path = os.path.join(BASE_DIR, "data", "processed", "clustered_zones.csv")
        gt_path = os.path.join(BASE_DIR, "data", "processed", "incident_ground_truth.csv")
        
        self.assertTrue(os.path.exists(feat_path), "Features CSV missing")
        self.assertTrue(os.path.exists(clust_path), "Clustered zones CSV missing")
        self.assertTrue(os.path.exists(gt_path), "Ground truth CSV missing")
        
        df_clust = pd.read_csv(clust_path)
        self.assertEqual(len(df_clust), 60, "Expected 60 tourist zones")
        for col in ["risk_tier_rank", "risk_tier", "risk_badge", "pca_x", "pca_y"]:
            self.assertIn(col, df_clust.columns)

    def test_02_model_artifacts_exist(self):
        """Verifies trained models and metrics are saved."""
        for filename in ["kmeans_model.joblib", "scaler.joblib", "pca_model.joblib", "cluster_profiles.json", "inference_params.json"]:
            path = os.path.join(BASE_DIR, "models", filename)
            self.assertTrue(os.path.exists(path), f"Missing model artifact {filename}")

        for filename in ["cluster_metrics.json", "validation_report.json", "contingency_matrix.csv"]:
            path = os.path.join(BASE_DIR, "reports", filename)
            self.assertTrue(os.path.exists(path), f"Missing report artifact {filename}")

    def test_03_predictor_inference(self):
        """Tests live risk predictor inference."""
        sample_input = {
            "footfall_density": 2500.0,
            "avg_dwell_time_min": 90.0,
            "crowd_velocity_kmh": 2.2,
            "movement_entropy": 1.4,
            "night_movement_ratio": 0.75,
            "peak_rush_ratio": 0.50,
            "late_night_isolation_index": 0.45,
            "historical_incident_rate": 0.60,
            "severe_incident_ratio": 0.35,
            "mean_response_time_min": 22.0,
            "police_station_dist_km": 4.0,
            "lighting_score": 3.5,
            "cctv_coverage_pct": 25.0
        }
        res = self.predictor.predict_zone_risk(sample_input)
        self.assertIn("tier_rank", res)
        self.assertIn("tier_name", res)
        self.assertIn("recommendation", res)
        self.assertIn("pca_coordinates", res)
        self.assertIn("centroid_distances", res)
        self.assertIn(res["tier_rank"], [1, 2, 3, 4])

    def test_04_flask_routes(self):
        """Tests Flask HTTP routes."""
        # 1. Index page
        r_home = self.client.get("/")
        self.assertEqual(r_home.status_code, 200)
        self.assertIn(b"Geo-Fenced Tourist Risk Segmentation", r_home.data)

        # 2. Zones API
        r_zones = self.client.get("/api/zones")
        self.assertEqual(r_zones.status_code, 200)
        zones_data = json.loads(r_zones.data)
        self.assertEqual(zones_data["total_zones"], 60)

        # 3. Clusters API
        r_clust = self.client.get("/api/clusters")
        self.assertEqual(r_clust.status_code, 200)
        clust_data = json.loads(r_clust.data)
        self.assertEqual(clust_data["n_clusters"], 4)

        # 4. Metrics API
        r_metrics = self.client.get("/api/metrics")
        self.assertEqual(r_metrics.status_code, 200)
        metrics_data = json.loads(r_metrics.data)
        self.assertEqual(len(metrics_data), 7)  # k=2 to 8

        # 5. Validation API
        r_val = self.client.get("/api/validation")
        self.assertEqual(r_val.status_code, 200)
        val_data = json.loads(r_val.data)
        self.assertIn("validation_report", val_data)
        self.assertIn("contingency_matrix", val_data)

        # 6. Predict API (POST)
        test_payload = {
            "footfall_density": 800.0,
            "avg_dwell_time_min": 45.0,
            "night_movement_ratio": 0.15,
            "historical_incident_rate": 0.08,
            "police_station_dist_km": 0.8,
            "lighting_score": 9.0,
            "cctv_coverage_pct": 92.0
        }
        r_pred = self.client.post("/api/predict", data=json.dumps(test_payload), content_type="application/json")
        self.assertEqual(r_pred.status_code, 200)
        pred_data = json.loads(r_pred.data)
        self.assertIn("tier_rank", pred_data)
        self.assertIn("tier_name", pred_data)
        self.assertIn(pred_data["tier_rank"], [1, 2, 3, 4])

        # 7. Download PPTX & PDF routes
        for fname in ["INT396_Project_Presentation.pptx", "IEEE_PROJECT_REPORT.pdf", "SOTA_DOCUMENT.pdf"]:
            r_dl = self.client.get(f"/api/download/{fname}")
            self.assertEqual(r_dl.status_code, 200, f"Download failed for {fname}")
            self.assertGreater(len(r_dl.data), 10000)
            r_dl.close()

if __name__ == "__main__":
    unittest.main()
