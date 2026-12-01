"""
PowerPoint Presentation Generator (16:9 Widescreen)
K-Means Clustering of Geo-Fenced Tourist Movement Data by Safety-Risk Tier
INT 396 — Unsupervised Machine Learning CA Project

Generates an 11-slide executive & academic deck with native PowerPoint
charts (Elbow, Davies-Bouldin, PCA Scatter, SOTA Benchmark) and styled tables.
"""

import os
import json
import csv
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─── Color Palette (Cohesive with Web GIS Dashboard) ─────────────────────────
C_DARK_BG   = RGBColor(0x0B, 0x11, 0x20)  # Deep slate navy
C_NAVY      = RGBColor(0x1E, 0x3A, 0x5F)  # Header navy
C_LIGHT_BG  = RGBColor(0xF8, 0xFA, 0xFC)  # Clean slide canvas
C_CARD_BG   = RGBColor(0xFF, 0xFF, 0xFF)  # White card
C_CARD_DARK = RGBColor(0x13, 0x1C, 0x31)  # Dark card on hero slide
C_BORDER    = RGBColor(0xCB, 0xD5, 0xE1)
C_TEXT      = RGBColor(0x0F, 0x17, 0x2A)
C_MUTED     = RGBColor(0x47, 0x55, 0x69)
C_LIGHT_TXT = RGBColor(0xE2, 0xE8, 0xF0)
C_BLUE      = RGBColor(0x25, 0x63, 0xEB)
C_PURPLE    = RGBColor(0x7C, 0x3A, 0xED)
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)

# Risk Tier Colors
C_T1        = RGBColor(0x10, 0xB9, 0x81)  # Emerald Green
C_T2        = RGBColor(0x06, 0xB6, 0xD4)  # Cyan
C_T3        = RGBColor(0xF5, 0x9E, 0x0B)  # Amber
C_T4        = RGBColor(0xEF, 0x44, 0x44)  # Crimson Red

C_T1_BG     = RGBColor(0xEC, 0xFD, 0xF5)
C_T2_BG     = RGBColor(0xEC, 0xFE, 0xFF)
C_T3_BG     = RGBColor(0xFF, 0xFB, 0xEB)
C_T4_BG     = RGBColor(0xFE, 0xF2, 0xF2)
C_ROW_ALT   = RGBColor(0xEF, 0xF6, 0xFF)


def load_project_data():
    with open(os.path.join(BASE_DIR, "reports", "cluster_metrics.json"), "r") as f:
        cluster_metrics = json.load(f)
    with open(os.path.join(BASE_DIR, "reports", "validation_report.json"), "r") as f:
        validation_report = json.load(f)
    with open(os.path.join(BASE_DIR, "reports", "sota_benchmark_results.json"), "r") as f:
        sota_results = json.load(f)
    with open(os.path.join(BASE_DIR, "models", "cluster_profiles.json"), "r") as f:
        cluster_profiles = json.load(f)

    zones = []
    with open(os.path.join(BASE_DIR, "data", "processed", "clustered_zones.csv"), "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            zones.append({
                "zone_name": row["zone_name"],
                "risk_tier_rank": int(row["risk_tier_rank"]),
                "pca_x": float(row["pca_x"]),
                "pca_y": float(row["pca_y"]),
            })

    contingency = []
    with open(os.path.join(BASE_DIR, "reports", "contingency_matrix.csv"), "r", encoding="utf-8") as f:
        contingency = list(csv.reader(f))

    return cluster_metrics, validation_report, sota_results, cluster_profiles, zones, contingency


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, subtitle_text, page_num, total_pages=11):
    # Top navy bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_DARK_BG
    bar.line.fill.background()

    # Thin blue accent line under header
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = C_BLUE
    line.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(10.5), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    # Subtitle
    tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.56), Inches(10.5), Inches(0.32))
    tf2 = tb2.text_frame
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    p2.text = subtitle_text
    p2.font.name = "Calibri"
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    # Slide counter badge
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.85), Inches(0.24), Inches(1.0), Inches(0.42))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_NAVY
    badge.line.color.rgb = C_BLUE
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = f"{page_num} / {total_pages}"
    bp.font.name = "Calibri"
    bp.font.size = Pt(11)
    bp.font.bold = True
    bp.font.color.rgb = C_WHITE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.15), Inches(12.2), Inches(0.28))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.text = "INT 396: Unsupervised Machine Learning CA Project  |  K-Means Clustering of Geo-Fenced Tourist Movement Data by Safety-Risk Tier"
    fp.font.name = "Calibri"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = C_MUTED


