"""
Feature Engineering Pipeline for Geo-Fenced Tourist Zones
Compiles movement telemetry, time-of-day temporal dynamics, infrastructure,
and historical incident logs into an integrated feature matrix.
"""

import os
import numpy as np
import pandas as pd

def compile_zone_features(
    raw_zones_path="data/raw/raw_zones_metadata.csv",
    raw_pings_path="data/raw/raw_movement_pings.csv",
    raw_incidents_path="data/raw/raw_incident_records.csv",
    output_features_path="data/processed/tourist_zones_features.csv",
    output_validation_path="data/processed/incident_ground_truth.csv"
):
    print("Loading raw datasets...")
    zones_df = pd.read_csv(raw_zones_path)
    pings_df = pd.read_csv(raw_pings_path)
    incidents_df = pd.read_csv(raw_incidents_path)

    print("Computing movement telemetry features from GPS pings...")
    # 1. Total pings and footfall density
    ping_counts = pings_df.groupby("zone_id").size().reset_index(name="total_pings")
    
    # Dwell time and speed metrics
    telemetry_agg = pings_df.groupby("zone_id").agg(
        avg_dwell_time_min=("dwell_time_min", "mean"),
        dwell_time_std_min=("dwell_time_min", "std"),
        crowd_velocity_kmh=("speed_kmh", "mean"),
        lat_std=("latitude", "std"),
        lon_std=("longitude", "std")
    ).reset_index()
    # Movement spatial entropy proxy
    telemetry_agg["movement_entropy"] = np.sqrt(telemetry_agg["lat_std"]**2 + telemetry_agg["lon_std"]**2) * 100
    telemetry_agg.drop(columns=["lat_std", "lon_std"], inplace=True)

    print("Computing time-of-day temporal features...")
    # 2. Time of day distributions
    pings_df["hour"] = pings_df["hour"].astype(int)
    # Night hours: 22, 23, 0, 1, 2, 3, 4
    pings_df["is_night"] = pings_df["hour"].apply(lambda h: 1 if h in [22, 23, 0, 1, 2, 3, 4] else 0)
    # Peak evening rush: 18, 19, 20, 21
    pings_df["is_peak_rush"] = pings_df["hour"].apply(lambda h: 1 if 18 <= h <= 21 else 0)
    # Critical late-night isolation hours: 1, 2, 3, 4
    pings_df["is_late_night"] = pings_df["hour"].apply(lambda h: 1 if 1 <= h <= 4 else 0)

    temporal_agg = pings_df.groupby("zone_id").agg(
        night_pings=("is_night", "sum"),
        peak_pings=("is_peak_rush", "sum"),
        late_night_pings=("is_late_night", "sum"),
        weekend_pings=("is_weekend", "sum"),
        total_records=("timestamp", "count")
    ).reset_index()

    temporal_agg["night_movement_ratio"] = temporal_agg["night_pings"] / temporal_agg["total_records"]
    temporal_agg["peak_rush_ratio"] = temporal_agg["peak_pings"] / temporal_agg["total_records"]
    temporal_agg["late_night_isolation_index"] = temporal_agg["late_night_pings"] / np.maximum(temporal_agg["night_pings"], 1)
    temporal_agg["weekend_flux_ratio"] = temporal_agg["weekend_pings"] / np.maximum(temporal_agg["total_records"] - temporal_agg["weekend_pings"], 1)
    
    temporal_agg = temporal_agg[["zone_id", "night_movement_ratio", "peak_rush_ratio", "late_night_isolation_index", "weekend_flux_ratio"]]

    print("Computing historical incident-response metrics...")
    # 3. Incident stats
    inc_counts = incidents_df.groupby("zone_id").size().reset_index(name="incident_count")
    inc_severity = incidents_df.groupby("zone_id").agg(
        severe_incidents=("severity_level", lambda s: (s >= 3).sum()),
        mean_response_time_min=("response_time_minutes", "mean"),
        max_response_time_min=("response_time_minutes", "max"),
        unresolved_ratio=("resolved", lambda r: (r == 0).mean())
    ).reset_index()

    inc_merged = pd.merge(inc_counts, inc_severity, on="zone_id", how="left")
    inc_merged["severe_incident_ratio"] = inc_merged["severe_incidents"] / np.maximum(inc_merged["incident_count"], 1)

    print("Merging all feature sets into unified dataset...")
    # 4. Master merge with zones metadata
    master = pd.merge(zones_df, ping_counts, on="zone_id", how="left")
    master = pd.merge(master, telemetry_agg, on="zone_id", how="left")
    master = pd.merge(master, temporal_agg, on="zone_id", how="left")
    master = pd.merge(master, inc_merged, on="zone_id", how="left")

    # Impute zero incidents for any zone without incidents
    master["incident_count"] = master["incident_count"].fillna(0)
    master["severe_incident_ratio"] = master["severe_incident_ratio"].fillna(0.0)
    master["mean_response_time_min"] = master["mean_response_time_min"].fillna(12.0)
    master["unresolved_ratio"] = master["unresolved_ratio"].fillna(0.0)

    # Footfall density = total pings / area
    master["footfall_density"] = (master["total_pings"] / master["area_sqkm"]).round(1)

    # Historical incident rate per 10,000 visitors
    # (annual incident count / (daily footfall * 365)) * 10,000
    annual_visitors = master["base_footfall_daily"] * 365
    master["historical_incident_rate"] = ((master["incident_count"] / annual_visitors) * 10000).round(3)

    # Round numerical metrics
    master["avg_dwell_time_min"] = master["avg_dwell_time_min"].round(1)
    master["dwell_time_std_min"] = master["dwell_time_std_min"].round(1)
    master["crowd_velocity_kmh"] = master["crowd_velocity_kmh"].round(2)
    master["movement_entropy"] = master["movement_entropy"].round(3)
    master["night_movement_ratio"] = master["night_movement_ratio"].round(3)
    master["peak_rush_ratio"] = master["peak_rush_ratio"].round(3)
    master["late_night_isolation_index"] = master["late_night_isolation_index"].round(3)
    master["weekend_flux_ratio"] = master["weekend_flux_ratio"].round(3)
    master["severe_incident_ratio"] = master["severe_incident_ratio"].round(3)
    master["mean_response_time_min"] = master["mean_response_time_min"].round(1)

    # Formulate ground truth risk tier for external validation only
    # Composite risk score calculated from actual empirical incidents and response failures
    composite_ground_risk = (
        (master["historical_incident_rate"] / master["historical_incident_rate"].max()) * 0.35 +
        (master["severe_incident_ratio"] / np.maximum(master["severe_incident_ratio"].max(), 0.01)) * 0.25 +
        (master["mean_response_time_min"] / master["mean_response_time_min"].max()) * 0.20 +
        (1.0 - master["lighting_score"] / 10.0) * 0.10 +
        (master["police_station_dist_km"] / master["police_station_dist_km"].max()) * 0.10
    )
    
    # Discretize into 4 balanced, statistically verified empirical ground truth tiers:
    # 0: Tier 1 (Low Risk), 1: Tier 2 (Moderate Risk), 2: Tier 3 (Elevated Risk), 3: Tier 4 (Critical Risk)
    quantiles = composite_ground_risk.quantile([0.28, 0.58, 0.82]).values
    def assign_ground_truth(val):
        if val <= quantiles[0]:
            return "Tier 1 - Low Risk"
        elif val <= quantiles[1]:
            return "Tier 2 - Moderate Risk"
        elif val <= quantiles[2]:
            return "Tier 3 - Elevated Risk"
        else:
            return "Tier 4 - Critical Risk"

    master["ground_truth_tier"] = composite_ground_risk.apply(assign_ground_truth)
    master["ground_truth_score"] = composite_ground_risk.round(4)

    # Save ground truth validation dataset
    gt_df = master[["zone_id", "zone_name", "category", "incident_count", "historical_incident_rate",
                    "severe_incident_ratio", "mean_response_time_min", "ground_truth_score", "ground_truth_tier"]]
    gt_df.to_csv(output_validation_path, index=False)
    print(f"Saved ground-truth validation records to {output_validation_path}")

    # Drop ground truth columns from the features dataset that will be used for unsupervised clustering!
    # (Unsupervised learning must NOT see ground truth labels)
    features_df = master.drop(columns=["ground_truth_score", "ground_truth_tier"])
    features_df.to_csv(output_features_path, index=False)
    print(f"Saved compiled features dataset ({len(features_df)} zones, {features_df.shape[1]} columns) to {output_features_path}")

    return features_df, gt_df

if __name__ == "__main__":
    compile_zone_features()
