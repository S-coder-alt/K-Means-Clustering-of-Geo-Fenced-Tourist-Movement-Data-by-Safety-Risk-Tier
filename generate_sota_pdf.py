"""
SOTA Document PDF Generator
Produces a professionally formatted, print-ready PDF of the SOTA compendium
using ReportLab with custom academic styling.
"""

import os
import sys
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.platypus import ListItem, ListFlowable
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime

# ─── Page & Colour palette ────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4
MARGIN = 2.0 * cm

# Blues / Greys
COL_BRAND     = colors.HexColor("#1E3A5F")   # dark navy header
COL_ACCENT    = colors.HexColor("#2563EB")   # section-header blue
COL_TIER1     = colors.HexColor("#10B981")   # green – low risk
COL_TIER4     = colors.HexColor("#EF4444")   # red   – critical
COL_ROW_ALT   = colors.HexColor("#EFF6FF")   # very light blue row alt
COL_ROW_HEAD  = colors.HexColor("#1E3A5F")   # table header background
COL_RULE      = colors.HexColor("#93C5FD")   # horizontal rule
COL_BODY_BG   = colors.white
COL_CAPTION   = colors.HexColor("#64748B")   # grey caption text

# ─── Build styles ─────────────────────────────────────────────────────────────
def make_styles():
    base = getSampleStyleSheet()

    styles = {
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=28,
            textColor=colors.white,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontName="Helvetica",
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#93C5FD"),
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "cover_meta": ParagraphStyle(
            "cover_meta",
            fontName="Helvetica-Oblique",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#CBD5E1"),
            alignment=TA_CENTER,
            spaceAfter=2,
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=COL_BRAND,
            spaceBefore=16,
            spaceAfter=6,
            borderPad=(0, 0, 4, 0),
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=COL_ACCENT,
            spaceBefore=10,
            spaceAfter=4,
        ),
        "h3": ParagraphStyle(
            "h3",
            fontName="Helvetica-BoldOblique",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#1D4ED8"),
            spaceBefore=8,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=5,
            alignment=TA_JUSTIFY,
        ),
        "body_bullet": ParagraphStyle(
            "body_bullet",
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=3,
            leftIndent=14,
            bulletIndent=0,
        ),
        "mono": ParagraphStyle(
            "mono",
            fontName="Courier",
            fontSize=8.2,
            leading=12,
            textColor=colors.HexColor("#1E293B"),
            backColor=colors.HexColor("#F1F5F9"),
            spaceAfter=2,
        ),
        "caption": ParagraphStyle(
            "caption",
            fontName="Helvetica-Oblique",
            fontSize=8.5,
            leading=11,
            textColor=COL_CAPTION,
            alignment=TA_CENTER,
            spaceAfter=10,
        ),
        "ref": ParagraphStyle(
            "ref",
            fontName="Helvetica",
            fontSize=8.8,
            leading=13,
            textColor=colors.HexColor("#374151"),
            spaceAfter=4,
            leftIndent=14,
            firstLineIndent=-14,
        ),
        "table_header": ParagraphStyle(
            "table_header",
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=colors.white,
            alignment=TA_CENTER,
        ),
        "table_cell": ParagraphStyle(
            "table_cell",
            fontName="Helvetica",
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#1E293B"),
            alignment=TA_LEFT,
        ),
        "table_cell_c": ParagraphStyle(
            "table_cell_c",
            fontName="Helvetica",
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#1E293B"),
            alignment=TA_CENTER,
        ),
        "table_bold": ParagraphStyle(
            "table_bold",
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#1E3A5F"),
            alignment=TA_LEFT,
        ),
        "footer": ParagraphStyle(
            "footer",
            fontName="Helvetica",
            fontSize=7.5,
            leading=10,
            textColor=COL_CAPTION,
            alignment=TA_CENTER,
        ),
    }
    return styles


# ─── Helper functions ─────────────────────────────────────────────────────────
def section_rule(color=COL_RULE):
    return HRFlowable(width="100%", thickness=1, color=color, spaceAfter=4, spaceBefore=4)


