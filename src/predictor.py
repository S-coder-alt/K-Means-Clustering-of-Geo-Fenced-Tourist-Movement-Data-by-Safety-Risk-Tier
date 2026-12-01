"""
Tourist Zone Safety-Risk Predictor & What-If Inference Engine
Predicts safety-risk tier for newly observed or hypothetical tourist zones
using the exported StandardScaler, K-Means centroids, and PCA parameters.

Uses pure Python math on exported JSON model parameters so live inference and
the Flask dashboard run reliably without binary Cython/DLL dependencies.
"""

import os
import sys
import json
import math

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import FEATURE_COLUMNS, RISK_TIER_CONFIG


class ZoneRiskPredictor:
    def __init__(self, models_dir="models"):
        self.models_dir = models_dir

        with open(os.path.join(models_dir, "cluster_profiles.json"), "r") as f:
            self.profiles = json.load(f)

        params_path = os.path.join(models_dir, "inference_params.json")
        if os.path.exists(params_path):
            with open(params_path, "r") as f:
                params = json.load(f)
            self.feature_columns = params["feature_columns"]
            self.scaler_mean = params["scaler_mean"]
            self.scaler_scale = params["scaler_scale"]
            self.kmeans_centers = params["kmeans_centers"]
            self.pca_mean = params["pca_mean"]
            self.pca_components = params["pca_components"]
        else:
            import joblib
            kmeans = joblib.load(os.path.join(models_dir, "kmeans_model.joblib"))
            scaler = joblib.load(os.path.join(models_dir, "scaler.joblib"))
            pca = joblib.load(os.path.join(models_dir, "pca_model.joblib"))
            self.feature_columns = list(FEATURE_COLUMNS)
            self.scaler_mean = scaler.mean_.tolist()
            self.scaler_scale = scaler.scale_.tolist()
            self.kmeans_centers = kmeans.cluster_centers_.tolist()
            self.pca_mean = pca.mean_.tolist()
            self.pca_components = pca.components_.tolist()

        self.raw_to_tier = {int(k): v for k, v in self.profiles["raw_to_tier"].items()}
        self.tier_mapping = self.profiles["tier_mapping"]

    def _standardize(self, raw_vector):
        return [
            (val - mean) / (scale if scale != 0 else 1.0)
            for val, mean, scale in zip(raw_vector, self.scaler_mean, self.scaler_scale)
        ]

    def _pca_transform(self, scaled_vector):
        centered = [v - m for v, m in zip(scaled_vector, self.pca_mean)]
        return [
            sum(c * w for c, w in zip(centered, comp))
            for comp in self.pca_components
        ]

    def predict_zone_risk(self, feature_dict):
        """
        Takes a dictionary of zone features and returns:
        - assigned risk tier (rank, name, color, badge)
        - distance to all cluster centroids
        - 2D/3D PCA projection coordinates
        - actionable safety recommendations
        """
        raw_vector = [float(feature_dict.get(col, 0.0)) for col in self.feature_columns]
        x_scaled = self._standardize(raw_vector)

        # Compute Euclidean distance to every centroid in scaled space
        distances = {}
        best_cluster_id = 0
        best_dist = float("inf")

        for c_id, center in enumerate(self.kmeans_centers):
            dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(x_scaled, center)))
            t_rank = self.raw_to_tier[c_id]
            distances[f"Tier_{t_rank + 1}"] = round(dist, 3)
            if dist < best_dist:
                best_dist = dist
                best_cluster_id = c_id

        tier_rank = self.raw_to_tier[best_cluster_id]  # 0 to 3
        tier_info = RISK_TIER_CONFIG[tier_rank]

        # PCA projection coordinates
        pca_coords = self._pca_transform(x_scaled)
            
        # Feature contributions / diagnostic advice
        warnings = []
        if float(feature_dict.get("night_movement_ratio", 0)) > 0.5:
            warnings.append("High nocturnal tourist concentration (>50% night footfall).")
        if float(feature_dict.get("lighting_score", 10)) < 5.5:
            warnings.append("Inadequate street lighting increases blindspot vulnerability.")
        if float(feature_dict.get("police_station_dist_km", 0)) > 2.5:
            warnings.append(f"Excessive distance to police outpost ({feature_dict.get('police_station_dist_km')} km).")
        if float(feature_dict.get("historical_incident_rate", 0)) > 0.3:
            warnings.append("Elevated incident density historically recorded.")
        if float(feature_dict.get("cctv_coverage_pct", 100)) < 40:
            warnings.append("CCTV surveillance blindspots detectible.")

        if not warnings:
            warnings.append("Zone demonstrates well-balanced safety infrastructure and low threat markers.")

        return {
            "tier_rank": tier_rank + 1,
            "tier_name": tier_info["tier_name"],
            "badge": tier_info["badge"],
            "color": tier_info["color"],
            "description": tier_info["description"],
            "recommendation": tier_info["action_recommendation"],
            "raw_cluster_id": best_cluster_id,
            "pca_coordinates": {
                "x": round(float(pca_coords[0]), 3),
                "y": round(float(pca_coords[1]), 3),
                "z": round(float(pca_coords[2]), 3)
            },
            "centroid_distances": distances,
            "diagnostic_warnings": warnings
        }

if __name__ == "__main__":
    predictor = ZoneRiskPredictor()
    test_zone = {
        "footfall_density": 1200.0,
        "avg_dwell_time_min": 75.0,
        "crowd_velocity_kmh": 2.5,
        "movement_entropy": 1.2,
        "night_movement_ratio": 0.65,
        "peak_rush_ratio": 0.45,
        "late_night_isolation_index": 0.40,
        "historical_incident_rate": 0.35,
        "severe_incident_ratio": 0.25,
        "mean_response_time_min": 18.0,
        "police_station_dist_km": 3.2,
        "lighting_score": 4.5,
        "cctv_coverage_pct": 35.0
    }
    res = predictor.predict_zone_risk(test_zone)
    print("Test Zone Risk Prediction:")
    print(json.dumps(res, indent=2))
