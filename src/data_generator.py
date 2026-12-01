"""
Geo-Fenced Tourist Movement & Incident Data Generator
Generates realistic raw telemetry, spatial boundaries, and incident records
for 60 distinct tourist zones across varied urban and coastal landscapes.
"""

import os
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

ZONE_TEMPLATES = [
    # Category, Base Lat/Lon offset, Radius (m), Base Footfall, Base Night Ratio, Base Risk Factor, Base Police Dist, Lighting, CCTV
    ("Heritage Fort & Palace", "Heritage", 15.498, 73.818, 550, 4200, 0.12, 0.18, 1.2, 8.5, 85),
    ("Old Town Cathedral Square", "Heritage", 15.503, 73.912, 400, 3800, 0.15, 0.15, 0.8, 8.8, 90),
    ("Colonial Museum Walk", "Heritage", 15.492, 73.829, 350, 2900, 0.10, 0.12, 0.6, 9.0, 92),
    ("Ancient Stone Amphitheater", "Heritage", 15.512, 73.805, 450, 2100, 0.18, 0.22, 1.8, 7.2, 70),
    ("Spice Plantation Heritage Trail", "Heritage", 15.421, 74.020, 800, 1600, 0.08, 0.10, 3.2, 6.0, 50),
    ("Dynasty Gate & Clocktower", "Heritage", 15.496, 73.835, 300, 3500, 0.20, 0.19, 0.9, 8.2, 80),
    ("Maritime Naval Museum", "Heritage", 15.385, 73.834, 400, 1900, 0.09, 0.11, 1.5, 7.8, 75),
    ("Fortress Bastion Viewpoint", "Heritage", 15.525, 73.774, 500, 2400, 0.28, 0.35, 2.8, 6.5, 60),

    ("Central Marina Promenade", "Waterfront", 15.489, 73.808, 600, 5200, 0.24, 0.20, 0.7, 8.5, 88),
    ("Sunset Palm Beach North", "Waterfront", 15.545, 73.755, 750, 6100, 0.38, 0.42, 1.9, 7.0, 65),
    ("Sunset Palm Beach South", "Waterfront", 15.535, 73.759, 700, 5800, 0.40, 0.45, 2.1, 6.8, 62),
    ("Rocky Lighthouse Cove", "Waterfront", 15.530, 73.748, 450, 1800, 0.45, 0.52, 3.5, 4.8, 40),
    ("Fisherman Harbor Wharf", "Waterfront", 15.482, 73.821, 500, 2600, 0.30, 0.32, 1.4, 7.0, 68),
    ("Golden Sands Bay", "Waterfront", 15.580, 73.738, 850, 6500, 0.35, 0.38, 2.0, 6.9, 72),
    ("Mangrove Estuary Boardwalk", "Waterfront", 15.460, 73.865, 600, 1400, 0.15, 0.20, 2.4, 5.5, 45),
    ("Azure Coral Beach", "Waterfront", 15.602, 73.725, 650, 4300, 0.42, 0.48, 2.6, 6.2, 55),

    ("Neon Strip Entertainment District", "Nightlife", 15.551, 73.760, 500, 7200, 0.68, 0.62, 1.1, 7.8, 82),
    ("Electric Alley Club Corridor", "Nightlife", 15.558, 73.765, 400, 5900, 0.74, 0.70, 1.5, 6.9, 75),
    ("Moonlight Beach Lounge Row", "Nightlife", 15.572, 73.745, 550, 4800, 0.70, 0.65, 2.3, 6.0, 58),
    ("Underground Music Precinct", "Nightlife", 15.548, 73.771, 350, 3400, 0.78, 0.75, 2.7, 5.2, 52),
    ("Skyline Rooftop Pub Cluster", "Nightlife", 15.495, 73.825, 300, 3900, 0.58, 0.40, 0.5, 8.8, 88),
    ("Midnight Tavern Hub", "Nightlife", 15.564, 73.758, 450, 5100, 0.72, 0.68, 1.8, 6.4, 65),
    ("Bohemian Night Bazaar Strip", "Nightlife", 15.585, 73.748, 600, 6400, 0.62, 0.55, 2.2, 6.5, 70),

    ("Grand Artisan Flea Market", "Market", 15.578, 73.742, 650, 6800, 0.26, 0.35, 1.6, 7.5, 78),
    ("Old City Spice Bazaar", "Market", 15.500, 73.832, 400, 5400, 0.20, 0.28, 0.8, 8.2, 85),
    ("Riverside Night Flea Market", "Market", 15.568, 73.752, 550, 6100, 0.55, 0.48, 1.9, 7.1, 72),
    ("Textile & Handicrafts Arcade", "Market", 15.492, 73.830, 350, 4100, 0.14, 0.16, 0.6, 8.9, 90),
    ("Seafood & Produce Central Plaza", "Market", 15.486, 73.824, 450, 4900, 0.22, 0.25, 0.9, 7.9, 80),
    ("Jewelry & Gems Covered Market", "Market", 15.498, 73.828, 300, 3600, 0.12, 0.14, 0.5, 9.2, 95),

    ("Cliffside Panoramic Overlook", "Scenic", 15.590, 73.731, 400, 1500, 0.35, 0.45, 3.8, 4.2, 30),
    ("Eagle Crest Mountain Trail", "Scenic", 15.520, 73.880, 900, 1100, 0.22, 0.38, 4.5, 3.8, 25),
    ("Hidden Lagoon & Valley Gap", "Scenic", 15.615, 73.719, 700, 950, 0.42, 0.58, 4.8, 3.5, 20),
    ("Coastal Bluff Hiking Path", "Scenic", 15.538, 73.742, 800, 1300, 0.32, 0.42, 3.6, 4.5, 35),
    ("Sunset Point Ridge", "Scenic", 15.598, 73.728, 500, 2200, 0.40, 0.48, 3.2, 5.0, 42),
    ("Waterfall Sanctuary Reserve", "Scenic", 15.312, 74.225, 1200, 800, 0.08, 0.25, 5.5, 2.9, 15),

    ("Central Railway Terminus Square", "Transit", 15.399, 73.931, 500, 8500, 0.36, 0.38, 0.4, 8.2, 88),
    ("Intercity Tourist Bus Terminal", "Transit", 15.493, 73.839, 450, 7200, 0.38, 0.40, 0.6, 7.8, 82),
    ("International Cruise Pier", "Transit", 15.405, 73.805, 600, 4600, 0.18, 0.20, 0.8, 8.5, 90),
    ("Airport Shuttle Transfer Hub", "Transit", 15.381, 73.831, 400, 5800, 0.42, 0.32, 0.5, 9.0, 94),
    ("Water Taxi & Ferry Dock", "Transit", 15.497, 73.820, 350, 3900, 0.25, 0.24, 0.7, 8.0, 85),

    ("Royal Botanical Sanctuary", "Park", 15.485, 73.840, 700, 2800, 0.10, 0.12, 1.2, 7.6, 78),
    ("Urban Riverside Green Park", "Park", 15.490, 73.826, 500, 3300, 0.22, 0.20, 0.9, 8.0, 82),
    ("Dune Eco-Preserve Dunes", "Park", 15.589, 73.735, 900, 1200, 0.28, 0.38, 3.4, 4.8, 38),
    ("Hillside Deer Forest Park", "Park", 15.472, 73.855, 850, 1400, 0.16, 0.26, 2.9, 5.5, 48),
    ("Peace Memorial Sculpture Park", "Park", 15.508, 73.822, 450, 2400, 0.12, 0.14, 1.0, 8.4, 80),

    # Additional diverse zones to make 60 complete representative zones
    ("Secluded Sea Caves Point", "Scenic", 15.625, 73.712, 600, 700, 0.48, 0.65, 5.2, 3.0, 18),
    ("Backwater Kayak Launch Point", "Waterfront", 15.452, 73.882, 500, 1250, 0.14, 0.22, 2.5, 5.8, 50),
    ("Heritage Lighthouse Hilltop", "Heritage", 15.532, 73.762, 450, 2900, 0.30, 0.32, 2.0, 7.1, 72),
    ("Gourmet Food Truck Park", "Nightlife", 15.542, 73.768, 400, 4600, 0.60, 0.45, 1.4, 7.5, 76),
    ("Artisan Ceramic Village", "Heritage", 15.478, 73.910, 500, 1800, 0.08, 0.10, 1.8, 7.5, 70),
    ("Surfer Reef Break Beach", "Waterfront", 15.610, 73.722, 650, 3100, 0.32, 0.36, 2.7, 6.0, 54),
    ("Neon Arcade Game Alley", "Nightlife", 15.554, 73.762, 250, 3800, 0.65, 0.50, 1.0, 8.1, 84),
    ("Historic Church of Bells", "Heritage", 15.505, 73.834, 350, 3200, 0.11, 0.12, 0.7, 8.8, 88),
    ("Vintage Souvenir Flea Lane", "Market", 15.574, 73.749, 450, 4700, 0.38, 0.36, 1.5, 7.2, 75),
    ("Pine Forest Canopy Walk", "Park", 15.465, 73.870, 750, 1350, 0.15, 0.28, 3.1, 5.2, 42),
    ("Harbor Ferry Terminal Pier", "Transit", 15.498, 73.815, 400, 4500, 0.22, 0.25, 0.8, 8.3, 86),
    ("Midnight Rave Sandspit", "Nightlife", 15.630, 73.708, 700, 2500, 0.82, 0.85, 4.6, 3.8, 32),
    ("Pilgrim Sanctuary Shrine", "Heritage", 15.520, 73.845, 500, 3100, 0.14, 0.16, 1.3, 8.0, 82),
    ("Scenic Riverfront Jetty", "Waterfront", 15.491, 73.822, 350, 3700, 0.28, 0.26, 0.9, 7.9, 82),
    ("Deserted Quarry Cliff", "Scenic", 15.570, 73.790, 600, 650, 0.50, 0.70, 5.0, 2.8, 15)
]