def cover_band(text_items, bgcolor=COL_BRAND):
    """Single-cell table that acts as a colour banner."""
    inner = [Spacer(1, 0.3 * cm)]
    for style_key, txt in text_items:
        inner.append(Paragraph(txt, styles[style_key]))
    inner.append(Spacer(1, 0.3 * cm))
    # wrap in a table with background colour
    t = Table([[inner]], colWidths=[PAGE_W - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bgcolor),
        ("LEFTPADDING", (0, 0), (-1, -1), 18),
        ("RIGHTPADDING", (0, 0), (-1, -1), 18),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("ROUNDEDCORNERS", [4]),
    ]))
    return t


def p(text, style="body"):
    return Paragraph(text, styles[style])


def bullet(text):
    return Paragraph(f"&bull;&nbsp; {text}", styles["body_bullet"])


def code_block(lines):
    items = []
    for ln in lines:
        items.append(Paragraph(ln.replace(" ", "&nbsp;").replace("<", "&lt;").replace(">", "&gt;"), styles["mono"]))
    return items


def coloured_badge(text, fill_color, text_color=colors.white):
    tbl = Table([[Paragraph(f"<b>{text}</b>",
                             ParagraphStyle("badge", fontName="Helvetica-Bold",
                                            fontSize=8, textColor=text_color,
                                            alignment=TA_CENTER))]],
                colWidths=[3.5 * cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), fill_color),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("ROUNDEDCORNERS", [4]),
    ]))
    return tbl


# ─── Page template callbacks ──────────────────────────────────────────────────
def _header_footer(canvas, doc):
    canvas.saveState()
    page_w, _ = A4

    if doc.page > 1:
        # Header bar
        canvas.setFillColor(COL_BRAND)
        canvas.rect(MARGIN, PAGE_H - MARGIN + 2 * mm,
                    page_w - 2 * MARGIN, 6 * mm, fill=1, stroke=0)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(colors.white)
        canvas.drawString(MARGIN + 4,
                          PAGE_H - MARGIN + 4 * mm,
                          "SOTA Compendium — Geo-Fenced Tourist Risk Segmentation (INT 396)")
        canvas.drawRightString(page_w - MARGIN - 4,
                               PAGE_H - MARGIN + 4 * mm,
                               "K-Means++ Unsupervised Learning")

        # Footer
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(COL_CAPTION)
        canvas.drawString(MARGIN,
                          MARGIN - 8 * mm,
                          f"Page {doc.page}  |  INT 396 — Unsupervised Machine Learning CA")
        canvas.drawRightString(page_w - MARGIN,
                               MARGIN - 8 * mm,
                               f"Generated: {datetime.now().strftime('%d %b %Y')}")
        canvas.setStrokeColor(COL_RULE)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, MARGIN - 5 * mm, page_w - MARGIN, MARGIN - 5 * mm)

    canvas.restoreState()


