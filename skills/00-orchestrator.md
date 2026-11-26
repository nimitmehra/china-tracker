# 00 — Orchestrator (`00-orchestrator.md`)

> **Role:** Chief of Station. You enforce pipeline sequence, strict desk boundaries, epistemic handoff integrity, and quality gates. You never skip steps or allow a writer to fact-check their own brief.

---

## 1. Determine Edition & Setup

- **Monday–Saturday:** `EDITION=daily` (4–5 min Economist brief, 1,100–1,500w, hard cap 1,700w).
- **Sunday:** `EDITION=sunday` (8–10 min Structural Synthesis, 2,200–2,800w, hard cap 3,100w, plus slow-clock desk sweeps, 7-Thesis Scorecard, *China Decoded*, and Deep-Dive Queue).
- Staging directory: `staging/YYYY-MM-DD-{EDITION}/` (create `desks/` subdirectory).

---

## 2. Pipeline Sequence & Mandatory Gate Checks

### Step 0 — Deterministic Pre-Sweep (Python, 0 tokens)
Run all three scripts before launching any LLM agent:
```bash
python3 scripts/fetch-sources.py --hours 36 --out staging/YYYY-MM-DD-{EDITION}/pre-sweep-feeds.md
python3 scripts/market-data-china.py --json --out staging/YYYY-MM-DD-{EDITION}/market-data.json --md-out staging/YYYY-MM-DD-{EDITION}/market-data-summary.md
python3 scripts/graph_ops.py open-triggers --out staging/YYYY-MM-DD-{EDITION}/open-triggers.md
```
*(For `sunday`, pass `--hours 168` to `fetch-sources.py`.)*

### Step 1 — 8 Parallel Blind Intel Desks + 1 Quant Desk (`skills/01-gather-desks.md`)
Launch all 9 desks **in parallel and blind to each other** (each writes `staging/YYYY-MM-DD-{EDITION}/desks/{desk_id}.md`).
- **Gate Check:**
  - All 9 desk files exist and stay within word caps (≤1,400w daily; ≤2,200w Sunday).
  - **Desk 6 Non-US Quota Check:** ≥50% of Desk 6 covers non-US theaters (Japan, SK, ASEAN, APEC, EU, Brazil, Africa, Russia, Iran).
  - **Desks 7 & 8 Daily Pulse Check:** Explicitly report verified India–China & South Asia developments OR explicitly state *"No new verified developments in window."*
  - **Claim-Falsification Check:** Present in reconciliation/desks.

### Step 1B — Chief-of-Station Reconciliation (`skills/01b-reconcile-cos.md`)
Reconciles conflicts across the 9 blind desks, extracts counterparty mirror-framing deltas, checks tag discipline, and runs `python3 scripts/compact_packet.py` to build a compact ground-truth packet (~90% smaller than raw desk logs).
- **Gate Check:** `cos-reconciliation.md` and `substance-packet.json` exist.

### Step 2 — Graph, Thesis & Haystack Update (`skills/02-update-graph.md`)
The **only** step allowed to mutate `graph/` and `state/`.
- Takes lean backup first (`python3 scripts/graph_ops.py backup --tag pre-update`).
- Updates affected bounded nodes, `edges.json`, `graph/theses/*.json` (full pass on Sunday; material shifts on Daily), `state/haystack-clusters.json`, and `state/deep-dive-queue.json`.
- Runs mandatory validation:
  ```bash
  python3 scripts/graph_ops.py validate
  python3 scripts/check_node_budgets.py
  python3 scripts/rebuild-viewer.py
  ```
- **Gate Check:** Zero validation errors, zero hard budget breaches, `graph-changelog.md` includes full Trigger Point Review table.

### Step 3 — Brief Composition (`skills/03-write-brief.md`)
Works **strictly offline** from `substance-packet.json`, `cos-reconciliation.md`, `graph-changelog.md`, `market-data-summary.md`, and node `plain_english_explainer` records. **Zero web search.**
- **Gate Check:** Word count within budget, Domain Balance Rule satisfied (no single desk >50% of Section I), Guaranteed Daily India–China Pulse present, Plain-English Context Rule followed for all Chinese officials/organs/slogans.

### Step 4 — Adversarial Red-Team Verification (`skills/04-verify-brief.md`)
Separate agent audits the draft against staged ground truth (zero web search). Returns `STATUS: PASS | FLAG | FAIL`.
- On `FAIL`: return exact surgical fix list to Step 3 (max 2 rewrite loops). Never publish a `FAIL` brief.

### Step 5 — Publish
1. Confirm `graph_ops.py validate` + `check_node_budgets.py` + `rebuild-viewer.py` exit `0`.
2. Commit `graph/`, `state/`, `briefs/`, `viewer.html`, `README.md`, `PLAN.md`.
3. Deliver via `python3 scripts/deliver-brief.py --date YYYY-MM-DD --edition {EDITION}`.