def generate_zones_metadata():
    """Generates geo-fenced zones metadata dataframe."""
    zones = []
    for idx, (name, cat, lat, lon, rad, footfall, night_r, risk_fac, pol_dist, light, cctv) in enumerate(ZONE_TEMPLATES):
        zone_id = f"Z{idx+1:02d}"
        # Small noise for natural variance
        noise = np.random.normal(0, 0.05)
        area_sqkm = round((np.pi * (rad / 1000.0) ** 2), 3)
        
        zones.append({
            "zone_id": zone_id,
            "zone_name": name,
            "category": cat,
            "latitude": round(lat, 5),
            "longitude": round(lon, 5),
            "radius_meters": rad,
            "area_sqkm": area_sqkm,
            "base_footfall_daily": int(footfall * (1 + noise)),
            "base_night_ratio": round(float(np.clip(night_r + noise*0.5, 0.05, 0.95)), 3),
            "base_risk_factor": round(float(np.clip(risk_fac + noise*0.3, 0.05, 0.95)), 3),
            "police_station_dist_km": round(float(max(0.2, pol_dist + noise*0.5)), 2),
            "lighting_score": round(float(np.clip(light - noise*1.5, 1.0, 10.0)), 1),
            "cctv_coverage_pct": round(float(np.clip(cctv - noise*8.0, 5.0, 99.0)), 1)
        })
    df = pd.DataFrame(zones)
    return df

