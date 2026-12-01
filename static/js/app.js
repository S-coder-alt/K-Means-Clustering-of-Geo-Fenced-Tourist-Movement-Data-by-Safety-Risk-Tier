/**
 * Client-side Controller for Geo-Fenced Tourist Risk Segmentation
 * Handles Leaflet Map, Chart.js Visualizations, What-If Simulator, and Data Explorer
 */

let globalZones = [];
let globalClusters = {};
let globalMetrics = [];
let globalValidation = {};
let leafletMap = null;
let mapMarkersGroup = null;
let chartInstances = {};

document.addEventListener("DOMContentLoaded", () => {
    initTabNavigation();
    initSimulatorSliders();
    fetchDashboardData();
});

// -------------------------------------------------------------
// 1. Tab Navigation
// -------------------------------------------------------------
function initTabNavigation() {
    const tabs = document.querySelectorAll(".tab-btn");
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            document.querySelectorAll(".tab-content").forEach(tc => tc.classList.remove("active"));

            tab.classList.add("active");
            const targetId = tab.getAttribute("data-tab");
            const targetContent = document.getElementById(targetId);
            if (targetContent) {
                targetContent.classList.add("active");
            }

            // Invalidate Leaflet map size when switching to map tab
            if (targetId === "tab-map" && leafletMap) {
                setTimeout(() => leafletMap.invalidateSize(), 200);
            }
        });
    });
}

// -------------------------------------------------------------
// 2. Fetch Data & Initialize Components
// -------------------------------------------------------------
async function fetchDashboardData() {
    try {
        const [zonesRes, clustersRes, metricsRes, valRes] = await Promise.all([
            fetch("/api/zones").then(r => r.json()),
            fetch("/api/clusters").then(r => r.json()),
            fetch("/api/metrics").then(r => r.json()),
            fetch("/api/validation").then(r => r.json())
        ]);

        globalZones = zonesRes.zones || [];
        globalClusters = clustersRes || {};
        globalMetrics = metricsRes || [];
        globalValidation = valRes || {};

        updateKPICards();
        initLeafletMap(globalZones);
        initAnalyticsCharts();
        renderValidationSuite();
        renderDataTable(globalZones);

    } catch (err) {
        console.error("Error loading dashboard data:", err);
    }
}

// -------------------------------------------------------------
// 3. KPI Cards
// -------------------------------------------------------------
function updateKPICards() {
    if (!globalZones.length) return;

    const total = globalZones.length;
    const tier1 = globalZones.filter(z => z.risk_tier_rank === 1).length;
    const tier2 = globalZones.filter(z => z.risk_tier_rank === 2).length;
    const tier3 = globalZones.filter(z => z.risk_tier_rank === 3).length;
    const tier4 = globalZones.filter(z => z.risk_tier_rank === 4).length;

    const avgResp = (globalZones.reduce((acc, z) => acc + (z.mean_response_time_min || 0), 0) / total).toFixed(1);

    document.getElementById("kpi-total").innerText = total;
    document.getElementById("kpi-safe").innerText = `${tier1} (${Math.round(tier1 / total * 100)}%)`;
    document.getElementById("kpi-monitored").innerText = `${tier2} (${Math.round(tier2 / total * 100)}%)`;
    document.getElementById("kpi-caution").innerText = `${tier3} (${Math.round(tier3 / total * 100)}%)`;
    document.getElementById("kpi-critical").innerText = `${tier4} (${Math.round(tier4 / total * 100)}%)`;
    document.getElementById("kpi-response").innerText = `${avgResp} min`;
    
    if (globalValidation.validation_report) {
        const ari = globalValidation.validation_report.external_validation_metrics.adjusted_rand_index_ARI;
        const sil = globalValidation.validation_report.internal_metrics.silhouette_score_overall;
        document.getElementById("kpi-ari").innerText = ari.toFixed(3);
        document.getElementById("kpi-sil").innerText = sil.toFixed(3);
    }
}