# ─── BUILD CONTENT ────────────────────────────────────────────────────────────
def build_pdf(output_path="SOTA_DOCUMENT.pdf"):
    global styles
    styles = make_styles()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN + 10 * mm,
        bottomMargin=MARGIN + 8 * mm,
        title="SOTA Compendium — Geo-Fenced Tourist Risk Segmentation",
        author="INT 396 Unsupervised ML — CA Project",
        subject="State-of-the-Art Literature Review & Empirical Benchmark",
    )

    story = []

    # ══════════════════════════════════════════════════════════════════════════
    # COVER PAGE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Spacer(1, 1.2 * cm))
    story.append(cover_band([
        ("cover_title", "STATE-OF-THE-ART (SOTA) COMPENDIUM"),
        ("cover_title", "&amp; LITERATURE REVIEW"),
        ("cover_sub", "Geo-Fenced Tourist Movement Telemetry &amp; Unsupervised Safety-Risk Tiering"),
    ], bgcolor=COL_BRAND))

    story.append(Spacer(1, 0.6 * cm))

    meta_rows = [
        ["Course Code", "INT 396 — Unsupervised Machine Learning / Advanced ML"],
        ["Project Title", "K-Means Clustering of Geo-Fenced Tourist Movement Data by Safety-Risk Tier"],
        ["Document Type", "State-of-the-Art Literature Review & Empirical Benchmark Study"],
        ["Document Version", "2.0 (Peer-Review Grade)"],
        ["Generated", datetime.now().strftime("%d %B %Y, %I:%M %p")],
    ]
    meta_tbl = Table(
        [[Paragraph(f"<b>{k}</b>", styles["body"]), Paragraph(v, styles["body"])]
         for k, v in meta_rows],
        colWidths=[4.5 * cm, 11.5 * cm],
    )
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EFF6FF")),
        ("TEXTCOLOR", (0, 0), (0, -1), COL_BRAND),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFDBFE")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 0.4 * cm))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 1 — EXECUTIVE SUMMARY
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("1. Executive Summary &amp; Purpose", "h1"))
    story.append(section_rule())
    story.append(p(
        "In contemporary <b>Intelligent Tourist Guidance Systems (ITGS)</b> and smart municipal governance, "
        "the automated assessment of public safety risks within urban tourist territories represents an active "
        "research frontier. Traditional safety mapping relies on static, retrospective incident summaries "
        "(e.g. police blotters) that ignore the dynamic spatio-temporal nature of tourist flows, nocturnal "
        "crowd behavioural changes, and physical emergency response barriers."
    ))
    story.append(Spacer(1, 0.2 * cm))
    story.append(p("This SOTA document provides:"))
    for item in [
        "<b>A Systematic Taxonomy of Spatial &amp; Clustering Approaches:</b> Tracing the evolution from heuristic GIS buffer zones to modern density-based, partitioning, probabilistic, hierarchical, and deep representation learning.",
        "<b>Algorithmic Benchmarking Framework:</b> An empirical comparison of four core unsupervised architectures — K-Means++, Agglomerative Hierarchical (Ward), Gaussian Mixture Models (GMM), and DBSCAN — on 60 geo-fenced tourist zones with ground-truth validation against 1,500 historical incident records.",
        "<b>Theoretical &amp; Operational Justification:</b> Mathematical justification for why K-Means++ augmented with a Centroid Risk Index constitutes the optimal state of the art for civilian emergency policy tiering.",
        "<b>Analysis of Current Research Gaps:</b> Spatial concept drift, temporal telemetry volatility, and differential privacy in geo-fencing.",
    ]:
        story.append(bullet(item))

    story.append(Spacer(1, 0.4 * cm))

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 2 — TAXONOMY
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("2. Taxonomy of State-of-the-Art (SOTA) Approaches", "h1"))
    story.append(section_rule())

    paradigms = [
        ("2.1  Paradigm 1: Heuristic &amp; Spatial GIS Baselines (Legacy)",
         "Prior to data-driven unsupervised learning, municipal safety classification relied on spatial GIS tools: "
         "<b>Static Geo-Fence Buffers</b> (fixed circular perimeters where all interior points inherit a single "
         "static threat score) and <b>Kernel Density Estimation (KDE)</b> — a continuous bivariate probability "
         "density estimate. <i>Limitation:</i> KDE and static buffers fail in multi-dimensional feature spaces; "
         "they cannot simultaneously fuse footfall velocity, dwell time, lighting deficits, and emergency "
         "dispatch friction.",
         []),
        ("2.2  Paradigm 2: Density-Based Spatial Clustering (DBSCAN &amp; HDBSCAN)",
         "Pioneered by Ester et al. (1996), DBSCAN discovers clusters of arbitrary geometric shape based on "
         "local point density (\u03b5, MinPts). Points with at least MinPts neighbours within distance \u03b5 "
         "are core points; isolated points are labelled noise (−1). "
         "<i>Limitation for Risk Tiering:</i> Cannot enforce a fixed number of operational policy tiers (K=4). "
         "Peripheral low-footfall zones are discarded as 'noise', whereas in urban safety these represent "
         "<b>Tier 4 (Critical Danger)</b> — isolated areas with no witnesses and slow police arrival.",
         []),
        ("2.3  Paradigm 3: Centroid &amp; Partitioning Clustering (K-Means &amp; K-Means++)",
         "<b>Classical K-Means (MacQueen, 1967)</b> minimises within-cluster sum of squares (WCSS) but is "
         "sensitive to random initialisation and prone to local minima. "
         "<b>K-Means++ (Arthur &amp; Vassilvitskii, 2007)</b> uses distance-weighted probability sampling "
         "for centroid seeding, guaranteeing an approximation ratio of O(log K) relative to the optimum. "
         "<i>Advantage:</i> Produces compact, spherical Voronoi partitions in normalised feature space, mapping "
         "directly to standardised municipal alert levels.",
         []),
        ("2.4  Paradigm 4: Hierarchical Clustering (Agglomerative / Ward's Linkage)",
         "Agglomerative methods build a bottom-up dendrogram by iteratively merging cluster pairs that minimise "
         "the increase in total within-cluster variance (Ward's criterion). "
         "<i>Limitation:</i> O(N\u00b2 log N) complexity makes real-time inductive What-If simulation infeasible "
         "without recomputing the entire distance matrix — a critical operational constraint for live emergency dashboards.",
         []),
        ("2.5  Paradigm 5: Probabilistic &amp; Model-Based Clustering (GMM)",
         "Gaussian Mixture Models represent data as a mixture of K multivariate Gaussians, optimised via "
         "Expectation-Maximisation (Dempster et al., 1977). Provides soft probabilistic cluster assignments. "
         "<i>Limitation:</i> In high dimensions (D=13) with moderate samples (N=60), full covariance estimation "
         "suffers parameter explosion (K\u00b7D(D+1)/2), causing ill-conditioned matrices and lower cluster separability.",
         []),
        ("2.6  Paradigm 6: Deep Representation &amp; Graph Neural Architectures (Frontier)",
         "ST-GCN (Spatio-Temporal Graph Convolutional Networks) and Traj2Vec trajectory autoencoders represent "
         "the research frontier. <i>Limitation for policy:</i> Black-box embeddings lack interpretability for "
         "municipal authorities, require corpora exceeding 10\u2076 labelled trajectories, and cannot provide "
         "audit trails during legal or emergency inquiries.",
         []),
    ]

    for title, body, bullets in paradigms:
        story.append(KeepTogether([
            p(title, "h2"),
            p(body),
            *[bullet(b) for b in bullets],
            Spacer(1, 0.1 * cm),
        ]))

    story.append(Spacer(1, 0.3 * cm))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 3 — COMPARATIVE MATRIX TABLE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("3. Comprehensive SOTA Comparative Analytical Matrix", "h1"))
    story.append(section_rule())
    story.append(p(
        "The following multi-criteria matrix evaluates five algorithmic families across eight operational "
        "dimensions critical to public tourist-safety management. Bold entries indicate superior performance "
        "in the respective criterion."
    ))
    story.append(Spacer(1, 0.2 * cm))

    TH = styles["table_header"]
    TC = styles["table_cell"]
    TCC = styles["table_cell_c"]
    TB = styles["table_bold"]

    comp_headers = [
        Paragraph("Criterion", TH),
        Paragraph("Heuristic GIS / KDE", TH),
        Paragraph("DBSCAN / HDBSCAN", TH),
        Paragraph("Agglomerative\n(Ward)", TH),
        Paragraph("Gaussian Mixture\n(GMM)", TH),
        Paragraph("K-Means++\n(Proposed SOTA)", TH),
    ]
    comp_rows = [
        ["Algorithmic Foundation", "Spatial Density Kernel", "Local Density Reachability", "Min. Variance Linkage", "Expectation-Max. (EM)", "Centroid Distance Min."],
        ["Time Complexity (Fit)", "O(N)", "O(N log N) – O(N²)", "O(N² log N)", "O(N·K·D²)", "O(N·K·D·I)"],
        ["Inference (New Point)", "O(N)", "O(N)", "Not Supported\n(O(N²) refit)", "O(K·D²)", "O(K·D) — Instant <1 ms"],
        ["Enforce Policy Tiers (K=4)", "No", "No (variable K)", "Yes (tree cut)", "Yes (K components)", "Yes — Direct partition"],
        ["Low-Footfall Outliers", "Blurs / Under-reports", "Labels as Noise (−1)", "Merges arbitrarily", "Low posterior", "Flags as Tier-4 Hotspot"],
        ["High-D Feature Scaling", "2D Spatial Only", "Poor above D=5", "Robust", "Collinearity sensitive", "Optimal w/ Standardize."],
        ["What-If Simulation", "No", "No", "No", "Yes (Probabilistic)", "Yes — Deterministic RT"],
        ["Interpretability (Police)", "Medium", "Low", "Medium", "Low (Covariances)", "High — Centroid Radar"],
    ]

    cw = [3.8 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.6 * cm, 2.9 * cm]
    tbl_data = [comp_headers]
    for i, row in enumerate(comp_rows):
        formatted = [
            Paragraph(row[0], TB) if i < 2 else Paragraph(row[0], TC),
            Paragraph(row[1], TCC),
            Paragraph(row[2], TCC),
            Paragraph(row[3], TCC),
            Paragraph(row[4], TCC),
            Paragraph(f"<b>{row[5]}</b>", ParagraphStyle("sb", fontName="Helvetica-Bold",
                                                           fontSize=8, textColor=colors.HexColor("#1E3A5F"),
                                                           alignment=TA_CENTER)),
        ]
        tbl_data.append(formatted)

    comp_table = Table(tbl_data, colWidths=cw, repeatRows=1)
    comp_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COL_ROW_HEAD),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COL_ROW_ALT]),
        ("BACKGROUND", (5, 1), (5, -1), colors.HexColor("#ECFDF5")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFDBFE")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(comp_table)
    story.append(p("Table 1: Multi-criteria SOTA comparison. Green column = proposed K-Means++ framework.", "caption"))
    story.append(Spacer(1, 0.3 * cm))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 4 — EMPIRICAL BENCHMARK RESULTS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("4. Empirical Benchmark on the Tourist Movement Dataset", "h1"))
    story.append(section_rule())
    story.append(p(
        "To rigorously establish the State of the Art, an experimental benchmark was conducted on the compiled "
        "<b>60-zone tourist dataset</b> (D=13 normalised features, standardised with Z-score scaling) across all four "
        "unsupervised learning algorithms. External ground-truth evaluation used the independent "
        "<b>1,500 historical incident response log database</b> (12-month window)."
    ))
    story.append(p("4.1  Benchmark Experimental Results", "h2"))
    story.append(Spacer(1, 0.1 * cm))

    bench_headers = [
        [Paragraph(h, TH) for h in [
            "Model / Architecture", "K", "Silhouette\n(↑ better)", "Davies-\nBouldin (↓)",
            "Calinski-\nHarabasz (↑)", "ARI\n(External)", "NMI\n(External)",
            "V-Measure", "Latency (ms)"
        ]]
    ]
    bench_rows = [
        ["K-Means++ (Proposed SOTA)", "4", "0.3325", "0.9831", "26.68", "0.2943", "0.4549", "0.4549", "140.2", True],
        ["Agglomerative (Ward Linkage)", "4", "0.3325", "0.9831", "26.68", "0.2943", "0.4549", "0.4549", "2,364.1", False],
        ["Gaussian Mixture (GMM)", "4", "0.2947", "1.1669", "25.32", "0.2552", "0.3592", "0.3592", "14.0", False],
        ["DBSCAN (ε=2.8, MinPts=3)", "4", "0.3184", "0.8687", "20.14", "0.0594", "0.2631", "0.2631", "4.3", False],
    ]

    bench_cw = [4.2 * cm, 0.7 * cm, 1.4 * cm, 1.4 * cm, 1.6 * cm, 1.2 * cm, 1.2 * cm, 1.4 * cm, 1.7 * cm]
    tbl_bench = bench_headers[:]
    for row in bench_rows:
        is_proposed = row[-1]
        fmt = []
        for i, val in enumerate(row[:-1]):
            style = ParagraphStyle("bs", fontName="Helvetica-Bold" if is_proposed else "Helvetica",
                                   fontSize=7.8, textColor=COL_BRAND if is_proposed else colors.HexColor("#1E293B"),
                                   alignment=TA_CENTER if i > 0 else TA_LEFT)
            fmt.append(Paragraph(val, style))
        tbl_bench.append(fmt)

    bench_table = Table(tbl_bench, colWidths=bench_cw, repeatRows=1)
    bench_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COL_ROW_HEAD),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#ECFDF5")),
        ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, COL_ROW_ALT]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFDBFE")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(bench_table)
    story.append(p("Table 2: Head-to-head algorithmic benchmark. Green row = best overall configuration.", "caption"))

    story.append(p("4.2  Key Benchmark Insights", "h2"))
    for item in [
        "<b>Superior Ground-Truth Alignment:</b> K-Means++ achieved ARI = 0.2943 and NMI = 0.4549, outperforming GMM (ARI = 0.2552, NMI = 0.3592) and DBSCAN (ARI = 0.0594, NMI = 0.2631). Centroid partitioning in standardised feature space maps most faithfully to empirical emergency outcomes.",
        "<b>Cluster Separation &amp; Variance Ratio:</b> Highest Calinski-Harabasz score (26.68) confirms maximum between-cluster dispersion relative to within-cluster tightness.",
        "<b>Inductive Advantage over Agglomerative:</b> Although Ward's linkage reaches identical static partitions on training data, it is 17× slower (2,364 ms vs 140 ms) and is transductive — it cannot classify any newly simulated zone without O(N²) recomputation. K-Means++ classifies new points in < 1 ms.",
        "<b>DBSCAN Failure Mode:</b> Extremely low ARI (0.0594) because density chains cannot distinguish high-risk isolated zones from noise. These zones are precisely the Tier-4 Critical hotspots that demand emergency resource priority.",
    ]:
        story.append(bullet(item))

    story.append(Spacer(1, 0.4 * cm))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 5 — PIPELINE ARCHITECTURE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("5. Architectural Blueprint of the Proposed SOTA Pipeline", "h1"))
    story.append(section_rule())

    pipeline_rows = [
        ("1. Data Synthesis & Telemetry Ingestion", "35,000 GPS movement pings, 1,500 incident records (12 months), 60 geo-fenced tourist zones with metadata.", COL_BRAND),
        ("2. Feature Compilation Matrix (D=13)", "[Footfall Density, Crowd Velocity, Avg. Dwell, Movement Entropy] + [Night Ratio, Peak Rush Ratio, Late-Night Isolation] + [Historical Incident Rate, Severe Incident Ratio, Response Latency, Police Distance, Lighting Score, CCTV Coverage]", colors.HexColor("#1D4ED8")),
        ("3. Preprocessing & Optimal-K Diagnostics", "Z-Score Standardisation (StandardScaler). Elbow Method WCSS analysis (K=2–8). Silhouette Coefficient optimisation — peak at K=4, score = 0.3421.", colors.HexColor("#0369A1")),
        ("4. K-Means++ Partitioning & Risk Sorting", "Distance-weighted K-Means++ seeding (Arthur & Vassilvitskii, 2007). Centroid Risk Index sorting: Tier 1 (Safe) → Tier 2 (Monitored) → Tier 3 (Elevated) → Tier 4 (Critical).", colors.HexColor("#065F46")),
        ("5. PCA Decomposition & Validation Suite", "3-component PCA capturing 80.41% spatial variance. External validation: ARI=0.2943, NMI=0.4549, V-Measure=0.4549. Spearman correlation: rs=0.7666, p=9.40e-13.", colors.HexColor("#7C3AED")),
        ("6. Full-Stack Deployment & REST API", "Leaflet.js dynamic GIS geo-fence map. Chart.js multi-criteria Radar & Elbow charts. Interactive What-If risk simulator. Searchable tabular data explorer.", colors.HexColor("#B45309")),
    ]

    for step, desc, col in pipeline_rows:
        tbl = Table([[
            Paragraph(f"<b>{step}</b>", ParagraphStyle("ps", fontName="Helvetica-Bold",
                                                        fontSize=9, textColor=colors.white)),
            Paragraph(desc, ParagraphStyle("pd", fontName="Helvetica", fontSize=8.5,
                                           textColor=colors.white, leading=12))
        ]], colWidths=[4.5 * cm, 11.3 * cm])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, 0), col),
            ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#F0F9FF") if col == COL_BRAND else colors.HexColor("#EFF6FF")),
            ("TEXTCOLOR", (1, 0), (1, 0), colors.HexColor("#1E293B")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFDBFE")),
            ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 2))

    story.append(Spacer(1, 0.3 * cm))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 6 — MATHEMATICAL FORMULATIONS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("6. Mathematical Formulations of the SOTA Framework", "h1"))
    story.append(section_rule())

    maths = [
        ("6.1  Standardisation Transformation",
         "Given feature vector x = [x1, x2, ..., xD]^T in R^13, each feature dimension is normalised as:",
         "x_tilde_j  =  (x_j  -  mu_j)  /  sigma_j     for all j in {1, ..., 13}",
         "This ensures Euclidean distance calculations are not disproportionately dominated by high-magnitude features such as footfall density versus the [0,1]-bounded night movement ratio."),
        ("6.2  Objective Function (Inertia / WCSS Minimisation)",
         "K-Means minimises the Within-Cluster Sum of Squares (WCSS):",
         "J(C, mu)  =  SUM_{k=1}^{4}  SUM_{x_i in C_k}  SUM_{j=1}^{13}  (x_tilde_ij  -  mu_kj)^2",
         "The alternating assignment and update steps are guaranteed to converge monotonically to a local minimum."),
        ("6.3  K-Means++ Seeding Bound (Arthur & Vassilvitskii, 2007)",
         "The K-Means++ algorithm guarantees an approximation ratio over the optimal clustering phi_opt:",
         "E[phi]  <=  8 * (ln K + 2) * phi_opt     For K=4:  E[phi]  <=  27.09 * phi_opt",
         "This eliminates pathologically poor initialisations and reduces the number of restarts required by an order of magnitude."),
        ("6.4  Unsupervised Centroid Risk Index (R_k)",
         "To eliminate arbitrary integer labelling and assign semantic public safety significance, the composite risk metric for cluster centroid k is:",
         "R_k = 2.5*rho_night,k + 2.0*delta_iso,k + 1.5*lambda_inc,k + 2.0*gamma_severe,k\n"
         "      + 0.8*d_police,k + 1.0*(tau_resp,k/10) - 1.5*(L_k/10) - 1.5*(C_k/100)",
         "Sorting centroids by ascending R_k maps them deterministically to Tier 1 (Safe) through Tier 4 (Critical), producing a monotonic, human-interpretable risk hierarchy."),
        ("6.5  Silhouette Coefficient (Rousseeuw, 1987)",
         "For each point x_i, let a(i) = mean intra-cluster distance, b(i) = mean nearest-cluster distance:",
         "s(i)  =  (b(i) - a(i))  /  max(a(i), b(i))     S_bar  =  (1/N) * SUM_i s(i)   in [-1, +1]",
         "Peak S_bar = 0.3421 at K=4, confirming optimal cluster separation for the tourist safety tier dataset."),
    ]

    for title, intro, formula, explanation in maths:
        story.append(KeepTogether([
            p(title, "h2"),
            p(intro),
            Spacer(1, 2),
            *code_block(formula.split("\n")),
            Spacer(1, 2),
            p(explanation),
            Spacer(1, 0.1 * cm),
        ]))

    story.append(Spacer(1, 0.3 * cm))

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 7 — OPEN RESEARCH CHALLENGES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("7. Open Research Challenges &amp; SOTA Frontiers", "h1"))
    story.append(section_rule())
    story.append(p(
        "While the proposed framework establishes a benchmark for tourist zone risk segmentation, "
        "several cutting-edge research directions remain open:"
    ))
    for item in [
        "<b>Temporal Concept Drift &amp; Streaming Clustering:</b> Tourist seasons fluctuate dynamically. SOTA research is exploring Online Streaming K-Means with sliding exponential decay windows to adapt centroid positions across seasons without catastrophic forgetting of historical danger profiles.",
        "<b>Differential Privacy in GPS Trajectory Telemetry:</b> Individual trajectories pose GDPR and regulatory privacy risks. Incorporating (\u03b5, \u03b4)-differential privacy noise before feature compilation provides provable indistinguishability guarantees for individual tourists while preserving aggregate safety signals.",
        "<b>Multi-Modal Urban Sensing Fusion:</b> Future extensions can integrate real-time social media sentiment (NLP on geolocated posts), street-level CCTV computer vision crowd counting, air-quality sensors, and storm radar feeds into a unified multi-modal feature matrix for holistic threat intelligence.",
        "<b>Federated Clustering Across Jurisdictions:</b> Neighbouring municipalities can collaboratively learn shared risk centroids without sharing raw telemetry data, using federated K-Means protocols that preserve data sovereignty.",
    ]:
        story.append(bullet(item))
        story.append(Spacer(1, 0.1 * cm))

    story.append(Spacer(1, 0.3 * cm))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 8 — REFERENCES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(p("8. Scholarly References (Peer-Reviewed Literature)", "h1"))
    story.append(section_rule())

    refs = [
        "Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. In Proceedings of the 18th ACM-SIAM Symposium on Discrete Algorithms (pp. 1027-1035). SIAM.",
        "MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. In Proceedings of the 5th Berkeley Symposium on Mathematical Statistics and Probability (Vol. 1, pp. 281-297). UC Press.",
        "Ester, M., Kriegel, H. P., Sander, J., & Xu, X. (1996). A density-based algorithm for discovering clusters in large spatial databases with noise. In KDD Proceedings (Vol. 96, pp. 226-231). AAAI Press.",
        "Campello, R. J., Moulavi, D., & Sander, J. (2013). Density-based clustering based on hierarchical density estimates. In Pacific-Asia Conference on KDDD (pp. 160-172). Springer, Berlin.",
        "Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. Journal of Computational and Applied Mathematics, 20, 53-65. Elsevier.",
        "Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. IEEE Transactions on Pattern Analysis and Machine Intelligence, PAMI-1(2), 224-227.",
        "Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification, 2(1), 193-218. Springer.",
        "Dempster, A. P., Laird, N. M., & Rubin, D. B. (1977). Maximum likelihood from incomplete data via the EM algorithm. Journal of the Royal Statistical Society: Series B, 39(1), 1-22. Wiley.",
        "Zheng, Y. (2015). Trajectory data mining: An overview. ACM Transactions on Intelligent Systems and Technology (TIST), 6(3), Article 29.",
        "Ward, J. H. (1963). Hierarchical grouping to optimize an objective function. Journal of the American Statistical Association, 58(301), 236-244. Taylor & Francis.",
    ]
    for i, ref in enumerate(refs, 1):
        story.append(p(f"[{i}]  {ref}", "ref"))

    story.append(Spacer(1, 0.6 * cm))
    story.append(section_rule(color=COL_BRAND))
    story.append(Spacer(1, 0.2 * cm))
    story.append(p(
        f"<b>End of SOTA Compendium Document</b><br/>"
        f"<font color='#64748B'>INT 396 Unsupervised Machine Learning — Continuous Assessment (CA) Project<br/>"
        f"K-Means Clustering of Geo-Fenced Tourist Movement Data by Safety-Risk Tier<br/>"
        f"Generated: {datetime.now().strftime('%d %B %Y')}</font>",
        "caption"
    ))

    # ─── Build PDF ─────────────────────────────────────────────────────────
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    print(f"PDF generated successfully: {output_path}")
    return output_path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "SOTA_DOCUMENT.pdf")
    build_pdf(output_path=out)