def generate_telemetry_pings(zones_df, num_pings=35000):
    """Generates synthetic GPS/movement pings for geo-fenced tourist movement."""
    pings = []
    start_date = datetime.now() - timedelta(days=30)
    
    # Weight sampling by zone footfall
    weights = zones_df["base_footfall_daily"].values / zones_df["base_footfall_daily"].sum()
    
    for _ in range(num_pings):
        zone_idx = np.random.choice(len(zones_df), p=weights)
        zone = zones_df.iloc[zone_idx]
        
        # Determine timestamp: either daytime or nighttime based on zone night ratio
        day_offset = np.random.randint(0, 30)
        is_night = (np.random.rand() < zone["base_night_ratio"])
        
        if is_night:
            hour = np.random.choice([22, 23, 0, 1, 2, 3, 4])
        else:
            hour = np.random.choice(list(range(6, 22)))
            
        minute = np.random.randint(0, 60)
        second = np.random.randint(0, 60)
        ts = start_date + timedelta(days=day_offset, hours=int(hour), minutes=minute, seconds=second)
        
        # Spatial random offset within radius (approximate lat/lon degrees)
        r_deg = (zone["radius_meters"] / 111000.0) * np.sqrt(np.random.rand())
        theta = np.random.rand() * 2 * np.pi
        lat = zone["latitude"] + r_deg * np.cos(theta)
        lon = zone["longitude"] + (r_deg * np.sin(theta)) / np.cos(np.radians(zone["latitude"]))
        
        # Speed (km/h) and Dwell time (minutes)
        if zone["category"] in ["Scenic", "Heritage", "Park"]:
            speed = np.random.normal(3.2, 1.1)
            dwell = np.random.exponential(65) + 15
        elif zone["category"] == "Nightlife":
            speed = np.random.normal(2.1, 0.8)
            dwell = np.random.exponential(110) + 30
        elif zone["category"] == "Transit":
            speed = np.random.normal(5.8, 2.0)
            dwell = np.random.exponential(25) + 5
        else: # Waterfront, Market
            speed = np.random.normal(2.8, 1.0)
            dwell = np.random.exponential(50) + 15
            
        speed = max(0.4, round(speed, 2))
        dwell = max(5, round(dwell, 1))
        
        pings.append({
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "zone_id": zone["zone_id"],
            "latitude": round(lat, 6),
            "longitude": round(lon, 6),
            "speed_kmh": speed,
            "dwell_time_min": dwell,
            "is_weekend": 1 if ts.weekday() >= 5 else 0,
            "hour": hour
        })
        
    return pd.DataFrame(pings)