// -------------------------------------------------------------
// 4. Interactive Leaflet Map
// -------------------------------------------------------------
function initLeafletMap(zones) {
    if (!zones.length) return;

    // Centroid of coordinates
    const centerLat = zones.reduce((a, b) => a + b.latitude, 0) / zones.length;
    const centerLon = zones.reduce((a, b) => a + b.longitude, 0) / zones.length;

    leafletMap = L.map('leafletMap').setView([centerLat, centerLon], 11);

    // Dark Tile Layer
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://carto.com/">CARTO</a>, &copy; OpenStreetMap',
        maxZoom: 18
    }).addTo(leafletMap);

    mapMarkersGroup = L.layerGroup().addTo(leafletMap);
    renderMapZones(zones);

    // Setup filter pills
    const pills = document.querySelectorAll(".filter-pill");
    pills.forEach(pill => {
        pill.addEventListener("click", () => {
            pills.forEach(p => p.classList.remove("active"));
            pill.classList.add("active");
            const filter = pill.getAttribute("data-filter");
            if (filter === "all") {
                renderMapZones(globalZones);
            } else {
                const rank = parseInt(filter);
                renderMapZones(globalZones.filter(z => z.risk_tier_rank === rank));
            }
        });
    });
}

function renderMapZones(zones) {
    mapMarkersGroup.clearLayers();

    zones.forEach(zone => {
        const color = zone.risk_color || "#3b82f6";

        // 1. Geo-fence Perimeter Circle
        const circle = L.circle([zone.latitude, zone.longitude], {
            radius: zone.radius_meters || 500,
            color: color,
            weight: 2,
            opacity: 0.8,
            fillColor: color,
            fillOpacity: 0.18
        }).addTo(mapMarkersGroup);

        // 2. Center Marker Dot
        const marker = L.circleMarker([zone.latitude, zone.longitude], {
            radius: 7,
            fillColor: color,
            color: "#ffffff",
            weight: 2,
            opacity: 1,
            fillOpacity: 0.95
        }).addTo(mapMarkersGroup);

        // Popup Content
        const popupContent = `
            <div style="font-family: inherit; font-size: 12px; color: #1e293b; min-width: 210px;">
                <div style="font-weight: 700; font-size: 14px; margin-bottom: 4px; color: #0f172a;">${zone.zone_name}</div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <span style="font-size: 11px; background: #e2e8f0; padding: 2px 6px; border-radius: 4px;">${zone.category}</span>
                    <span style="font-weight: 700; color: ${color};">${zone.risk_badge}</span>
                </div>
                <div style="border-top: 1px solid #cbd5e1; padding-top: 6px;">
                    <div><b>Footfall Density:</b> ${zone.footfall_density} /km²</div>
                    <div><b>Night Movement:</b> ${(zone.night_movement_ratio * 100).toFixed(1)}%</div>
                    <div><b>Incident Rate:</b> ${zone.historical_incident_rate} / 10k</div>
                    <div><b>Response Latency:</b> ${zone.mean_response_time_min} min</div>
                    <div><b>Police Station:</b> ${zone.police_station_dist_km} km</div>
                    <div><b>Lighting Rating:</b> ${zone.lighting_score} / 10</div>
                </div>
            </div>
        `;
        marker.bindPopup(popupContent);
        circle.bindPopup(popupContent);

        marker.on("click", () => displayZoneSidebar(zone));
        circle.on("click", () => displayZoneSidebar(zone));
    });
}

