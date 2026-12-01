"""
Shared configuration constants for Geo-Fenced Tourist Risk Segmentation.
Kept free of heavy binary dependencies so the web app and inference
engine can run cleanly under strict Windows Application Control policies.
"""

FEATURE_COLUMNS = [
    # Geo-fenced movement features
    "footfall_density",
    "avg_dwell_time_min",
    "crowd_velocity_kmh",
    "movement_entropy",
    # Time-of-day features
    "night_movement_ratio",
    "peak_rush_ratio",
    "late_night_isolation_index",
    # Infrastructure & incident history
    "historical_incident_rate",
    "severe_incident_ratio",
    "mean_response_time_min",
    "police_station_dist_km",
    "lighting_score",
    "cctv_coverage_pct"
]

RISK_TIER_CONFIG = {
    0: {
        "tier_name": "Tier 1 - Low Risk",
        "badge": "Low Risk (Safe)",
        "color": "#10B981",  # Emerald Green
        "description": "High surveillance, excellent lighting, low incident history, rapid emergency response.",
        "action_recommendation": "Standard routine tourist patrols; promote family & evening tourism."
    },
    1: {
        "tier_name": "Tier 2 - Moderate Risk",
        "badge": "Moderate (Monitored)",
        "color": "#06B6D4",  # Cyan
        "description": "Dense daytime crowds, steady night activity, adequate lighting with isolated blindspots.",
        "action_recommendation": "Deploy mobile information booths; periodic evening bike patrols."
    },
    2: {
        "tier_name": "Tier 3 - Elevated Risk",
        "badge": "Elevated (Caution)",
        "color": "#F59E0B",  # Amber
        "description": "High late-night footfall, higher dwell times, elevated incident frequency, moderate response delay.",
        "action_recommendation": "Increase CCTV density; station dedicated quick-response units from 22:00 to 05:00."
    },
    3: {
        "tier_name": "Tier 4 - Critical Risk",
        "badge": "Critical (High Alert)",
        "color": "#EF4444",  # Crimson Red
        "description": "Isolated late-night clusters, high severe incident ratio, poor lighting, distant emergency infrastructure.",
        "action_recommendation": "Mandate high-mast lighting upgrades, install SOS call-points, permanent 24/7 tourist police post."
    }
}