def generate_incident_records(zones_df, num_incidents=1500):
    """
    Generates historical incident records over the past 12 months with
    realistic severity, response times, and incident categories.
    """
    incidents = []
    start_date = datetime.now() - timedelta(days=365)
    
    # Calculate relative incident propensity per zone
    # Higher risk factors, higher police distance, lower lighting -> more incidents
    propensities = (
        zones_df["base_risk_factor"].values * 3.5 +
        (zones_df["police_station_dist_km"].values / 2.0) +
        (10.0 - zones_df["lighting_score"].values) * 0.4 +
        (zones_df["base_footfall_daily"].values / 3000.0)
    )
    weights = propensities / propensities.sum()
    
    incident_types = [
        ("Pickpocketing / Petty Theft", 1, 0.40),
        ("Disorderly Conduct / Harassment", 2, 0.25),
        ("Late-night Physical Altercation", 3, 0.15),
        ("Accidental Injury / Fall", 2, 0.10),
        ("Severe Assault / Robbery", 4, 0.06),
        ("Lost / Stranded in Secluded Area", 2, 0.04)
    ]
    
    type_names = [t[0] for t in incident_types]
    type_severities = [t[1] for t in incident_types]
    type_probs = [t[2] for t in incident_types]
    
    for i in range(num_incidents):
        zone_idx = np.random.choice(len(zones_df), p=weights)
        zone = zones_df.iloc[zone_idx]
        
        # Incident type selection with risk tier skewing
        if zone["base_risk_factor"] > 0.5:
            # Shift weight towards higher severity
            skewed_probs = [0.25, 0.25, 0.25, 0.07, 0.12, 0.06]
            chosen_type_idx = np.random.choice(len(type_names), p=skewed_probs)
        else:
            chosen_type_idx = np.random.choice(len(type_names), p=type_probs)
            
        inc_type = type_names[chosen_type_idx]
        severity = type_severities[chosen_type_idx]
        
        # Timestamp
        day_offset = np.random.randint(0, 365)
        # Night skew for severe incidents
        if severity >= 3:
            hour = np.random.choice([21, 22, 23, 0, 1, 2, 3, 4, 5])
        else:
            hour = np.random.randint(0, 24)
            
        ts = start_date + timedelta(days=day_offset, hours=int(hour), minutes=np.random.randint(0, 60))
        
        # Historical police/ambulance response time (minutes)
        # Highly influenced by distance to police station and lighting/road conditions
        base_resp = 5.0 + (zone["police_station_dist_km"] * 3.8) + (10.0 - zone["lighting_score"]) * 0.8
        resp_time = max(3.0, round(np.random.normal(base_resp, base_resp * 0.25), 1))
        
        incidents.append({
            "incident_id": f"INC-{20250000 + i}",
            "zone_id": zone["zone_id"],
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "hour": hour,
            "incident_type": inc_type,
            "severity_level": severity,  # 1: Minor, 2: Moderate, 3: High, 4: Critical
            "response_time_minutes": resp_time,
            "resolved": np.random.choice([1, 1, 1, 0], p=[0.88, 0.07, 0.03, 0.02])
        })
        
    return pd.DataFrame(incidents)

def run_data_generation():
    """Generates and writes all raw datasets to disk."""
    print("Generating raw tourist zones metadata...")
    zones_df = generate_zones_metadata()
    zones_path = os.path.join("data", "raw", "raw_zones_metadata.csv")
    zones_df.to_csv(zones_path, index=False)
    print(f"Saved {len(zones_df)} zones to {zones_path}")
    
    print("Generating movement telemetry pings (35,000 records)...")
    pings_df = generate_telemetry_pings(zones_df, num_pings=35000)
    pings_path = os.path.join("data", "raw", "raw_movement_pings.csv")
    pings_df.to_csv(pings_path, index=False)
    print(f"Saved {len(pings_df)} telemetry pings to {pings_path}")
    
    print("Generating historical incident response logs (1,500 records)...")
    incidents_df = generate_incident_records(zones_df, num_incidents=1500)
    incidents_path = os.path.join("data", "raw", "raw_incident_records.csv")
    incidents_df.to_csv(incidents_path, index=False)
    print(f"Saved {len(incidents_df)} incident records to {incidents_path}")
    
    return zones_df, pings_df, incidents_df

if __name__ == "__main__":
    run_data_generation()
