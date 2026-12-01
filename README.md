# 🛡️ K-Means Clustering of Geo-Fenced Tourist Movement Data by Safety-Risk Tier

> **INT 396: Unsupervised Machine Learning — Continuous Assessment (CA) Project**  
> An end-to-end unsupervised spatial-temporal clustering framework and interactive GIS dashboard to classify urban tourist zones into empirical Safety-Risk Tiers.

---

## 📌 Project Overview
Urban tourist destinations exhibit complex spatio-temporal crowd movements, sharp nocturnal fluctuations, and varied security infrastructures. This project addresses the challenge of tourist safety management by applying **K-Means Clustering** to segment **60 geo-fenced tourist zones** into **Safety-Risk Tiers** without human labeling.

The system features:
1. **Multi-Domain Feature Engineering:** Ingests GPS telemetry (footfall density, crowd speed, dwell variance), time-of-day ratios (night movement, rush hour ratio, late-night isolation), and physical/incident metrics (incident rates, severe crime ratios, response latency, lighting, and police proximity).
2. **K-Means Optimization:** Determines optimal $K=4$ using the **Elbow Method (Inertia)** and **Silhouette Analysis**.
3. **Semantic Risk Tier Ranking:** Unsupervised Centroid Risk Index sorting from **Tier 1 (Safe Haven)** to **Tier 4 (Critical High Alert)**.
4. **PCA Dimensionality Reduction:** Projects $D=13$ dimensional features into 2D/3D components explaining **80.41%** of spatial variance.
5. **Historical Ground-Truth Validation:** Evaluates clusters against 1,500 historical incident response logs using **Adjusted Rand Index (ARI)**, **Normalized Mutual Information (NMI)**, **V-Measure**, **Contingency Matrix**, and **Spearman Rank Correlation** ($r_s = 0.7666, p < 0.001$).
6. **Full-Stack Interactive Dashboard:** Web application built with Flask, Leaflet.js, and Chart.js featuring interactive mapping, analytics, real-time What-If scenario simulation, and a data explorer.

---

## 📂 Project Directory Structure

```text
int 396 project/
├── CA_PROJECT_REPORT.md       # Comprehensive academic submission report (INT 396)
├── README.md                  # Project documentation & run guide (this file)
├── app.py                     # Flask web server & REST API
├── run.py                     # Interactive cross-platform terminal menu
├── run_pipeline.py            # End-to-end CLI execution script (Steps 1, 2, 3)
├── test_pipeline.py           # Unit and integration verification test suite
├── run_app.bat                # One-click Windows launcher for Web Dashboard
├── run_pipeline.bat           # One-click Windows launcher for CLI Pipeline
├── run_tests.bat              # One-click Windows launcher for Test Suite
├── data/
│   ├── raw/
│   │   ├── raw_zones_metadata.csv     # 60 geo-fenced zones metadata & coordinates
│   │   ├── raw_movement_pings.csv     # 35,000 GPS movement telemetry pings
│   │   └── raw_incident_records.csv   # 1,500 historical incident logs
│   └── processed/
│       ├── tourist_zones_features.csv # Compiled 13-feature matrix
│       ├── clustered_zones.csv        # Zones with assigned Risk Tiers & PCA coords
│       └── incident_ground_truth.csv  # Ground truth records for validation
├── models/
│   ├── kmeans_model.joblib            # Trained scikit-learn K-Means model (k=4)
│   ├── scaler.joblib                  # Fitted StandardScaler
│   ├── pca_model.joblib               # Fitted PCA transformer (3 components)
│   └── cluster_profiles.json          # Centroid profiles & tier mapping metadata
├── reports/
│   ├── cluster_metrics.json           # Elbow & Silhouette scores (K=2 to 8)
│   ├── validation_report.json         # ARI, NMI, V-Measure, Spearman stats
│   └── contingency_matrix.csv         # 4x4 Confusion / Contingency cross-tabulation
├── src/
│   ├── __init__.py
│   ├── data_generator.py              # Telemetry & incident synthesis engine
│   ├── feature_engineering.py         # Multi-modal feature compilation pipeline
│   ├── clustering_engine.py           # Scaling, Elbow/Silhouette, K-Means, Risk Sorting
│   ├── validation_engine.py           # Internal & external ground-truth validation
│   └── predictor.py                   # Real-time inference & What-If evaluation
├── static/
│   ├── css/
│   │   └── styles.css                 # Modern dark glassmorphic responsive styles
│   └── js/
│       └── app.js                     # Leaflet map, Chart.js & AJAX controller
└── templates/
    └── index.html                     # Main interactive dashboard UI
```

---

## 🚀 How to Run the Project

### Prerequisites
Make sure Python 3.12 (with `scikit-learn`, `pandas`, `numpy`, `scipy`, `flask`, `flask-cors`, `joblib`) is available.

---

### Option 1: One-Click Windows Launcher (Recommended)
Simply double-click:
- **`run_app.bat`**  
  *Auto-detects Python, verifies all datasets/models, starts the web server on `http://127.0.0.1:5000`, and opens your default browser automatically!*

---

### Option 2: Interactive Terminal Launcher
Open PowerShell or Command Prompt in the project folder and run:
```bash
python run.py
```
*(Or specify Python 3.12: `& "C:\Users\sg121\AppData\Local\Programs\Python\Python312\python.exe" run.py`)*

You will see an interactive menu:
```text
=================================================================
  GEO-FENCED TOURIST RISK SEGMENTATION (INT 396)
  Unsupervised Machine Learning - K-Means Clustering
=================================================================
 [1] Run End-to-End Pipeline (Compile Features, Train, Validate)
 [2] Launch Interactive Web Dashboard (Flask + Leaflet + Chart.js)
 [3] Run Verification & Unit Test Suite
 [4] Open Generated Reports & Datasets Directory
 [5] Exit
=================================================================
```

