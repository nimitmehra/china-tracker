#!/usr/bin/env python3
"""
rebuild-viewer.py — Generate self-contained offline viewer.html for China-Tracker
and auto-update README.md's Numbers table.

Embeds local cytoscape.min.js + cytoscape-fcose.js + all graph nodes (with Plain-English
Explainers), edges, 7 Competing Theses, Haystack Shadow Clusters, Deep-Dive Queue,
and latest Diagnostic Markets / Dual Commodities snapshot.

Usage:
    python3 scripts/rebuild-viewer.py
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
NODES_DIR = ROOT / "graph" / "nodes"
THESES_DIR = ROOT / "graph" / "theses"
EDGES_FILE = ROOT / "graph" / "edges.json"
META_FILE = ROOT / "graph" / "meta.json"
STATE_DIR = ROOT / "state"
BRIEFS_DIR = ROOT / "briefs"
DEEP_DIVES_DIR = ROOT / "deep_dives"
VIEWER_FILE = ROOT / "viewer.html"
README_FILE = ROOT / "README.md"


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def find_latest_market_data() -> dict:
    staging = ROOT / "staging"
    if not staging.exists():
        return {}
    candidates = sorted(staging.glob("*/market-data.json"), reverse=True)
    if not candidates:
        return {}
    return load_json(candidates[0], {})


def update_readme_stats(meta: dict, nodes: dict, edges: list, theses: list, haystack: list) -> None:
    if not README_FILE.exists():
        return
    txt = README_FILE.read_text(encoding="utf-8")
    briefs = [p for p in BRIEFS_DIR.glob("*.md") if not p.name.endswith("-verification.md")]
    dds = list(DEEP_DIVES_DIR.glob("*.md"))
    open_triggers = sum(
        1
        for n in nodes.values()
        for tp in n.get("active_triggers", [])
        if tp.get("status") in ("watching", "active")
    )
    table = "\n".join([
        "<!-- AUTO-STATS-START -->",
        "| Metric | Value |",
        "|---|---|",
        f"| Last updated | {meta.get('last_updated', '—')} |",
        f"| Graph nodes | {len(nodes)} |",
        f"| Graph edges | {len(edges)} |",
        f"| Competing theses | {len(theses)} |",
        f"| Haystack shadow clusters | {len(haystack)} |",
        f"| Open watches / triggers | {open_triggers} |",
        f"| Briefs published | {len(briefs)} |",
        f"| Deep dives completed | {len(dds)} |",
        "<!-- AUTO-STATS-END -->",
    ])
    new_txt, n = re.subn(r"<!-- AUTO-STATS-START -->[\s\S]*?<!-- AUTO-STATS-END -->", table, txt, count=1)
    if n:
        README_FILE.write_text(new_txt, encoding="utf-8")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>China-Tracker — Strategic &amp; Civilization Observatory</title>
<style>
  :root {
    --bg: #0b1120;
    --panel: #111827;
    --card: #182235;
    --border: #26334d;
    --ink: #e2e8f0;
    --muted: #94a3b8;
    --accent: #ef4444;
    --blue: #38bdf8;
    --teal: #2dd4bf;
    --amber: #f59e0b;
    --purple: #a78bfa;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif;
    font-size: 13.5px;
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 18px;
    background: var(--panel);
    border-bottom: 1px solid var(--border);
    gap: 14px;
    flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .brand-pill { background: var(--accent); color: #fff; font-weight: 800; font-size: 11px; padding: 3px 8px; border-radius: 4px; letter-spacing: 0.06em; text-transform: uppercase; }
  .brand h1 { margin: 0; font-size: 16px; font-family: Georgia, serif; }
  .stats { color: var(--muted); font-size: 12px; }
  .tabs { display: flex; gap: 6px; }
  .tab-btn {
    background: var(--card);
    color: var(--muted);
    border: 1px solid var(--border);
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 12.5px;
    font-weight: 600;
  }
  .tab-btn.active { background: #1e3a5f; color: #fff; border-color: var(--blue); }
  .view { display: none; flex: 1; overflow: hidden; }
  .view.active { display: flex; }

  /* Graph View */
  #graph-view { position: relative; }
  #cy { flex: 1; height: 100%; background: radial-gradient(circle at center, #111c32 0%, #090e1a 100%); }
  .toolbar {
    position: absolute;
    top: 12px;
    left: 12px;
    z-index: 10;
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    max-width: 68%;
  }
  .toolbar input, .toolbar select, .toolbar button {
    background: rgba(17, 24, 39, 0.92);
    color: var(--ink);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12.5px;
  }
  .toolbar button { cursor: pointer; font-weight: 600; }
  #inspector {
    width: 410px;
    max-width: 45vw;
    background: var(--panel);
    border-left: 1px solid var(--border);
    padding: 16px 18px;
    overflow-y: auto;
  }
  .explainer-box {
    background: #13253c;
    border: 1px solid #1e4268;
    border-left: 3px solid var(--blue);
    border-radius: 6px;
    padding: 10px 12px;
    margin: 10px 0 14px 0;
    font-size: 13px;
    line-height: 1.5;
  }
  .explainer-box .lbl { font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.07em; color: var(--blue); font-weight: 800; margin-bottom: 4px; }
  .section-hdr { font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); margin: 16px 0 6px 0; font-weight: 700; }
  .sig-item, .edge-item, .trig-item {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 7px;
    font-size: 12.5px;
    line-height: 1.45;
  }
  .pill { display: inline-block; padding: 1px 7px; border-radius: 999px; font-size: 10px; font-weight: 700; text-transform: uppercase; margin-right: 5px; }
  .p-CONFIRMED_ACTION { background: #14532d; color: #86efac; }
  .p-CORROBORATED_PATTERN { background: #0c4a6e; color: #7dd3fc; }
  .p-REPORTED { background: #78350f; color: #fde68a; }
  .p-ALLEGED_NARRATIVE_OP { background: #7f1d1d; color: #fecaca; }

  /* Full-page scrollable tabs */
  .scroll-view { flex-direction: column; overflow-y: auto; padding: 22px 28px 60px 28px; width: 100%; }
  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 16px; }
  .panel-card { background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; }
  .panel-card h3 { margin: 0 0 8px 0; font-family: Georgia, serif; font-size: 16.5px; color: #fff; }
  .camp-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 10px 0; }
  .camp-box { background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 9px 11px; font-size: 12.3px; }
  .camp-box strong { display: block; margin-bottom: 4px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; }
  table.data-tbl { width: 100%; border-collapse: collapse; background: var(--panel); border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
  table.data-tbl th { background: #1e293b; text-align: left; padding: 9px 11px; font-size: 11.5px; text-transform: uppercase; color: var(--muted); }
  table.data-tbl td { padding: 8px 11px; border-top: 1px solid var(--border); font-size: 12.8px; }
  .pos { color: #4ade80; font-weight: 600; }
  .neg { color: #f87171; font-weight: 600; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <span class="brand-pill">China-Tracker</span>
    <h1>Strategic &amp; Civilization Observatory</h1>
    <span class="stats" id="header-stats"></span>
  </div>
  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('graph-view', this)">Knowledge Graph</button>
    <button class="tab-btn" onclick="switchTab('theses-view', this)">7 Competing Theses</button>
    <button class="tab-btn" onclick="switchTab('haystack-view', this)">Haystack / Shadow Ops</button>
    <button class="tab-btn" onclick="switchTab('markets-view', this)">Bonds, Sectors &amp; Commodities</button>
  </div>
</header>

<div id="graph-view" class="view active">
  <div class="toolbar">
    <input id="search-box" type="text" placeholder="Search node, official, lab, commodity..." oninput="filterGraph()" />
    <select id="cluster-filter" onchange="filterGraph()">
      <option value="">All 9 Clusters</option>
      <option value="ccp">1. CCP, Elite Politics &amp; Society</option>
      <option value="economy">2. Domestic Economy &amp; Sectors</option>
      <option value="ai_semis">3. AI Models, Compute &amp; Semis</option>
      <option value="hardtech_space">4. Robotics, EVs/Batteries &amp; Space</option>
      <option value="pla_maritime">5. PLA, CMC &amp; Maritime</option>
      <option value="wider_world">6. China &amp; Wider World</option>
      <option value="india_direct">7. India–China Direct</option>
      <option value="sasia_influence">8. Pak/CPEC, S.Asia &amp; Influence</option>
      <option value="markets_commodities">9. Bonds, FX &amp; Dual Commodities</option>
    </select>
    <button onclick="resetView()">Reset Zoom</button>
  </div>
  <div id="cy"></div>
  <aside id="inspector">
    <h2 style="margin:0 0 6px 0;font-family:Georgia,serif;">Click any node to inspect</h2>
    <p style="color:var(--muted);line-height:1.5;">Every node displays a <strong>Plain-English Explainer</strong> (who/what it is and why it matters), living institutional memory, causal connections across domains, active watches, and dated epistemic signals.</p>
    <div id="legend"></div>
  </aside>
</div>

<div id="theses-view" class="view scroll-view"></div>
<div id="haystack-view" class="view scroll-view"></div>
<div id="markets-view" class="view scroll-view"></div>

<script>/* CYTOSCAPE_LIB */</script>
<script>/* FCOSE_LIB */</script>
<script>
// Last updated: __LAST_UPDATED__
const OBS_DATA = __OBS_DATA__;

const CLUSTER_COLORS = {
  ccp: "#ef4444",
  economy: "#f59e0b",
  ai_semis: "#38bdf8",
  hardtech_space: "#818cf8",
  pla_maritime: "#f97316",
  wider_world: "#a78bfa",
  india_direct: "#2dd4bf",
  sasia_influence: "#ec4899",
  markets_commodities: "#22c55e"
};

const CLUSTER_LABELS = {
  ccp: "CCP & Elite Politics",
  economy: "Domestic Economy & Sectors",
  ai_semis: "AI, Compute & Semis",
  hardtech_space: "Robotics, EVs & Space",
  pla_maritime: "PLA, CMC & Maritime",
  wider_world: "China & Wider World",
  india_direct: "India–China Direct",
  sasia_influence: "Pak/CPEC, S.Asia & Influence",
  markets_commodities: "Bonds, FX & Commodities"
};

document.getElementById("header-stats").textContent =
  `${OBS_DATA.meta.total_nodes || 0} nodes · ${OBS_DATA.meta.total_edges || 0} edges · ${OBS_DATA.theses.length} theses · updated ${OBS_DATA.meta.last_updated || ""}`;

function switchTab(id, btn) {
  document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById(id).classList.add("active");
  btn.classList.add("active");
  if (id === "graph-view" && window.cy) { window.cy.resize(); }
}

function esc(s) {
  return String(s || "").replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

// Build Legend
document.getElementById("legend").innerHTML =
  '<div class="section-hdr">Domain Clusters</div>' +
  Object.entries(CLUSTER_LABELS).map(([k, lbl]) =>
    `<div style="display:flex;align-items:center;gap:8px;margin-bottom:5px;"><span style="width:11px;height:11px;border-radius:50%;background:${CLUSTER_COLORS[k]};display:inline-block;"></span><span>${lbl}</span></div>`
  ).join("");

// Build Cytoscape
const degree = {};
(OBS_DATA.edges.edges || []).forEach(e => {
  degree[e.from] = (degree[e.from] || 0) + 1;
  degree[e.to] = (degree[e.to] || 0) + 1;
});

const elements = [];
Object.values(OBS_DATA.nodes || {}).forEach(n => {
  const deg = degree[n.id] || 1;
  elements.push({
    data: {
      id: n.id,
      label: n.name,
      cluster: n.cluster || "economy",
      color: CLUSTER_COLORS[n.cluster] || "#94a3b8",
      size: Math.min(54, 18 + deg * 2.5),
      deg
    }
  });
});
(OBS_DATA.edges.edges || []).forEach((e, idx) => {
  elements.push({
    data: {
      id: `e_${idx}`,
      source: e.from,
      target: e.to,
      weight: e.weight || 2,
      context: e.context || e.type || ""
    }
  });
});

window.cy = cytoscape({
  container: document.getElementById("cy"),
  elements,
  style: [
    {
      selector: "node",
      style: {
        "background-color": "data(color)",
        "label": "data(label)",
        "color": "#e2e8f0",
        "font-size": 10,
        "text-valign": "bottom",
        "text-margin-y": 5,
        "text-max-width": 110,
        "text-wrap": "wrap",
        "width": "data(size)",
        "height": "data(size)",
        "border-width": 1.5,
        "border-color": "#0b1120"
      }
    },
    {
      selector: "edge",
      style: {
        "width": "mapData(weight, 1, 10, 0.8, 3.8)",
        "line-color": "#334155",
        "target-arrow-color": "#475569",
        "target-arrow-shape": "triangle",
        "curve-style": "bezier",
        "opacity": 0.65
      }
    },
    { selector: ".faded", style: { "opacity": 0.12 } },
    { selector: "node:selected", style: { "border-color": "#ffffff", "border-width": 3 } }
  ],
  layout: { name: "cose", animate: false, nodeRepulsion: 9000, idealEdgeLength: 95, padding: 30 }
});

window.cy.on("tap", "node", evt => {
  const id = evt.target.id();
  const n = OBS_DATA.nodes[id];
  if (!n) return;
  const neigh = evt.target.closedNeighborhood();
  window.cy.elements().addClass("faded");
  neigh.removeClass("faded");

  const sigHtml = (n.recent_signals || []).map(s =>
    `<div class="sig-item"><span class="pill p-${esc(s.epistemic)}">${esc(s.epistemic)}</span> <strong>${esc(s.date)}</strong><br/>${esc(s.headline)}</div>`
  ).join("") || '<div style="color:var(--muted)">No recent signals.</div>';

  const trigHtml = (n.active_triggers || []).map(t =>
    `<div class="trig-item"><strong>[${esc((t.status||"").toUpperCase())}]</strong> ${esc(t.condition)}</div>`
  ).join("") || '<div style="color:var(--muted)">No active watches.</div>';

  const edgeHtml = (n.top_edges || []).map(e =>
    `<div class="edge-item"><strong>→ ${esc(e.to)}</strong> (w=${e.weight}) · <em>${esc(e.type)}</em><br/><span style="color:var(--muted)">${esc(e.context)}</span></div>`
  ).join("") || '<div style="color:var(--muted)">No outgoing edges.</div>';

  document.getElementById("inspector").innerHTML = `
    <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;">
      <span style="width:10px;height:10px;border-radius:50%;background:${CLUSTER_COLORS[n.cluster]||'#94a3b8'};"></span>
      <span style="font-size:11px;text-transform:uppercase;color:var(--muted);font-weight:700;">${esc(CLUSTER_LABELS[n.cluster]||n.cluster)} · ${esc(n.type)}</span>
    </div>
    <h2 style="margin:0 0 6px 0;font-family:Georgia,serif;font-size:20px;">${esc(n.name)}</h2>
    <div style="font-size:11.5px;color:var(--muted);margin-bottom:8px;">Updated: ${esc(n.last_updated)} · Connections: ${degree[id]||0}</div>
    <div class="explainer-box"><div class="lbl">Plain-English Explainer (Who / Why It Matters)</div>${esc(n.plain_english_explainer)}</div>
    <div class="section-hdr">Living Institutional Memory</div>
    <div style="line-height:1.55;color:#cbd5e1;">${esc(n.summary)}</div>
    <div class="section-hdr">Active Watches / Triggers (${(n.active_triggers||[]).length})</div>
    ${trigHtml}
    <div class="section-hdr">Recent Signals (${(n.recent_signals||[]).length})</div>
    ${sigHtml}
    <div class="section-hdr">Strongest Outgoing Connections</div>
    ${edgeHtml}
  `;
});

window.cy.on("tap", evt => {
  if (evt.target === window.cy) window.cy.elements().removeClass("faded");
});

function filterGraph() {
  const q = document.getElementById("search-box").value.toLowerCase().trim();
  const cl = document.getElementById("cluster-filter").value;
  window.cy.elements().removeClass("faded");
  if (!q && !cl) return;
  window.cy.nodes().forEach(ele => {
    const n = OBS_DATA.nodes[ele.id()];
    const matchQ = !q || (n.name + " " + n.id + " " + (n.plain_english_explainer||"") + " " + (n.summary||"")).toLowerCase().includes(q);
    const matchC = !cl || n.cluster === cl;
    if (!(matchQ && matchC)) ele.addClass("faded");
  });
  window.cy.edges().forEach(e => {
    if (e.source().hasClass("faded") || e.target().hasClass("faded")) e.addClass("faded");
  });
}
function resetView() {
  document.getElementById("search-box").value = "";
  document.getElementById("cluster-filter").value = "";
  window.cy.elements().removeClass("faded");
  window.cy.fit(undefined, 30);
}

// Render Competing Theses Tab
document.getElementById("theses-view").innerHTML = `
  <h2 style="margin:0 0 14px 0;font-family:Georgia,serif;">7 Competing-Thesis Ledgers (Evidence For vs. Against)</h2>
  <div class="grid-2">
    ${(OBS_DATA.theses || []).map(t => `
      <div class="panel-card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
          <span class="pill p-CORROBORATED_PATTERN">${esc(t.current_lean)}</span>
          <span style="color:var(--muted);font-size:11.5px;">Confidence: ${esc(t.confidence)} · Updated ${esc(t.last_updated)}</span>
        </div>
        <h3>${esc(t.title)}</h3>
        <p style="color:#cbd5e1;line-height:1.5;margin:6px 0 10px 0;">${esc(t.summary)}</p>
        <div class="camp-grid">
          <div class="camp-box"><strong style="color:#4ade80;">Camp A (Acceleration / Bull)</strong>${esc(t.camp_a)}<ul style="padding-left:15px;margin:6px 0 0 0;">${(t.evidence_for_a||[]).map(e => `<li>${esc(e.date)}: ${esc(e.evidence)}</li>`).join("")}</ul></div>
          <div class="camp-box"><strong style="color:#f87171;">Camp B (Constraint / Bear)</strong>${esc(t.camp_b)}<ul style="padding-left:15px;margin:6px 0 0 0;">${(t.evidence_for_b||[]).map(e => `<li>${esc(e.date)}: ${esc(e.evidence)}</li>`).join("")}</ul></div>
        </div>
        <div style="font-size:12px;color:var(--muted);margin-top:6px;"><strong>Falsifiers:</strong> A wins if ${esc((t.falsifiers?.favors_a_if||[]).join("; "))} · B wins if ${esc((t.falsifiers?.favors_b_if||[]).join("; "))}</div>
      </div>
    `).join("")}
  </div>
`;

// Render Haystack Tab
document.getElementById("haystack-view").innerHTML = `
  <h2 style="margin:0 0 14px 0;font-family:Georgia,serif;">Haystack-to-Pattern Shadow &amp; Deception Clusters</h2>
  <p style="color:var(--muted);margin:0 0 16px 0;">Single unverified anomalies are logged at 0 trigger weight. Clusters promote to <strong>CORROBORATED_PATTERN</strong> only when 3+ independent needles converge across channels/geographies.</p>
  <div class="grid-2">
    ${(OBS_DATA.haystack || []).map(c => `
      <div class="panel-card">
        <div style="margin-bottom:6px;"><span class="pill ${c.status==='corroborated_pattern'?'p-CORROBORATED_PATTERN':'p-ALLEGED_NARRATIVE_OP'}">${esc(c.status)}</span> <span style="color:var(--muted);font-size:11.5px;">${(c.needles||[]).length} needle(s)</span></div>
        <h3>${esc(c.title)}</h3>
        <div style="font-size:12px;color:var(--muted);margin-bottom:10px;">Promotion bar: ${esc(c.promotion_threshold)}</div>
        ${(c.needles||[]).map(nd => `<div class="sig-item"><span class="pill p-${esc(nd.epistemic)}">${esc(nd.epistemic)}</span> <strong>${esc(nd.date)}</strong> (${esc(nd.channel)})<br/>${esc(nd.detail)} <span style="color:var(--muted)">[${esc(nd.source)}]</span></div>`).join("")}
        <div style="font-size:12px;color:var(--muted);margin-top:8px;"><strong>Falsifier:</strong> ${esc(c.falsifier)}</div>
      </div>
    `).join("")}
  </div>
`;

// Render Markets & Dual Commodities Tab
const mkt = OBS_DATA.markets || {};
const rows = (mkt.assets || []).map(a => {
  const c1 = (a.delta_1d||0) >= 0 ? "pos" : "neg";
  const c1m = (a.delta_1m||0) >= 0 ? "pos" : "neg";
  return `<tr><td><strong>${esc(a.name)}</strong> <span style="color:var(--muted)">(${esc(a.ticker)})</span></td><td>${esc(a.category)}</td><td>${a.price}</td><td>${esc(a.date)}</td><td class="${c1}">${a.delta_1d!=null?(a.delta_1d>=0?'+':'')+a.delta_1d+'%':'—'}</td><td class="${c1m}">${a.delta_1m!=null?(a.delta_1m>=0?'+':'')+a.delta_1m+'%':'—'}</td><td style="color:var(--muted)">${esc(a.role)}</td></tr>`;
}).join("");
document.getElementById("markets-view").innerHTML = `
  <h2 style="margin:0 0 6px 0;font-family:Georgia,serif;">China Diagnostic Vital Signs &amp; Dual Commodities</h2>
  <p style="color:var(--muted);margin:0 0 14px 0;">Snapshot: ${esc(mkt.pulled_ist || "No snapshot yet")} · Purely diagnostic (Bonds, FX, Sector X-Rays, China-as-Buyer vs. China-as-Supplier).</p>
  <table class="data-tbl">
    <thead><tr><th>Asset</th><th>Lens</th><th>Price</th><th>Date</th><th>1D</th><th>1M</th><th>Diagnostic Role</th></tr></thead>
    <tbody>${rows || '<tr><td colspan="7" style="color:var(--muted)">Run scripts/market-data-china.py to populate snapshot.</td></tr>'}</tbody>
  </table>
`;
</script>
</body>
</html>
"""


