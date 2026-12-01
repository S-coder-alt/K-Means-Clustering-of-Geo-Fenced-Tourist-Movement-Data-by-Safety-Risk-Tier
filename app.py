"""
Interactive Web Application for Geo-Fenced Tourist Risk Segmentation
INT 396: Unsupervised Machine Learning
Serves interactive Leaflet map, Chart.js analytics, What-If risk simulator,
validation dashboard, and data explorer.
"""

import os
import sys
import csv
import json
from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.predictor import ZoneRiskPredictor

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

# Initialize predictor using absolute path so app.py works from any working directory
predictor = ZoneRiskPredictor(models_dir=os.path.join(BASE_DIR, "models"))


def _parse_csv_value(val):
    """Convert CSV string cells to int/float where appropriate."""
    try:
        if val == "":
            return val
        if "." in val or "e" in val.lower():
            return float(val)
        return int(val)
    except ValueError:
        return val


@app.route("/")
def index():
    """Serves the primary web dashboard."""
    return render_template("index.html")


@app.route("/api/zones", methods=["GET"])
def get_zones():
    """Returns all geo-fenced tourist zones with metadata and assigned risk tiers."""
    csv_path = os.path.join(BASE_DIR, "data", "processed", "clustered_zones.csv")
    if not os.path.exists(csv_path):
        return jsonify({"error": "Clustered zones dataset not found. Run run_pipeline.py first."}), 404

    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        zones = [{k: _parse_csv_value(v) for k, v in row.items()} for row in reader]

    return jsonify({
        "total_zones": len(zones),
        "zones": zones
    })

@app.route("/api/clusters", methods=["GET"])
def get_cluster_profiles():
    """Returns cluster centroid metrics, tier descriptions, and PCA parameters."""
    profiles_path = os.path.join(BASE_DIR, "models", "cluster_profiles.json")
    if not os.path.exists(profiles_path):
        return jsonify({"error": "Cluster profiles not found."}), 404
        
    with open(profiles_path, "r") as f:
        profiles = json.load(f)
    return jsonify(profiles)

@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    """Returns K-selection diagnostics (Inertia / Elbow, Silhouette, Davies-Bouldin)."""
    metrics_path = os.path.join(BASE_DIR, "reports", "cluster_metrics.json")
    if not os.path.exists(metrics_path):
        return jsonify({"error": "Cluster metrics not found."}), 404
        
    with open(metrics_path, "r") as f:
        metrics = json.load(f)
    return jsonify(metrics)

@app.route("/api/validation", methods=["GET"])
def get_validation_report():
    """Returns historical incident record validation metrics and contingency matrix."""
    report_path = os.path.join(BASE_DIR, "reports", "validation_report.json")
    matrix_path = os.path.join(BASE_DIR, "reports", "contingency_matrix.csv")
    
    if not os.path.exists(report_path):
        return jsonify({"error": "Validation report not found."}), 404
        
    with open(report_path, "r") as f:
        report = json.load(f)
        
    matrix_dict = {}
    if os.path.exists(matrix_path):
        with open(matrix_path, "r", encoding="utf-8", newline="") as f:
            rows_raw = list(csv.reader(f))
        if rows_raw:
            columns = rows_raw[0][1:]
            row_names = [r[0] for r in rows_raw[1:]]
            data = [[_parse_csv_value(v) for v in r[1:]] for r in rows_raw[1:]]
            matrix_dict = {
                "columns": columns,
                "rows": row_names,
                "data": data
            }
        
    return jsonify({
        "validation_report": report,
        "contingency_matrix": matrix_dict
    })

@app.route("/api/predict", methods=["POST"])
def predict_risk():
    """
    Evaluates risk tier for user-supplied zone features via What-If Simulator.
    """
    try:
        data = request.get_json(force=True)
        result = predictor.predict_zone_risk(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/download/<filename>", methods=["GET"])
def download_file(filename):
    """Allows downloading processed datasets and reports."""
    allowed = {
        "clustered_zones.csv": os.path.join(BASE_DIR, "data", "processed", "clustered_zones.csv"),
        "contingency_matrix.csv": os.path.join(BASE_DIR, "reports", "contingency_matrix.csv"),
        "incident_ground_truth.csv": os.path.join(BASE_DIR, "data", "processed", "incident_ground_truth.csv"),
        "cluster_metrics.json": os.path.join(BASE_DIR, "reports", "cluster_metrics.json"),
        "validation_report.json": os.path.join(BASE_DIR, "reports", "validation_report.json"),
        "SOTA_DOCUMENT.pdf": os.path.join(BASE_DIR, "SOTA_DOCUMENT.pdf"),
        "IEEE_PROJECT_REPORT.pdf": os.path.join(BASE_DIR, "IEEE_PROJECT_REPORT.pdf"),
        "INT396_Project_Presentation.pptx": os.path.join(BASE_DIR, "INT396_Project_Presentation.pptx"),
        "CA_PROJECT_REPORT.md": os.path.join(BASE_DIR, "CA_PROJECT_REPORT.md"),
    }
    if filename in allowed and os.path.exists(allowed[filename]):
        return send_file(allowed[filename], as_attachment=True)
    return jsonify({"error": "File not found or access denied."}), 404

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Tourist Zone Risk Segmentation Dashboard on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
