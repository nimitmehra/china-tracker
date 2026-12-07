# China-Tracker — Build & Operations Log

## Build Roadmap (Initiated 2026-11-26)

### Phase 1: Scaffold, Configs, Model-Agnostic Skills & Deterministic Python
- [x] Initialize `/Users/nimitmehra/manus/China-Tracker` git repository and directory layout
- [x] Write `ARCHITECTURE.md`, `README.md`, `PLAN.md`, and `config/*.json`
- [x] Write all 8 canonical model-agnostic skills (`skills/*.md`) + thin runner adapters (`runners/claude-code/`, `runners/generic/`)
- [x] Build & test deterministic Python engine (`fetch-sources.py`, `market-data-china.py`, `graph_ops.py`, `check_node_budgets.py`, `compact_packet.py`, `rebuild-viewer.py`, `deliver-brief.py`)

### Phase 2: Verified 2026 Baseline Backfill
- [x] Execute Step-0 live feeds (221 items, 26 feeds OK) & market/bond/commodity snapshot (33/33 assets, 0 errors)
- [x] Run parallel 9-desk verified Nov 2026 baseline research backfill (`research/baseline-2026-11.md`, 64 extracted entities)

### Phase 3: Seed Graph, 7 Competing Theses, Haystack Clusters & Interactive Viewer
- [x] Seed 63 bounded hot-tier nodes (avg ~632 tok, max 1,035 tok; each with `plain_english_explainer`), 64 cross-domain `edges.json`, 7 Competing Theses (`graph/theses/`), 4 Haystack clusters, 4-ring source-bias ledger, and 3 Deep-Dive queue candidates
- [x] Validate with `graph_ops.py validate` + `check_node_budgets.py` (0 errors) and build self-contained `viewer.html` (611 KB)

### Phase 4: Antigravity Runner, First Live Brief & Offline Pareto Eval
- [x] Build `runners/antigravity/agy-china-brief-workflow.py`, `run-china-brief-agy.sh`, and `com.nimitmehra.china-tracker.brief-agy.plist` (07:30 IST default)
- [x] Execute first end-to-end Daily Brief (`briefs/2026-11-26-daily.md`, Red-Team Verified `FLAG`, 42 claims checked, 0 critical, 8.5/10 tone)
- [x] Build & run offline Pareto model bake-off (`evals/2026-11-26-pareto-eval/EVAL_REPORT.md`) under Gemini 4 Neon (Medium) and lock `config/model-routing.json` (CoS=`flash_lite`, Writer=`Neon Medium`, Verifier=`flash`)
- [x] Clean git commit of initialized production repo

---

## Design Decisions Log
- **2026-11-26:** Pure Strategic & Civilization Observatory (zero portfolio/stock-picking lens).
- **2026-11-26:** Split CCP/Elite Politics (Desk 1) from Domestic Economy & Real-Economy Sectors (Desk 2), plus dedicated Quant Desk for China Bonds/FX, Sector X-Rays & Dual Buyer/Supplier Commodities.
- **2026-11-26:** Dedicated China & Wider World Desk (Desk 6) with explicit non-US protection (Japan, SK, ASEAN, APEC, EU, Brazil, Africa, Russia, Iran).
- **2026-11-26:** Guaranteed Daily India–China Pulse (Desks 7 & 8) + mandatory Plain-English Context Rule + 6-Layer Pekingology/OSINT & Haystack-to-Pattern deception tracking.
- **2026-11-26:** Zero-dependency JSON configs (`config/*.json`) so stdlib Python + `yfinance` runs anywhere with zero extra packages.
- **2026-11-26:** Default daily schedule set to 07:30 IST (configurable in `config/model-routing.json` / launchd plist).
- **2026-11-29:** Schedule moved to 14:30 IST daily (post-Shanghai/HK close); upgraded to v3.0 (fixed 61% silent packet truncation, added open-horizon/Taiwan/neighbor/global-flashpoint/Reddit feeds, fixed desk ownership dead-zone, added flexible Event Watches + `state/emerging-themes.json`).
- **2026-11-30 (v3.2):** Split Daily (Mon–Sun 14:30 IST) and separate Weekly (Saturday 19:00 IST, smart Gap-Check + 7-day graph/daily-brief synthesis ranked by strategic consequence, fallback to full 168h 9-desk sweep when <3 Daily Briefs exist).
- **2026-11-30 (v4.0 — Structured Cards):** Replaced free-form markdown generation and 450 lines of prompt patches with a clean 3-stage pipeline: Story Selector & Evidence Slicer (`inherit`, outputting a ~25 KB structured shortlist with explicit `cause_to_effect`) → Structured Card Writer (`inherit`, strict JSON Story Cards) → Deterministic Python Renderer & Linter (`scripts/render_brief.py`, 0 tokens: hard point <=100w cap, core <=32w, zero glue words, clean non-cluttered bolding) → Reasoning Verifier (`inherit`, causal economics + factual/epistemic audit).
- **2026-12-07 (v5.0 — Plain-English 4-Part Story Cards):** Replaced dense 85-word wire bullets with jargon-free 4-part story cards (`The backstory` / `What happened` / `Why it matters` / `What happens next`) for both Daily (tight 1–2 sentences per bullet, 1,600–2,600w) and Weekly (full recap, 3,500–5,500w). Added `what_happens_next` to Selector schema, hard Python lint bans on `"Leaning A/B"` and missing card parts, a strict `>=3` unexplained-jargon `FAIL` gate in the Verifier, and updated `deliver-brief.py` to summarize the new Takeaways & India headlines cleanly.