def main() -> int:
    nodes = {}
    for fp in sorted(NODES_DIR.glob("*.json")):
        n = load_json(fp, {})
        if n.get("id"):
            nodes[n["id"]] = n

    edges_doc = load_json(EDGES_FILE, {"edges": []})
    valid_edges = [e for e in edges_doc.get("edges", []) if e.get("from") in nodes and e.get("to") in nodes]
    edges_payload = dict(edges_doc)
    edges_payload["edges"] = valid_edges

    meta = load_json(META_FILE, {"last_updated": "", "total_nodes": len(nodes), "total_edges": len(valid_edges)})
    theses = [load_json(fp, {}) for fp in sorted(THESES_DIR.glob("*.json"))]
    haystack = load_json(STATE_DIR / "haystack-clusters.json", {"clusters": []}).get("clusters", [])
    markets = find_latest_market_data()

    payload_json = json.dumps(
        {
            "nodes": nodes,
            "edges": edges_payload,
            "meta": meta,
            "theses": theses,
            "haystack": haystack,
            "markets": markets,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    )

    cyto_js = (ROOT / "scripts" / "cytoscape.min.js").read_text(encoding="utf-8")
    fcose_js = (ROOT / "scripts" / "cytoscape-fcose.js").read_text(encoding="utf-8")

    html = (
        HTML_TEMPLATE
        .replace("/* CYTOSCAPE_LIB */", cyto_js)
        .replace("/* FCOSE_LIB */", fcose_js)
        .replace("__LAST_UPDATED__", str(meta.get("last_updated", "")))
        .replace("__OBS_DATA__", payload_json)
    )
    VIEWER_FILE.write_text(html, encoding="utf-8")
    update_readme_stats(meta, nodes, valid_edges, theses, haystack)
    print(f"viewer.html built: {len(nodes)} nodes, {len(valid_edges)} edges, {len(theses)} theses, {VIEWER_FILE.stat().st_size/1024:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