---

### Option 3: Run Full Pipeline via Command Line
To run the complete 3-step unsupervised pipeline:
```bash
python run_pipeline.py
```
*(Or double-click `run_pipeline.bat`)*

**Execution Steps Performed:**
1. **Step 1:** Ingests raw GPS pings and historical logs; engineers 13 features across movement, temporal, and infrastructure domains.
2. **Step 2:** Evaluates Elbow Curve and Silhouette coefficients ($K=2 \dots 8$), trains K-Means++ ($K=4$), computes PCA coordinates, and maps clusters to Safety Tiers.
3. **Step 3:** Validates clusters against 1,500 historical incident response records; computes ARI, NMI, V-Measure, Spearman correlation, and contingency matrix.

---

### Option 4: Start Web Application Manually
```bash
python app.py
```
Then navigate to: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

### Option 5: Run Automated Unit Tests
```bash
python test_pipeline.py
```
*(Or double-click `run_tests.bat`)*

---

## 🖥️ Interactive Web Dashboard Features

| Tab | Feature Description |
|---|---|
| **🗺️ Geo-Spatial Map** | Full-screen interactive Leaflet.js dark map displaying 60 geo-fenced zones with radius perimeters and color-coded markers. Click any zone to view its footfall density, night ratio, response latency, and tactical safety directives. Filter by Risk Tier (All, Safe, Moderate, Elevated, Critical). |
| **📊 Clustering & Diagnostics** | Four interactive Chart.js visualizations: **1) Elbow Curve (Inertia vs K)** highlighting inflection at $K=4$; **2) Silhouette Score Analysis**; **3) Centroid Multi-Criteria Risk Radar**; **4) PCA 2D Cluster Space Scatter Plot** ($80.4\%$ variance). |
| **🧪 What-If Risk Simulator** | Interactive slider panel allowing evaluators to simulate a hypothetical tourist zone (adjust footfall, night %, dwell time, police distance, lighting, CCTV). Calls the `/api/predict` endpoint to output real-time Risk Tier classification, Euclidean centroid distances, and tactical police recommendations. |
| **📋 Historical Incident Validation** | Live scorecard displaying **ARI (0.2943)**, **NMI (0.4549)**, **V-Measure (0.4549)**, and **Homogeneity**. Displays a color-coded **Contingency Matrix Heatmap** and **Spearman Rank Correlation** metrics ($r_s = 0.7666, p < 0.001$). |
| **🗄️ Zone Data Explorer** | Real-time searchable data table of all 60 zones with one-click direct download buttons for `clustered_zones.csv`, `contingency_matrix.csv`, and `validation_report.json`. |

---

## 📊 Summary of Clustering Results

| Risk Tier | Label | Zones | Footfall Density | Night Footfall | Incident Rate | Police Dist | Response Latency | Lighting |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Tier 1** | Low Risk (Safe) | 6 (10%) | 1,521.2 /$\text{km}^2$ | 28.5% | 0.099 /10k | 0.62 km | 8.8 min | 8.3 / 10 |
| **Tier 2** | Moderate (Monitored) | 29 (48%) | 943.6 /$\text{km}^2$ | 23.4% | 0.155 /10k | 1.40 km | 12.3 min | 7.7 / 10 |
| **Tier 3** | Elevated (Caution) | 9 (15%) | 1,664.2 /$\text{km}^2$ | 66.9% | 0.173 /10k | 1.61 km | 13.2 min | 7.0 / 10 |
| **Tier 4** | Critical (High Alert) | 16 (27%) | 188.4 /$\text{km}^2$ | 31.1% | 0.759 /10k | 3.82 km | 24.0 min | 4.4 / 10 |

---

## 🔬 Historical Validation Highlights
- **Adjusted Rand Index (ARI):** `0.2943` (Adjusted for chance)
- **Normalized Mutual Information (NMI):** `0.4549`
- **V-Measure (Harmonic Mean):** `0.4549`
- **Spearman Rank Correlation (Risk Tier vs Incident Rate):** `rs = 0.7666` ($p = 9.40 \times 10^{-13}$, statistically significant monotonic correlation)
- **Spearman Rank Correlation (Risk Tier vs Response Latency):** `rs = 0.7556` ($p = 2.99 \times 10^{-12}$)
- **Contingency Matrix:** Tier 4 captures **100% (11 of 11)** of all empirical severe danger zones with **0 false positives** in Tier 1.

---

## 📡 REST API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/` | `GET` | Renders the interactive Web GIS Dashboard |
| `/api/zones` | `GET` | Returns JSON of all 60 geo-fenced zones with risk tiers and telemetry |
| `/api/clusters` | `GET` | Returns centroid coordinates, PCA variance, and tier metadata |
| `/api/metrics` | `GET` | Returns K-selection diagnostics (Elbow Inertia and Silhouette scores) |
| `/api/validation` | `GET` | Returns ARI, NMI, V-measure, contingency matrix, and hypothesis stats |
| `/api/predict` | `POST` | Accepts custom zone JSON payload and returns predicted Risk Tier |
| `/api/download/<file>` | `GET` | Downloads CSV/JSON reports (`clustered_zones.csv`, etc.) |

---

## 🎓 Academic Submission Details
For full theoretical derivations, mathematical formulas, hypothesis testing details, and tactical recommendations, see:
**[CA_PROJECT_REPORT.md](CA_PROJECT_REPORT.md)**.