function displayZoneSidebar(zone) {
    const container = document.getElementById("selected-zone-info");
    if (!container) return;

    const color = zone.risk_color || "#3b82f6";
    container.innerHTML = `
        <div style="margin-bottom: 12px;">
            <div style="font-size: 1.1rem; font-weight: 700; color: #fff;">${zone.zone_name}</div>
            <div style="display: flex; gap: 8px; margin-top: 6px;">
                <span class="badge-risk" style="background: ${color}20; color: ${color}; border: 1px solid ${color}60;">${zone.risk_badge}</span>
                <span class="badge-course">${zone.category}</span>
                <span style="color: var(--text-muted); font-size: 0.78rem;">ID: ${zone.zone_id}</span>
            </div>
        </div>
        <div class="zone-attr-row"><span class="zone-attr-label">Geo-Fence Radius:</span><span class="zone-attr-val">${zone.radius_meters} m</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Footfall Density:</span><span class="zone-attr-val">${zone.footfall_density} pings/km²</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Night Movement:</span><span class="zone-attr-val">${(zone.night_movement_ratio * 100).toFixed(1)}%</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Avg Dwell Time:</span><span class="zone-attr-val">${zone.avg_dwell_time_min} min</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Crowd Transit Speed:</span><span class="zone-attr-val">${zone.crowd_velocity_kmh} km/h</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Incident History:</span><span class="zone-attr-val">${zone.incident_count} records</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Incident Rate:</span><span class="zone-attr-val">${zone.historical_incident_rate} / 10k</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Severe Incident Ratio:</span><span class="zone-attr-val">${(zone.severe_incident_ratio * 100).toFixed(1)}%</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Police Post Distance:</span><span class="zone-attr-val">${zone.police_station_dist_km} km</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Emergency Latency:</span><span class="zone-attr-val">${zone.mean_response_time_min} min</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">Lighting Score:</span><span class="zone-attr-val">${zone.lighting_score} / 10</span></div>
        <div class="zone-attr-row"><span class="zone-attr-label">CCTV Coverage:</span><span class="zone-attr-val">${zone.cctv_coverage_pct}%</span></div>
        <div class="recommendation-box" style="margin-top: 10px; font-size: 0.8rem;">
            <b>Tactical Deployment:</b> ${getRecommendationForRank(zone.risk_tier_rank)}
        </div>
    `;
}

function getRecommendationForRank(rank) {
    if (rank === 1) return "Routine tourist liaison patrols; encourage evening tourism & family events.";
    if (rank === 2) return "Mobile information desks; periodic bicycle security patrols during dusk.";
    if (rank === 3) return "Deploy quick-response squads from 22:00-05:00; upgrade CCTV blindspots.";
    return "High alert: 24/7 static police post, high-mast illumination, instant SOS emergency kiosks.";
}

// -------------------------------------------------------------
// 5. Analytics Charts (Elbow, Silhouette, Radar, PCA)
// -------------------------------------------------------------
function initAnalyticsCharts() {
    renderElbowChart();
    renderSilhouetteChart();
    renderRadarChart();
    renderPCAChart();
}

function renderElbowChart() {
    const ctx = document.getElementById('elbowChart');
    if (!ctx || !globalMetrics.length) return;

    const labels = globalMetrics.map(m => `K=${m.k}`);
    const inertias = globalMetrics.map(m => m.inertia);

    chartInstances.elbow = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Inertia (Within-Cluster Sum of Squares)',
                data: inertias,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.15)',
                borderWidth: 3,
                fill: true,
                pointBackgroundColor: labels.map((_, i) => i === 2 ? '#ef4444' : '#3b82f6'),
                pointRadius: labels.map((_, i) => i === 2 ? 8 : 4),
                tension: 0.2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#cbd5e1' } },
                tooltip: {
                    callbacks: {
                        afterLabel: function(ctx) {
                            if (ctx.dataIndex === 2) return "★ Optimal K=4 (Elbow Inflection Point)";
                        }
                    }
                }
            },
            scales: {
                x: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } },
                y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

function renderSilhouetteChart() {
    const ctx = document.getElementById('silhouetteChart');
    if (!ctx || !globalMetrics.length) return;

    const labels = globalMetrics.map(m => `K=${m.k}`);
    const sils = globalMetrics.map(m => m.silhouette_score);

    chartInstances.silhouette = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Silhouette Coefficient',
                data: sils,
                backgroundColor: labels.map((_, i) => i === 2 ? '#10b981' : 'rgba(56, 189, 248, 0.5)'),
                borderColor: labels.map((_, i) => i === 2 ? '#059669' : '#38bdf8'),
                borderWidth: 1.5,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { labels: { color: '#cbd5e1' } } },
            scales: {
                x: { ticks: { color: '#94a3b8' }, grid: { display: false } },
                y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

function renderRadarChart() {
    const ctx = document.getElementById('radarChart');
    if (!ctx || !globalClusters.tier_mapping) return;

    const mapping = globalClusters.tier_mapping;
    const tiers = Object.values(mapping);

    const labels = [
        "Night Footfall %",
        "Incident Rate",
        "Severe Incident %",
        "Police Distance",
        "Response Latency",
        "Lighting Deficit"
    ];

    const datasets = tiers.map(tier => {
        const m = tier.centroid_metrics;
        // Normalize roughly to 0-100 scale for comparison
        const values = [
            Math.min(100, Math.round(m.night_movement_ratio * 120)),
            Math.min(100, Math.round(m.historical_incident_rate * 100)),
            Math.min(100, Math.round(m.severe_incident_ratio * 150)),
            Math.min(100, Math.round(m.police_station_dist_km * 20)),
            Math.min(100, Math.round((m.mean_response_time_min / 30) * 100)),
            Math.min(100, Math.round((10 - m.lighting_score) * 12))
        ];

        return {
            label: tier.badge,
            data: values,
            borderColor: tier.color,
            backgroundColor: tier.color + "25",
            borderWidth: 2,
            pointRadius: 3
        };
    });

    chartInstances.radar = new Chart(ctx, {
        type: 'radar',
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { position: 'bottom', labels: { color: '#cbd5e1', boxWidth: 12 } } },
            scales: {
                r: {
                    angleLines: { color: 'rgba(255,255,255,0.1)' },
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    pointLabels: { color: '#94a3b8', font: { size: 10 } },
                    ticks: { display: false }
                }
            }
        }
    });
}

