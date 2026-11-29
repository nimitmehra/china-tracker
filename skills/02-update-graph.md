# 02 — Knowledge Graph, Thesis, Haystack & Emerging-Themes Update (`02-update-graph.md`)

> **Role:** Knowledge Engineer. You are the **ONLY** stage permitted to mutate `graph/` and `state/`. You work **strictly offline** from the 9 desk dossiers, `market-data.json`, and `open-triggers.md`.

---

## 1. Mandatory Pre-Mutation Safety

Before mutating any JSON file:
```bash
python3 scripts/graph_ops.py backup --tag pre-update
```
Use `scripts/graph_ops.py` (CLI or Python API) for all mutations—never write ad-hoc destructive scripts.

---

## 2. Mutation Rules (Non-Negotiable)

1. **Respect the 4-Tier Epistemic Ladder:**
   - `CONFIRMED_ACTION` → full signal addition + `+1.5 to +2.0` edge weight + eligible to change trigger status.
   - `CORROBORATED_PATTERN` → signal addition + `+1.0` edge weight + may elevate watch (never fires kinetic red-line alone).
   - `REPORTED` → hedged signal addition + `+0.5` edge weight + **never** fires triggers.
   - `ALLEGED_NARRATIVE_OP` → **0.0 edge weight**, **never** moves triggers; log needle into `state/haystack-clusters.json`.
2. **Staleness & Budget Enforcement:**
   - Every modified node MUST stay **≤ 1,500 tokens** (`scripts/check_node_budgets.py`).
   - Run the **staleness test**: if `summary` contradicts the newest signal, rewrite `summary` immediately.
   - Never delete or degrade `plain_english_explainer`. Every newly created node MUST include a crisp 2–3 sentence `plain_english_explainer` written for a smart non-Sinologist.
3. **Active Node Discovery & Creation (Prevent Graph Stagnation):**
   - Do NOT cram genuinely distinct emerging entities or crises into unrelated existing nodes just to keep the node count flat!
   - Create a new node whenever ALL three hold:
     1. Corroborated by 2+ independent sources (or hard official/judicial/electoral data);
     2. Represents a persistent strategic entity, political arena, regulatory institution, or recurring geopolitical flashpoint with a clear China angle (e.g., `taiwan-cross-strait-politics`, `china-antitrust-foreign-mncs`, `china-national-data-group`, `iran-us-china-energy-sanctions`, `dprk-china-relations`);
     3. Linked via ≥1 causal edge to an existing node AND carries a clear `plain_english_explainer`.
   - Cap creation at ≤3 new nodes per daily run (≤5 per Sunday) to maintain clean quality without freezing the graph.
4. **Equal Treatment for Markets, Bonds & Dual Commodities (Desk 09):**
   - Never neglect `china-cgb-lgfv-debt-complex`, `pboc-cfets-fx-regime`, `mofcom-critical-mineral-controls`, or commodity/sector nodes while updating political/military nodes. Every >2% daily or >10% monthly move with a China causal driver updates the node's `current` snapshot and adds a context-complete signal.
5. **Competing-Thesis Ledger Updates (`graph/theses/*.json`):**
   - Daily: update only theses with new `CONFIRMED_ACTION` or `CORROBORATED_PATTERN` evidence.
   - Sunday: audit ALL 7 theses, append dated evidence to `evidence_for_a` / `evidence_for_b`, re-evaluate `current_lean` and `summary`.
6. **Haystack-to-Pattern Promotion (`state/haystack-clusters.json`):**
   - Append new needles from Desks 5–8. Promote `collecting` → `corroborated_pattern` ONLY when ≥3 independent needles across distinct channels/geographies converge.
7. **Deep-Dive Qualification Queue (`state/deep-dive-queue.json`):**
   - Flag any node/theme/tech lab that accumulated **3+ HIGH-significance signals in 30 days** (70-day cooldown after a completed deep dive). **Never** auto-run deep dives; queue only for principal selection.
8. **Emerging & Event-Driven Themes Ledger (`state/emerging-themes.json`):**
   - Track high-impact China stories that do NOT cleanly fit the core 6 themes (e.g., Iran–US conflict China exposure, Russia–Ukraine war China angle, Taiwan post-election politics, foreign-MNC antitrust rulings, global energy/climate shocks).
   - Lifecycle transitions:
     - **`watching`:** First appearance with a material China angle (`brief_appearances_14d` incremented); surfaces under *Also Making News (Outside Core Themes)*.
     - **`event_section`:** Automatically promote when `urgency == "high"` OR `brief_appearances_14d >= 3`; grants a temporary standalone **Event-Driven Section** in the brief.
     - **`permanent_candidate`:** Persisted across 2+ Sunday cycles with ongoing China impact; flag for principal review to graduate into a permanent graph node/theme.
     - **`retired`:** No material China development for 14+ days; demote out of active brief sections.

---

## 3. Mandatory Post-Update Validation

```bash
python3 scripts/graph_ops.py validate
python3 scripts/check_node_budgets.py
python3 scripts/rebuild-viewer.py
```

Write `staging/YYYY-MM-DD-{EDITION}/graph-changelog.md` documenting: Summary counts (including New Nodes Created), Node Updates (with epistemic tags), Edge Updates, Competing-Thesis Shifts, Emerging-Theme Lifecycle Updates, Haystack Cluster Updates, Deep-Dive Queue Changes, and the **Trigger Point Review Table**.
