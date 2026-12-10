# China-Tracker

**A Strategic & Civilization Observatory for understanding China deeply—inside out and outside in—built with a persistent knowledge graph, competing-thesis ledgers, plain-English context, and model-agnostic skills.**

Unlike stock trackers or single-event crisis trackers, China-Tracker follows China across **8 parallel intelligence desks + 1 quantitative markets/commodities desk**: CCP elite politics & society, domestic economy & real-economy sectors, AI models & semiconductors, physical hard tech (robotics/EVs/batteries/space), PLA & maritime hard power (including South China Sea coercion & distant-water fishing militia), China & the Wider World (US + protected non-US coverage of Japan, South Korea, ASEAN, APEC, Europe, Brazil, Africa, Russia, Iran), India–China direct friction (guaranteed Daily Pulse), and Pakistan/CPEC, South Asia & shadow influence operations.

This is a personal strategic research tool, not investment advice.

---

## How It Works

1. **Step 0 — Deterministic Pre-Sweep (Python, 0 tokens):** `scripts/fetch-sources.py` pulls structured RSS/official/arXiv/HuggingFace/CDT/neighborhood press feeds; `scripts/market-data-china.py` snapshots China bonds/FX, sector equity barometers, and the Dual Commodity Matrix (China as Buyer vs. China as Supplier + export restrictions).
2. **Step 1 — 8 Parallel Blind Intel Desks + 1 Quant Analyst:** Each desk operates within strict ownership boundaries using the 6-Layer Pekingology/OSINT methodology (intra-system divergence, translated WeChat/CDT censorship bridges, absence clocks, physical OSINT, counterparty mirror deltas, and Haystack needle logging).
3. **Step 1B — Chief-of-Station Reconciliation:** Resolves cross-desk conflicts, extracts mirror-framing deltas, runs the Claim-Falsification check, and compacts context by ~90%.
4. **Step 2 — Graph, Thesis & Haystack Update (`scripts/graph_ops.py`):** Updates bounded hot-tier nodes (≤1,500 tokens each, every node with a `plain_english_explainer`), quarterly-decayed edges, 7 Competing-Thesis Ledgers (`graph/theses/`), Haystack shadow clusters, and the on-demand Deep-Dive Queue.
5. **Step 3 — Economist Brief Composer:** Writes a **4–5 min Daily Brief** (Mon–Sat, with guaranteed India–China Pulse & inline plain-English explainers) or an **8–10 min Sunday Structural Synthesis** (slow-clock sweeps, 7-thesis scorecard, *China Decoded* box, Deep-Dive Queue).
6. **Step 4 — Adversarial Red-Team Verifier:** Audits every claim, number, epistemic tag, date, and unexplained China jargon. Only publishes on `PASS` / `FLAG` (max 2 surgical rewrites on `FAIL`).
7. **Step 5 — Publish:** Validates graph budgets, rebuilds self-contained `viewer.html`, commits/pushes to git, and delivers via Telegram.

---

## Numbers

<!-- AUTO-STATS-START -->
| Metric | Value |
|---|---|
| Last updated | 2026-12-10 |
| Graph nodes | 102 |
| Graph edges | 147 |
| Competing theses | 7 |
| Haystack shadow clusters | 5 |
| Open watches / triggers | 14 |
| Briefs published | 17 |
| Deep dives completed | 0 |
<!-- AUTO-STATS-END -->

---

## Running It

**Model-agnostic skills** live in `skills/`. Routing lives in `config/model-routing.json`.

```bash
# Step 0 pre-sweep (works with ANY runner/model)
python3 scripts/fetch-sources.py --hours 36 --out staging/YYYY-MM-DD/pre-sweep-feeds.md
python3 scripts/market-data-china.py --json --out staging/YYYY-MM-DD/market-data.json

# Graph inspection & validation
python3 scripts/graph_ops.py validate
python3 scripts/graph_ops.py open-triggers
python3 scripts/graph_ops.py search "<phrase>"
python3 scripts/check_node_budgets.py
python3 scripts/rebuild-viewer.py

# Primary runner (Antigravity Pareto workflow)
bash runners/antigravity/run-china-brief-agy.sh
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for full schemas, epistemic rules, and the 6-layer controlled-state OSINT methodology.