def add_card(slide, left, top, width, height, title, bullets, accent_color=C_BLUE, bg_color=C_CARD_BG, title_color=C_TEXT, text_color=C_TEXT, font_size=12.5):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)
    card.adjustments[0] = 0.03

    # Top or left accent strip
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent_color
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.16), width - Inches(0.36), height - Inches(0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Calibri"
    p0.font.size = Pt(14.5)
    p0.font.bold = True
    p0.font.color.rgb = title_color
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.color.rgb = text_color
        p.space_after = Pt(4)
    return card


def style_table(table, col_widths, header_bg=C_NAVY, font_size=10.5, highlight_row=None, highlight_bg=C_T1_BG):
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            fill = cell.fill
            fill.solid()
            if r_idx == 0:
                fill.fore_color.rgb = header_bg
            elif highlight_row is not None and r_idx == highlight_row:
                fill.fore_color.rgb = highlight_bg
            elif r_idx % 2 == 1:
                fill.fore_color.rgb = C_WHITE
            else:
                fill.fore_color.rgb = C_ROW_ALT

            for p in cell.text_frame.paragraphs:
                p.font.name = "Calibri"
                p.font.size = Pt(font_size)
                if r_idx == 0:
                    p.font.bold = True
                    p.font.color.rgb = C_WHITE
                    p.alignment = PP_ALIGN.CENTER
                else:
                    p.font.bold = (c_idx == 0 or (highlight_row is not None and r_idx == highlight_row))
                    p.font.color.rgb = C_TEXT
                    p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER


def build_presentation(output_path):
    (
        cluster_metrics,
        val_report,
        sota_results,
        cluster_profiles,
        zones,
        contingency,
    ) = load_project_data()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, C_DARK_BG)

    # Top accent bar
    top_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = C_BLUE
    top_bar.line.fill.background()

    # Course badge
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.9), Inches(4.8), Inches(0.45))
    badge.fill.solid()
    badge.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    badge.line.color.rgb = C_BLUE
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "INT 396  •  UNSUPERVISED MACHINE LEARNING CA PROJECT"
    bp.font.name = "Calibri"
    bp.font.size = Pt(11.5)
    bp.font.bold = True
    bp.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    # Main Title
    tbox = s1.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(1.8))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "K-Means Clustering of Geo-Fenced Tourist\nMovement Data by Safety-Risk Tier"
    tp.font.name = "Calibri"
    tp.font.size = Pt(40)
    tp.font.bold = True
    tp.font.color.rgb = C_WHITE

    # Subtitle
    sbox = s1.shapes.add_textbox(Inches(0.8), Inches(3.55), Inches(11.4), Inches(0.95))
    stf = sbox.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = (
        "End-to-end unsupervised spatial-temporal clustering framework integrating GPS movement telemetry, "
        "time-of-day dynamics, and historical incident-response validation with an interactive Web GIS Dashboard."
    )
    sp.font.name = "Calibri"
    sp.font.size = Pt(16)
    sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # 4 Hero Stat Cards at bottom
    hero_stats = [
        ("60", "Geo-Fenced Tourist Zones", "Across 7 urban & coastal categories", C_T2),
        ("35,000", "GPS Movement Pings", "30-day spatial & temporal telemetry", C_BLUE),
        ("1,500", "Historical Incident Logs", "12-month emergency response records", C_T3),
        ("4 Tiers", "Unsupervised Risk Segments", "Validated: Spearman rs = 0.767 (p < 1e-12)", C_T1),
    ]
    for idx, (num, lbl, sub, col) in enumerate(hero_stats):
        left = Inches(0.8 + idx * 3.0)
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(4.95), Inches(2.75), Inches(1.75))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_DARK
        card.line.color.rgb = col
        card.line.width = Pt(1.5)
        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.margin_left = Inches(0.18)
        ctf.margin_top = Inches(0.18)
        p1 = ctf.paragraphs[0]
        p1.text = num
        p1.font.name = "Calibri"
        p1.font.size = Pt(28)
        p1.font.bold = True
        p1.font.color.rgb = col
        p2 = ctf.add_paragraph()
        p2.text = lbl
        p2.font.name = "Calibri"
        p2.font.size = Pt(13)
        p2.font.bold = True
        p2.font.color.rgb = C_WHITE
        p2.space_before = Pt(4)
        p3 = ctf.add_paragraph()
        p3.text = sub
        p3.font.name = "Calibri"
        p3.font.size = Pt(10.5)
        p3.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
        p3.space_before = Pt(2)

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & OBJECTIVES
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2, C_LIGHT_BG)
    add_header(s2, "Problem Statement & Core Objectives", "Why unsupervised multi-domain clustering is needed for tourist safety", 2)

    add_card(
        s2, Inches(0.55), Inches(1.25), Inches(5.6), Inches(5.55),
        "Challenges in Conventional Safety Mapping",
        [
            "Static Incident Counts Mislead: Raw crime totals ignore tourist footfall volume (busy hubs appear risky even with low per-capita risk).",
            "Nocturnal Spatio-Temporal Blindspots: Zones safe at noon (beaches, scenic cliffs, nightlife alleys) experience sharp risk spikes between 22:00 and 05:00.",
            "Emergency Response Friction: Remote viewpoints and trails suffer prolonged dispatch delays (up to 24+ min) and poor lighting/CCTV coverage.",
            "Manual Labeling Bottleneck: Supervised classifiers require subjective risk labels that become stale across seasons.",
        ],
        accent_color=C_T4, font_size=13
    )

    objectives = [
        ("Objective 1: Multi-Domain Feature Compilation",
         "Compile geo-fenced movement telemetry (footfall density, dwell time, velocity, entropy), time-of-day dynamics (night & isolation ratios), and incident-infrastructure metrics across 60 zones.",
         C_BLUE),
        ("Objective 2: K-Means++ Risk-Tier Segmentation",
         "Standardize the 13-feature space, select optimal K=4 via Elbow & Silhouette diagnostics, segment with K-Means++, and rank clusters deterministically from Tier 1 (Safe) to Tier 4 (Critical).",
         C_T3),
        ("Objective 3: Historical Validation & Interactive UI",
         "Validate unsupervised clusters against 1,500 historical incident-response records (ARI, NMI, Spearman, Kruskal-Wallis) and deploy an interactive Flask + Leaflet + Chart.js dashboard.",
         C_T1),
    ]
    for idx, (otitle, odesc, ocol) in enumerate(objectives):
        add_card(
            s2, Inches(6.45), Inches(1.25 + idx * 1.9), Inches(6.33), Inches(1.75),
            otitle, [odesc], accent_color=ocol, font_size=12.5
        )

    # =========================================================================
    # SLIDE 3: DATASET & 13 ENGINEERED FEATURES
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3, C_LIGHT_BG)
    add_header(s3, "Dataset Synthesis & Feature Engineering", "Compiling 13 features across movement, temporal, and incident domains (60 zones)", 3)

    # 3 top summary pills
    pills = [
        ("60 Geo-Fenced Zones", "Heritage, Waterfront, Nightlife, Market, Scenic, Transit, Park", C_NAVY),
        ("35,000 GPS Telemetry Pings", "30-day window • Coordinates, speed, dwell time, timestamps", C_BLUE),
        ("1,500 Incident Logs", "12-month history • Severity [1-4], response time, resolution", C_PURPLE),
    ]
    for i, (pt, ps, pc) in enumerate(pills):
        bx = slide_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55 + i * 4.15), Inches(1.2), Inches(3.93), Inches(0.95))
        bx.fill.solid()
        bx.fill.fore_color.rgb = pc
        bx.line.fill.background()
        tf = bx.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = pt
        p1.font.name = "Calibri"
        p1.font.size = Pt(15)
        p1.font.bold = True
        p1.font.color.rgb = C_WHITE
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = ps
        p2.font.name = "Calibri"
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    # 3 Domain Feature Cards
    add_card(
        s3, Inches(0.55), Inches(2.35), Inches(3.93), Inches(3.8),
        "1. Geo-Fenced Movement (4)",
        [
            "Footfall Density: Total GPS pings divided by geo-fence area (pings/km²).",
            "Avg Dwell Time (min): Mean visitor duration inside the zone.",
            "Crowd Velocity (km/h): Mean pedestrian transit speed.",
            "Movement Entropy: Spatial dispersion of GPS coordinates (√(σ_lat² + σ_lon²) × 100).",
        ],
        accent_color=C_T2, font_size=12
    )
    add_card(
        s3, Inches(4.70), Inches(2.35), Inches(3.93), Inches(3.8),
        "2. Time-of-Day Dynamics (3)",
        [
            "Night Movement Ratio: Fraction of visits during 22:00–05:00.",
            "Peak Rush Ratio: Fraction of visits during evening peak (18:00–21:00).",
            "Late-Night Isolation Index: Proportion of night pings occurring between 01:00–04:00.",
        ],
        accent_color=C_T3, font_size=12
    )
    add_card(
        s3, Inches(8.85), Inches(2.35), Inches(3.93), Inches(3.8),
        "3. Incident & Infrastructure (6)",
        [
            "Historical Incident Rate: Incidents per 10,000 annual visitors.",
            "Severe Incident Ratio: Share of Severity ≥ 3 events.",
            "Mean Response Latency (min): Average emergency arrival time.",
            "Police Proximity (km), Lighting Score (1–10), CCTV Coverage (%).",
        ],
        accent_color=C_T4, font_size=12
    )

    # Bottom Unsupervised Integrity Banner
    banner = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(6.32), Inches(12.23), Inches(0.65))
    banner.fill.solid()
    banner.fill.fore_color.rgb = C_T1_BG
    banner.line.color.rgb = C_T1
    btf = banner.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "Strictly Unsupervised Design: Ground-truth incident tiers are saved separately (incident_ground_truth.csv) and stripped from tourist_zones_features.csv before K-Means training."
    bp.font.name = "Calibri"
    bp.font.size = Pt(11.5)
    bp.font.bold = True
    bp.font.color.rgb = RGBColor(0x06, 0x5F, 0x46)

    # =========================================================================
    # SLIDE 4: METHODOLOGY & PIPELINE ARCHITECTURE
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4, C_LIGHT_BG)
    add_header(s4, "Methodology & Unsupervised Pipeline Architecture", "Standardization, K-Means++ optimization, Centroid Risk Sorting, and PCA", 4)

    stages = [
        ("1. Raw Ingestion", "60 zones\n35k GPS pings\n1.5k incidents", C_NAVY),
        ("2. Feature Matrix", "60 × 13 matrix\nMovement, Time,\nInfrastructure", C_BLUE),
        ("3. StandardScaler", "Z-Score scaling\nz = (x − μ) / σ\nEqual weighting", C_T2),
        ("4. K-Means++", "K=4, n_init=30\nMinimize WCSS\nO(log K) seeding", C_T3),
        ("5. Risk Sorting", "Centroid Risk R_k\nOrdered Tiers 1→4\n+ 3D PCA (80.4%)", C_PURPLE),
        ("6. Validation & UI", "ARI, NMI, Spearman\nFlask + Leaflet\nWhat-If Simulator", C_T1),
    ]
    for i, (st, sd, sc) in enumerate(stages):
        left = Inches(0.45 + i * 2.12)
        box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.3), Inches(1.88), Inches(1.55))
        box.fill.solid()
        box.fill.fore_color.rgb = sc
        box.line.fill.background()
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = st
        p1.font.name = "Calibri"
        p1.font.size = Pt(12.5)
        p1.font.bold = True
        p1.font.color.rgb = C_WHITE
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = sd
        p2.font.name = "Calibri"
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = C_LIGHT_TXT
        p2.space_before = Pt(6)

        if i < len(stages) - 1:
            arr = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, left + Inches(1.91), Inches(1.95), Inches(0.18), Inches(0.25))
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_MUTED
            arr.line.fill.background()

    # Mathematical Formulation Cards
    add_card(
        s4, Inches(0.55), Inches(3.15), Inches(5.95), Inches(3.7),
        "K-Means++ Objective & Seeding",
        [
            "WCSS Minimization:  J(C, μ) = Σ_{k=1..4} Σ_{x ∈ C_k} ||x̃ − μ_k||²",
            "K-Means++ Initialization: Selects initial centroids probabilistically proportional to squared distance D(x)² / Σ D(x')² — prevents poor local minima.",
            "Stability: Trained with n_init = 30 restarts and max_iter = 400 until full convergence.",
            "PCA Visualization: Singular Value Decomposition reduces 13D space to 3 components capturing 80.41% total variance (PC1=46.66%, PC2=24.99%, PC3=8.76%).",
        ],
        accent_color=C_BLUE, font_size=12
    )
    add_card(
        s4, Inches(6.80), Inches(3.15), Inches(5.98), Inches(3.7),
        "Unsupervised Centroid Risk Index (R_k)",
        [
            "Raw cluster IDs (0–3) are unordered. We rank unscaled centroids via:",
            "R_k = 2.5·Night + 2.0·Isolation + 1.5·IncRate + 2.0·Severe + 0.8·PoliceDist + 1.0·(Latency/10) − 1.5·(Lighting/10) − 1.5·(CCTV/100)",
            "Ascending sort maps centroids deterministically:",
            "R = 1.028 → Tier 1 (Safe)  |  R = 2.411 → Tier 2 (Moderate)  |  R = 4.146 → Tier 3 (Elevated)  |  R = 8.001 → Tier 4 (Critical).",
        ],
        accent_color=C_PURPLE, font_size=12
    )

    # =========================================================================
    # SLIDE 5: OPTIMAL K SELECTION (NATIVE CHARTS)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5, C_LIGHT_BG)
    add_header(s5, "Hyperparameter Tuning: Optimal K Selection (K = 2 to 8)", "Elbow inflection + minimum Davies-Bouldin Index (0.9831) validate K = 4", 5)

    # Left Chart: Elbow Inertia
    elbow_data = CategoryChartData()
    elbow_data.categories = [f"K={m['k']}" for m in cluster_metrics]
    elbow_data.add_series("Inertia (WCSS)", [m["inertia"] for m in cluster_metrics])

    c1_frame = s5.shapes.add_chart(
        XL_CHART_TYPE.LINE_MARKERS, Inches(0.55), Inches(1.25), Inches(6.0), Inches(4.5), elbow_data
    )
    c1 = c1_frame.chart
    c1.has_title = True
    c1.chart_title.text_frame.text = "Elbow Method: Inertia (WCSS) vs. K"
    c1.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    c1.chart_title.text_frame.paragraphs[0].font.bold = True
    c1.has_legend = False
    s_elbow = c1.series[0]
    s_elbow.format.line.color.rgb = C_BLUE
    s_elbow.format.line.width = Pt(2.75)

    # Right Chart: Davies-Bouldin Index (Lower is better — minimum at K=4)
    dbi_data = CategoryChartData()
    dbi_data.categories = [f"K={m['k']}" for m in cluster_metrics]
    dbi_data.add_series("Davies-Bouldin Index (Lower = Better)", [m["davies_bouldin_index"] for m in cluster_metrics])
    dbi_data.add_series("Silhouette Score (Higher = Better)", [m["silhouette_score"] for m in cluster_metrics])

    c2_frame = s5.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.78), Inches(1.25), Inches(6.0), Inches(4.5), dbi_data
    )
    c2 = c2_frame.chart
    c2.has_title = True
    c2.chart_title.text_frame.text = "Cluster Separation: Davies-Bouldin & Silhouette"
    c2.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    c2.chart_title.text_frame.paragraphs[0].font.bold = True
    c2.has_legend = True
    c2.legend.position = XL_LEGEND_POSITION.BOTTOM
    c2.series[0].format.fill.solid()
    c2.series[0].format.fill.fore_color.rgb = C_T3
    c2.series[1].format.fill.solid()
    c2.series[1].format.fill.fore_color.rgb = C_T1

    # Bottom Insight Banner
    b5 = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.95), Inches(12.23), Inches(0.95))
    b5.fill.solid()
    b5.fill.fore_color.rgb = C_ROW_ALT
    b5.line.color.rgb = C_BLUE
    b5tf = b5.text_frame
    b5tf.word_wrap = True
    b5tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p5 = b5tf.paragraphs[0]
    p5.alignment = PP_ALIGN.CENTER
    p5.text = (
        "Why K = 4?  • Inertia drops sharply from 521.89 (K=2) → 385.49 (K=3) → 321.09 (K=4), then flattens.\n"
        "• Davies-Bouldin Index reaches its global minimum (0.9831) at K=4 with Silhouette = 0.3325, matching 4-tier municipal alert protocols."
    )
    p5.font.name = "Calibri"
    p5.font.size = Pt(11.5)
    p5.font.bold = True
    p5.font.color.rgb = C_NAVY

    # =========================================================================
    # SLIDE 6: SEGMENTED SAFETY-RISK TIER PROFILES
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6, C_LIGHT_BG)
    add_header(s6, "Experimental Results: Segmented Safety-Risk Tiers", "Mean operational profiles of the 4 clusters across 60 geo-fenced zones", 6)

    tb_info = val_report["cluster_tier_breakdown"]
    tier_cards = [
        ("Tier 1: Low Risk (Safe)", tb_info["Tier_1"], C_T1, C_T1_BG, "Heritage squares, covered markets & cruise piers"),
        ("Tier 2: Moderate Risk", tb_info["Tier_2"], C_T2, C_T2_BG, "Daytime promenades, bazaars & central transit"),
        ("Tier 3: Elevated Risk", tb_info["Tier_3"], C_T3, C_T3_BG, "Nightclub corridors & late-night beach lounges"),
        ("Tier 4: Critical Risk", tb_info["Tier_4"], C_T4, C_T4_BG, "Secluded cliff overlooks, sea caves & forest trails"),
    ]
    for i, (tname, td, tcol, tbg, tex) in enumerate(tier_cards):
        add_card(
            s6, Inches(0.55 + i * 3.12), Inches(1.25), Inches(2.92), Inches(2.55),
            f"{tname}\n({td['count']} zones • {td['pct_of_total']}%)",
            [
                f"Footfall: {td['mean_footfall_density']} /km²",
                f"Night Ratio: {td['mean_night_ratio']*100:.1f}%",
                f"Incidents: {td['mean_incident_rate']}/10k",
                f"Response: {td['mean_response_time_min']} min",
                f"Examples: {tex}",
            ],
            accent_color=tcol, bg_color=tbg, font_size=10.5
        )

    # Summary Table
    t6_shape = s6.shapes.add_table(5, 8, Inches(0.55), Inches(4.05), Inches(12.23), Inches(2.85))
    t6 = t6_shape.table
    headers6 = ["Safety-Risk Tier", "Zones", "Share", "Footfall (/km²)", "Night %", "Incident Rate", "Response (min)", "Police (km) / Light"]
    rows6 = [
        headers6,
        ["Tier 1 - Low Risk (Safe)", "6", "10.0%", "1,521.2", "28.5%", "0.099 / 10k", "8.8 min", "0.62 km  |  8.3 / 10"],
        ["Tier 2 - Moderate Risk", "29", "48.3%", "943.6", "23.4%", "0.155 / 10k", "12.3 min", "1.40 km  |  7.7 / 10"],
        ["Tier 3 - Elevated Risk", "9", "15.0%", "1,664.2", "66.9%", "0.173 / 10k", "13.2 min", "1.61 km  |  7.0 / 10"],
        ["Tier 4 - Critical Risk", "16", "26.7%", "188.4", "31.1%", "0.759 / 10k", "24.0 min", "3.82 km  |  4.4 / 10"],
    ]
    for r_i, r_vals in enumerate(rows6):
        for c_i, val in enumerate(r_vals):
            t6.cell(r_i, c_i).text = val
    style_table(t6, [Inches(2.4), Inches(0.8), Inches(0.85), Inches(1.5), Inches(1.0), Inches(1.45), Inches(1.45), Inches(2.78)], font_size=11)

    # =========================================================================
    # SLIDE 7: PCA 2D CLUSTER SPACE (NATIVE SCATTER CHART)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7, C_LIGHT_BG)
    add_header(s7, "PCA Dimensionality Reduction & Risk Archetypes", "3 Principal Components explain 80.41% of total variance across 13 features", 7)

    pca_data = XyChartData()
    tier_meta = [
        (1, "Tier 1: Low Risk (Safe)", C_T1),
        (2, "Tier 2: Moderate Risk", C_T2),
        (3, "Tier 3: Elevated Risk", C_T3),
        (4, "Tier 4: Critical Risk", C_T4),
    ]
    for rank, label, _ in tier_meta:
        ser = pca_data.add_series(label)
        for z in zones:
            if z["risk_tier_rank"] == rank:
                ser.add_data_point(z["pca_x"], z["pca_y"])

    c7_frame = s7.shapes.add_chart(
        XL_CHART_TYPE.XY_SCATTER, Inches(0.55), Inches(1.25), Inches(7.45), Inches(5.65), pca_data
    )
    c7 = c7_frame.chart
    c7.has_title = True
    c7.chart_title.text_frame.text = "PCA 2D Cluster Space (PC1: 46.66% vs. PC2: 24.99%)"
    c7.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    c7.chart_title.text_frame.paragraphs[0].font.bold = True
    c7.has_legend = True
    c7.legend.position = XL_LEGEND_POSITION.BOTTOM
    for idx, (_, _, col) in enumerate(tier_meta):
        ser = c7.series[idx]
        ser.marker.style = 2  # Circle
        ser.marker.size = 8
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = col
        ser.marker.format.line.color.rgb = C_WHITE

    add_card(
        s7, Inches(8.25), Inches(1.25), Inches(4.53), Inches(2.7),
        "PCA Variance Explained (80.41%)",
        [
            "PC1 (46.66%): Infrastructure & incident axis (lighting deficit, police distance, response latency, incident rate).",
            "PC2 (24.99%): Temporal crowd axis (nocturnal movement ratio, dwell time, footfall density).",
            "PC3 (8.76%): Transit velocity & spatial entropy.",
        ],
        accent_color=C_PURPLE, font_size=11.5
    )
    add_card(
        s7, Inches(8.25), Inches(4.15), Inches(4.53), Inches(2.75),
        "Two Distinct Danger Archetypes Found",
        [
            "Tier 3 (Nocturnal Congestion): High footfall (1,664/km²), 66.9% night activity, long dwell (139.7 min) — entertainment hubs.",
            "Tier 4 (Isolated Blindspots): Low footfall (188/km²), 4.4/10 lighting, 3.82 km from police, 24.0 min response — cliffs & trails.",
        ],
        accent_color=C_T4, font_size=11.5
    )

    # =========================================================================
    # SLIDE 8: HISTORICAL INCIDENT VALIDATION
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8, C_LIGHT_BG)
    add_header(s8, "Validation Against Historical Incident-Response Records", "1,500 emergency logs confirm strong alignment and 100% Tier-4 recall", 8)

    ext = val_report["external_validation_metrics"]
    hyp = val_report["statistical_hypothesis_tests"]
    kpis8 = [
        ("Adjusted Rand (ARI)", f"{ext['adjusted_rand_index_ARI']:.4f}", C_BLUE),
        ("Normalized Mutual Info", f"{ext['normalized_mutual_info_NMI']:.4f}", C_T2),
        ("V-Measure Score", f"{ext['v_measure_score']:.4f}", C_PURPLE),
        ("Spearman rs (Incidents)", f"{hyp['spearman_rank_corr_incident_rate']['coefficient']:.4f}***", C_T1),
        ("Spearman rs (Latency)", f"{hyp['spearman_rank_corr_response_time']['coefficient']:.4f}***", C_T4),
    ]
    for i, (kl, kv, kc) in enumerate(kpis8):
        card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55 + i * 2.48), Inches(1.22), Inches(2.3), Inches(1.05))
        card.fill.solid()
        card.fill.fore_color.rgb = C_WHITE
        card.line.color.rgb = kc
        card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = kv
        p1.font.name = "Calibri"
        p1.font.size = Pt(20)
        p1.font.bold = True
        p1.font.color.rgb = kc
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = kl
        p2.font.name = "Calibri"
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = C_MUTED

    # Contingency Matrix Table (Left)
    t8_title = s8.shapes.add_textbox(Inches(0.55), Inches(2.45), Inches(7.2), Inches(0.35))
    t8_p = t8_title.text_frame.paragraphs[0]
    t8_p.text = "Contingency Matrix: K-Means Tiers vs. Empirical Ground Truth"
    t8_p.font.name = "Calibri"
    t8_p.font.size = Pt(13.5)
    t8_p.font.bold = True
    t8_p.font.color.rgb = C_NAVY

    t8_shape = s8.shapes.add_table(len(contingency), len(contingency[0]), Inches(0.55), Inches(2.85), Inches(7.2), Inches(2.9))
    t8 = t8_shape.table
    for r_i, row in enumerate(contingency):
        for c_i, val in enumerate(row):
            t8.cell(r_i, c_i).text = val
    style_table(t8, [Inches(2.2), Inches(1.25), Inches(1.25), Inches(1.25), Inches(1.25)], font_size=10.5)
    # Highlight diagonal cells green
    for d in range(1, 5):
        t8.cell(d, d).fill.solid()
        t8.cell(d, d).fill.fore_color.rgb = C_T1_BG
        t8.cell(d, d).text_frame.paragraphs[0].font.bold = True

    # Hypothesis Testing Card (Right)
    add_card(
        s8, Inches(8.0), Inches(2.45), Inches(4.78), Inches(4.4),
        "Non-Parametric Hypothesis Tests",
        [
            f"Spearman Incident Rate: rs = {hyp['spearman_rank_corr_incident_rate']['coefficient']} (p = {hyp['spearman_rank_corr_incident_rate']['p_value']})",
            f"Spearman Response Latency: rs = {hyp['spearman_rank_corr_response_time']['coefficient']} (p = {hyp['spearman_rank_corr_response_time']['p_value']})",
            f"Kruskal-Wallis (Response Time): H = {hyp['kruskal_wallis_response_time']['h_statistic']} (p = {hyp['kruskal_wallis_response_time']['p_value']})",
            f"Kruskal-Wallis (Incident Rate): H = {hyp['kruskal_wallis_incident_rate']['h_statistic']} (p = {hyp['kruskal_wallis_incident_rate']['p_value']})",
            "Extreme Recall: 100% (11/11) of Critical Ground-Truth hotspots captured in Tier 4 with 0 Low-Risk contamination.",
        ],
        accent_color=C_T1, font_size=11.5
    )

    # Bottom note
    n8 = s8.shapes.add_textbox(Inches(0.55), Inches(5.95), Inches(7.2), Inches(0.85))
    n8tf = n8.text_frame
    n8tf.word_wrap = True
    n8p = n8tf.paragraphs[0]
    n8p.text = "Key Insight: Zero false negatives in Tier 4 and zero high-risk leaks into Tier 1 prove the unsupervised clusters align reliably with empirical emergency reality."
    n8p.font.name = "Calibri"
    n8p.font.size = Pt(11.5)
    n8p.font.bold = True
    n8p.font.color.rgb = C_NAVY

    # =========================================================================
    # SLIDE 9: SOTA ALGORITHMIC BENCHMARK
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9, C_LIGHT_BG)
    add_header(s9, "State-of-the-Art (SOTA) Algorithmic Benchmark", "Head-to-head evaluation on the 60-zone tourist movement dataset (D=13)", 9)

    sota_data = CategoryChartData()
    sota_data.categories = [r["Model / Architecture"].replace(" (Proposed)", "\n(Proposed)").replace(" (Density-Based)", "") for r in sota_results]
    sota_data.add_series("Silhouette Score", [r["Silhouette Score"] for r in sota_results])
    sota_data.add_series("Adjusted Rand Index (ARI)", [r["Adjusted Rand Index (ARI)"] for r in sota_results])
    sota_data.add_series("Normalized Mutual Info (NMI)", [r["Normalized Mutual Info (NMI)"] for r in sota_results])

    c9_frame = s9.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.25), Inches(6.25), Inches(4.5), sota_data
    )
    c9 = c9_frame.chart
    c9.has_title = True
    c9.chart_title.text_frame.text = "Internal & External Validity Comparison"
    c9.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    c9.chart_title.text_frame.paragraphs[0].font.bold = True
    c9.has_legend = True
    c9.legend.position = XL_LEGEND_POSITION.BOTTOM
    c9.series[0].format.fill.solid()
    c9.series[0].format.fill.fore_color.rgb = C_T2
    c9.series[1].format.fill.solid()
    c9.series[1].format.fill.fore_color.rgb = C_BLUE
    c9.series[2].format.fill.solid()
    c9.series[2].format.fill.fore_color.rgb = C_T1

    # Benchmark Table on Right
    t9_shape = s9.shapes.add_table(5, 6, Inches(7.0), Inches(1.25), Inches(5.78), Inches(2.9))
    t9 = t9_shape.table
    rows9 = [["Algorithm", "Sil.", "DBI", "ARI", "NMI", "Time"]]
    for r in sota_results:
        rows9.append([
            r["Model / Architecture"],
            f"{r['Silhouette Score']:.3f}",
            f"{r['Davies-Bouldin']:.3f}",
            f"{r['Adjusted Rand Index (ARI)']:.3f}",
            f"{r['Normalized Mutual Info (NMI)']:.3f}",
            f"{r['Inference Latency (ms)']:.1f}ms",
        ])
    for r_i, r_vals in enumerate(rows9):
        for c_i, val in enumerate(r_vals):
            t9.cell(r_i, c_i).text = val
    style_table(t9, [Inches(2.05), Inches(0.65), Inches(0.65), Inches(0.65), Inches(0.65), Inches(1.13)], font_size=9.5, highlight_row=1)

    add_card(
        s9, Inches(7.0), Inches(4.3), Inches(5.78), Inches(2.55),
        "Why K-Means++ Wins for Tourist Risk Tiering",
        [
            "vs. DBSCAN (ARI 0.059): DBSCAN discards low-footfall cliffs/trails as noise (-1), missing Tier-4 Critical hotspots.",
            "vs. GMM (ARI 0.255): Full covariance estimation overfits in 13D with N=60 zones.",
            "vs. Ward (ARI 0.294): 17× slower (2,364 ms vs 140 ms) and cannot classify new What-If zones without O(N²) refit.",
        ],
        accent_color=C_T1, font_size=11
    )

    # Bottom takeaway
    b9 = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.95), Inches(6.25), Inches(0.9))
    b9.fill.solid()
    b9.fill.fore_color.rgb = C_T1_BG
    b9.line.color.rgb = C_T1
    b9tf = b9.text_frame
    b9tf.word_wrap = True
    b9tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p9 = b9tf.paragraphs[0]
    p9.alignment = PP_ALIGN.CENTER
    p9.text = "K-Means++ delivers top external accuracy (ARI=0.2943, NMI=0.4549) AND instant O(K·D) <1ms inference for real-time simulation."
    p9.font.name = "Calibri"
    p9.font.size = Pt(11)
    p9.font.bold = True
    p9.font.color.rgb = RGBColor(0x06, 0x5F, 0x46)

    # =========================================================================
    # SLIDE 10: INTERACTIVE WEB GIS DASHBOARD & SYSTEM ARCHITECTURE
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10, C_LIGHT_BG)
    add_header(s10, "Interactive Web GIS Dashboard & System Architecture", "Full-stack Flask + Leaflet.js + Chart.js interface on http://127.0.0.1:5000", 10)

    ui_cards = [
        ("1. Geo-Spatial Map (Leaflet.js)", ["60 circular geo-fence perimeters", "Tier filter pills (All, Tier 1–4)", "Interactive Zone Inspector sidebar"], C_T2),
        ("2. Cluster Diagnostics (Chart.js)", ["Elbow Curve & Silhouette Bar Chart", "Multi-Criteria Centroid Radar Chart", "2D PCA Cluster Scatter Plot"], C_BLUE),
        ("3. What-If Risk Simulator", ["8 live sliders (footfall, night %, lighting…)", "Calls POST /api/predict in real time", "Outputs tier, centroid distances & advice"], C_T3),
        ("4. Historical Validation Tab", ["Live ARI, NMI, V-Measure scorecards", "Color-coded Contingency Heatmap", "Spearman & Kruskal-Wallis p-values"], C_T1),
        ("5. Data Explorer & REST API", ["Searchable 60-zone telemetry table", "One-click CSV, JSON & PDF downloads", "Zero runtime sklearn/Cython dependency"], C_PURPLE),
        ("6. Academic Deliverables", ["IEEE Conference Report (PDF)", "SOTA Benchmark Compendium (PDF)", "Automated Unit Tests (test_pipeline.py)"], C_NAVY),
    ]
    for i, (ut, ub, uc) in enumerate(ui_cards):
        col = i % 3
        row = i // 3
        add_card(
            s10, Inches(0.55 + col * 4.15), Inches(1.25 + row * 2.55), Inches(3.93), Inches(2.35),
            ut, ub, accent_color=uc, font_size=11.5
        )

    # Tech stack bar
    ts = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(6.35), Inches(12.23), Inches(0.62))
    ts.fill.solid()
    ts.fill.fore_color.rgb = C_DARK_BG
    ts.line.fill.background()
    tstf = ts.text_frame
    tstf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tsp = tstf.paragraphs[0]
    tsp.alignment = PP_ALIGN.CENTER
    tsp.text = "Tech Stack:  Python 3.12  •  Scikit-Learn  •  Pandas / NumPy / SciPy  •  Flask REST API  •  Leaflet.js  •  Chart.js  •  ReportLab PDF  •  python-pptx"
    tsp.font.name = "Calibri"
    tsp.font.size = Pt(11.5)
    tsp.font.bold = True
    tsp.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    # =========================================================================
    # SLIDE 11: POLICY RECOMMENDATIONS & CONCLUSION
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s11, C_LIGHT_BG)
    add_header(s11, "Tactical Policy Directives & Conclusion", "Translating unsupervised K-Means clusters into municipal tourist safety actions", 11)

    t11_shape = s11.shapes.add_table(5, 4, Inches(0.55), Inches(1.25), Inches(12.23), Inches(2.9))
    t11 = t11_shape.table
    rows11 = [
        ["Risk Tier", "Zones", "Primary Threat Signature", "Recommended Municipal & Police Action"],
        ["Tier 1 — Low Risk (Safe)", "6 (10%)", "Low incidents (0.099/10k), strong lighting & CCTV", "Maintain routine tourist liaison patrols; promote evening family tourism."],
        ["Tier 2 — Moderate Risk", "29 (48.3%)", "Dense daytime crowds & transit congestion", "Deploy mobile info kiosks; periodic evening bicycle patrols."],
        ["Tier 3 — Elevated Risk", "9 (15%)", "66.9% nocturnal footfall & high dwell times", "Expand CCTV coverage; station quick-response units 22:00–05:00."],
        ["Tier 4 — Critical Risk", "16 (26.7%)", "Poor lighting (4.4/10), 24.0 min response, isolated", "Install solar high-mast lights, SOS call pillars & permanent 24/7 police post."],
    ]
    for r_i, r_vals in enumerate(rows11):
        for c_i, val in enumerate(r_vals):
            t11.cell(r_i, c_i).text = val
    style_table(t11, [Inches(2.4), Inches(1.2), Inches(3.8), Inches(4.83)], font_size=11)

    add_card(
        s11, Inches(0.55), Inches(4.35), Inches(7.5), Inches(2.5),
        "Conclusion & Future Scope",
        [
            "Successfully compiled 13 multi-domain features, segmented 60 zones into 4 ordered Safety-Risk Tiers via K-Means++, and validated against 1,500 historical incident logs (ARI=0.2943, rs=0.7666, p<1e-12).",
            "Future Scope: Online Streaming K-Means for seasonal drift, (ε, δ)-differential privacy for GPS pings, and multi-modal weather/CCTV crowd sensing.",
        ],
        accent_color=C_BLUE, font_size=11.5
    )

    # Thank You / Q&A card
    qa = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.3), Inches(4.35), Inches(4.48), Inches(2.5))
    qa.fill.solid()
    qa.fill.fore_color.rgb = C_DARK_BG
    qa.line.color.rgb = C_T1
    qa.line.width = Pt(2)
    qtf = qa.text_frame
    qtf.word_wrap = True
    qtf.vertical_anchor = MSO_ANCHOR.MIDDLE
    qp1 = qtf.paragraphs[0]
    qp1.alignment = PP_ALIGN.CENTER
    qp1.text = "Thank You!\nQuestions & Live Demo"
    qp1.font.name = "Calibri"
    qp1.font.size = Pt(24)
    qp1.font.bold = True
    qp1.font.color.rgb = C_WHITE
    qp2 = qtf.add_paragraph()
    qp2.alignment = PP_ALIGN.CENTER
    qp2.text = "Dashboard: http://127.0.0.1:5000\nReports: IEEE_PROJECT_REPORT.pdf  |  SOTA_DOCUMENT.pdf"
    qp2.font.name = "Calibri"
    qp2.font.size = Pt(10.5)
    qp2.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    qp2.space_before = Pt(10)

    prs.save(output_path)
    print(f"Presentation generated successfully: {output_path}")


if __name__ == "__main__":
    out = os.path.join(BASE_DIR, "INT396_Project_Presentation.pptx")
    build_presentation(out)