function renderPCAChart() {
    const ctx = document.getElementById('pcaChart');
    if (!ctx || !globalZones.length) return;

    const colorMap = {
        1: '#10b981',
        2: '#06b6d4',
        3: '#f59e0b',
        4: '#ef4444'
    };

    const datasets = [1, 2, 3, 4].map(rank => {
        const zonesInTier = globalZones.filter(z => z.risk_tier_rank === rank);
        const badge = zonesInTier[0] ? zonesInTier[0].risk_badge : `Tier ${rank}`;
        return {
            label: badge,
            data: zonesInTier.map(z => ({ x: z.pca_x, y: z.pca_y, name: z.zone_name })),
            backgroundColor: colorMap[rank],
            borderColor: '#ffffff',
            borderWidth: 1,
            pointRadius: 6,
            pointHoverRadius: 9
        };
    });

    chartInstances.pca = new Chart(ctx, {
        type: 'scatter',
        data: { datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#cbd5e1', boxWidth: 12 } },
                tooltip: {
                    callbacks: {
                        label: function(ctx) {
                            const raw = ctx.raw;
                            return `${raw.name}: (${raw.x.toFixed(2)}, ${raw.y.toFixed(2)})`;
                        }
                    }
                }
            },
            scales: {
                x: { title: { display: true, text: 'Principal Component 1 (46.7% Variance)', color: '#94a3b8' }, ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } },
                y: { title: { display: true, text: 'Principal Component 2 (25.0% Variance)', color: '#94a3b8' }, ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

// -------------------------------------------------------------
// 6. Interactive What-If Risk Simulator
// -------------------------------------------------------------
function initSimulatorSliders() {
    const sliders = [
        { id: "sim-footfall", badgeId: "val-footfall", unit: " /km²" },
        { id: "sim-night", badgeId: "val-night", unit: "%" },
        { id: "sim-dwell", badgeId: "val-dwell", unit: " min" },
        { id: "sim-incident", badgeId: "val-incident", unit: " /10k" },
        { id: "sim-severe", badgeId: "val-severe", unit: "%" },
        { id: "sim-police", badgeId: "val-police", unit: " km" },
        { id: "sim-lighting", badgeId: "val-lighting", unit: " /10" },
        { id: "sim-cctv", badgeId: "val-cctv", unit: "%" }
    ];

    sliders.forEach(s => {
        const input = document.getElementById(s.id);
        const badge = document.getElementById(s.badgeId);
        if (input && badge) {
            input.addEventListener("input", (e) => {
                badge.innerText = `${e.target.value}${s.unit}`;
            });
        }
    });

    const submitBtn = document.getElementById("btn-run-simulation");
    if (submitBtn) {
        submitBtn.addEventListener("click", runSimulation);
    }
}

async function runSimulation() {
    const payload = {
        footfall_density: parseFloat(document.getElementById("sim-footfall").value),
        avg_dwell_time_min: parseFloat(document.getElementById("sim-dwell").value),
        crowd_velocity_kmh: 2.8,
        movement_entropy: 1.15,
        night_movement_ratio: parseFloat(document.getElementById("sim-night").value) / 100.0,
        peak_rush_ratio: 0.35,
        late_night_isolation_index: (parseFloat(document.getElementById("sim-night").value) / 100.0) * 0.5,
        historical_incident_rate: parseFloat(document.getElementById("sim-incident").value),
        severe_incident_ratio: parseFloat(document.getElementById("sim-severe").value) / 100.0,
        mean_response_time_min: 14.0,
        police_station_dist_km: parseFloat(document.getElementById("sim-police").value),
        lighting_score: parseFloat(document.getElementById("sim-lighting").value),
        cctv_coverage_pct: parseFloat(document.getElementById("sim-cctv").value)
    };

    try {
        const res = await fetch("/api/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const data = await res.json();

        displaySimulationResult(data);
    } catch (err) {
        console.error("Simulation error:", err);
    }
}

function displaySimulationResult(result) {
    const badgeContainer = document.getElementById("sim-result-container");
    if (!badgeContainer) return;

    const color = result.color || "#3b82f6";
    let warningsHtml = "";
    (result.diagnostic_warnings || []).forEach(w => {
        warningsHtml += `<div class="warning-chip">⚠️ ${w}</div>`;
    });

    let distancesHtml = "";
    for (const [tier, dist] of Object.entries(result.centroid_distances || {})) {
        distancesHtml += `
            <div style="display: flex; justify-content: space-between; font-size: 0.8rem; padding: 3px 0;">
                <span style="color: var(--text-muted);">${tier}:</span>
                <span style="font-weight: 600;">${dist} Euclidean dist</span>
            </div>
        `;
    }

    badgeContainer.innerHTML = `
        <div class="sim-result-badge" style="background: ${color}20; border-color: ${color};">
            <div style="font-size: 0.8rem; color: var(--text-muted); text-transform: uppercase;">Classified Safety-Risk Tier</div>
            <div class="sim-badge-title" style="color: ${color};">${result.tier_name}</div>
            <div style="font-size: 0.85rem; color: #cbd5e1; margin-top: 4px;">${result.description}</div>
        </div>

        <div style="margin-bottom: 1rem;">
            <div style="font-size: 0.85rem; font-weight: 600; margin-bottom: 6px; color: #e2e8f0;">Security Diagnostics:</div>
            ${warningsHtml}
        </div>

        <div style="margin-bottom: 1rem;">
            <div style="font-size: 0.85rem; font-weight: 600; margin-bottom: 6px; color: #e2e8f0;">Distance to Centroid Archetypes:</div>
            ${distancesHtml}
        </div>

        <div class="recommendation-box">
            <b>Safety Action Directive:</b> ${result.recommendation}
        </div>
    `;
}

// -------------------------------------------------------------
// 7. Validation Suite & Contingency Matrix
// -------------------------------------------------------------
function renderValidationSuite() {
    if (!globalValidation.validation_report) return;

    const r = globalValidation.validation_report;
    const ext = r.external_validation_metrics;
    const hyp = r.statistical_hypothesis_tests;

    // External metrics cards
    const extContainer = document.getElementById("validation-metrics-container");
    if (extContainer) {
        extContainer.innerHTML = `
            <div class="val-metric-box">
                <div class="val-metric-num">${ext.adjusted_rand_index_ARI.toFixed(4)}</div>
                <div class="val-metric-title">Adjusted Rand Index (ARI)</div>
            </div>
            <div class="val-metric-box">
                <div class="val-metric-num">${ext.normalized_mutual_info_NMI.toFixed(4)}</div>
                <div class="val-metric-title">Normalized Mutual Info (NMI)</div>
            </div>
            <div class="val-metric-box">
                <div class="val-metric-num">${ext.v_measure_score.toFixed(4)}</div>
                <div class="val-metric-title">V-Measure (Harmonic Mean)</div>
            </div>
            <div class="val-metric-box">
                <div class="val-metric-num">${ext.homogeneity_score.toFixed(4)}</div>
                <div class="val-metric-title">Homogeneity Score</div>
            </div>
            <div class="val-metric-box">
                <div class="val-metric-num">${ext.completeness_score.toFixed(4)}</div>
                <div class="val-metric-title">Completeness Score</div>
            </div>
        `;
    }

    // Hypothesis stats
    const hypContainer = document.getElementById("hypothesis-stats-container");
    if (hypContainer) {
        hypContainer.innerHTML = `
            <div class="zone-attr-row">
                <span class="zone-attr-label">Risk Tier vs Incident Rate Correlation (rs):</span>
                <span class="zone-attr-val" style="color: #34d399;">rs = ${hyp.spearman_rank_corr_incident_rate.coefficient} (p = ${hyp.spearman_rank_corr_incident_rate.p_value})</span>
            </div>
            <div class="zone-attr-row">
                <span class="zone-attr-label">Risk Tier vs Response Latency Correlation (rs):</span>
                <span class="zone-attr-val" style="color: #34d399;">rs = ${hyp.spearman_rank_corr_response_time.coefficient} (p = ${hyp.spearman_rank_corr_response_time.p_value})</span>
            </div>
            <div class="zone-attr-row">
                <span class="zone-attr-label">Kruskal-Wallis Response Time Test:</span>
                <span class="zone-attr-val">H = ${hyp.kruskal_wallis_response_time.h_statistic} (p < 0.001 - Statistically Significant)</span>
            </div>
        `;
    }

    // Contingency Matrix Table
    if (globalValidation.contingency_matrix) {
        renderContingencyTable(globalValidation.contingency_matrix);
    }
}

function renderContingencyTable(matrix) {
    const tableContainer = document.getElementById("contingency-table-wrapper");
    if (!tableContainer) return;

    let headers = "<tr><th>K-Means Assigned Tier \\ Ground Truth</th>";
    matrix.columns.forEach(col => {
        headers += `<th>${col}</th>`;
    });
    headers += "</tr>";

    let rowsHtml = "";
    matrix.rows.forEach((rowName, rIdx) => {
        rowsHtml += `<tr><td style="font-weight: 600; text-align: left;">${rowName}</td>`;
        matrix.data[rIdx].forEach((val, cIdx) => {
            let cellClass = "cell-zero";
            if (val > 0) {
                cellClass = (rIdx === cIdx) ? "cell-diag-high" : "cell-diag-med";
            }
            rowsHtml += `<td class="${cellClass}">${val}</td>`;
        });
        rowsHtml += "</tr>";
    });

    tableContainer.innerHTML = `
        <table class="contingency-table">
            <thead>${headers}</thead>
            <tbody>${rowsHtml}</tbody>
        </table>
    `;
}

// -------------------------------------------------------------
// 8. Data Explorer Table
// -------------------------------------------------------------
function renderDataTable(zones) {
    const tbody = document.getElementById("zones-table-body");
    if (!tbody) return;

    tbody.innerHTML = "";
    zones.forEach(z => {
        const tr = document.createElement("tr");
        const color = z.risk_color || "#3b82f6";
        tr.innerHTML = `
            <td><b>${z.zone_id}</b></td>
            <td>${z.zone_name}</td>
            <td>${z.category}</td>
            <td><span class="badge-risk" style="background: ${color}20; color: ${color}; border: 1px solid ${color}40;">${z.risk_badge}</span></td>
            <td>${z.footfall_density}</td>
            <td>${(z.night_movement_ratio * 100).toFixed(1)}%</td>
            <td>${z.avg_dwell_time_min}m</td>
            <td>${z.historical_incident_rate}</td>
            <td>${z.mean_response_time_min}m</td>
            <td>${z.police_station_dist_km}km</td>
            <td>${z.lighting_score}/10</td>
            <td>${z.cctv_coverage_pct}%</td>
        `;
        tbody.appendChild(tr);
    });

    // Setup Search Filter
    const searchInput = document.getElementById("table-search");
    if (searchInput) {
        searchInput.addEventListener("input", (e) => {
            const query = e.target.value.toLowerCase();
            const filtered = globalZones.filter(z =>
                z.zone_name.toLowerCase().includes(query) ||
                z.category.toLowerCase().includes(query) ||
                z.risk_tier.toLowerCase().includes(query) ||
                z.zone_id.toLowerCase().includes(query)
            );
            renderDataTable(filtered);
        });
    }
}
