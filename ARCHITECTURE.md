# China-Tracker — System Architecture (v2.0)

> **What this is:** Definitive engineering and editorial reference for any human or AI model running or extending `China-Tracker`.
> **Archetype:** Strategic & Civilization Observatory — pure understanding of China on its own terms (CCP elite politics, real economy & sectors, all four layers of frontier deep tech, China bonds/sectors & dual buyer/supplier commodities, PLA & maritime hard power, China & the Wider World, and India/South Asia theater), with zero stock-picking framing and built-in plain-English context for non-Sinologists.
> **Design Lineage:** Inherits bounded hot-tier graph discipline, two-pass adversarial verification, source-tone divergence, and Economist World-in-Brief v2 prose from `hive-mind`; falsifiable multi-hop chains and source-bias ledger from `Global-Macro`; on-demand deep-dive queue from `NSE-Tracker` / `US-Stock-Tracker`.
> **Independence:** Completely standalone repo (`/Users/nimitmehra/manus/China-Tracker`). Reads nothing from other trackers so biases never cross-contaminate.

---

## 1. Non-Negotiable Design Principles

1. **Holistic China first, never tunnel-visioned.** China is tracked simultaneously across 8 intelligence desks + 1 quantitative markets/commodities desk. India & South Asia is a guaranteed daily pulse and first-class theater, never the distorting filter that crowds out China's domestic economy, frontier tech, or wider world footprint.
2. **Multi-clock rhythm (Daily + Sunday Synthesis).**
   - **Mon–Sat Daily Brief:** **4–5 min read (1,100–1,500 words, hard cap 1,700)**. Surfaces only what genuinely moved in the last 24–36 hours, plus a guaranteed compact India–China Pulse and China Vital Signs/Dual Commodities table. Quiet desks absorb silently into the graph.
   - **Sunday Structural Synthesis:** **8–10 min read (2,200–2,800 words, hard cap 3,100)**. Runs slow-clock sweeps (internal Chinese journals, translated WeChat/CDT censorship directives, neighborhood & Global South local press, CPEC & distant-water fishing patterns), updates all **7 Competing-Thesis Scorecards**, includes a **China Decoded** explainer, and surfaces the **Deep-Dive Queue**.
3. **Model-agnostic by construction.** All intelligence logic lives in plain-English, tool-neutral Markdown (`skills/*.md`), deterministic Python (`scripts/*.py`), and plain JSON (`graph/*.json`, `config/*.json`). Thin runner adapters (`runners/antigravity/`, `runners/claude-code/`, `runners/generic/`) execute against `config/model-routing.json`—swapping models or harnesses tomorrow requires zero rewrites of the intelligence layer.
4. **Empirical Pareto routing.** Every pipeline stage's model tier is backed by an offline evaluation harness (`evals/`) benchmarking accuracy, Economist craft, plain-English grounding, and planted-bug recall—never burning flagship quota where lighter models score 100%.
5. **"Explain It To Me" plain-English grounding.** Never drop unexplained Chinese officials, Party organs (CMC, CCDI, NDRC, UFWD), factions, or policy slogans (LGFV, "dual circulation"). Every graph node carries a permanent `plain_english_explainer` field, and the Brief Writer + Red-Team Verifier enforce inline *Who / Why It Matters / Downstream Ripple* context.
6. **6-Layer Controlled-State OSINT & Haystack Deception Engine.** Reads Beijing through intra-system media divergence, translated WeChat/CDT censorship monitors, absence & data-blackout clocks, physical OSINT triangulation, counterparty mirror-framing deltas, and a Haystack-to-Pattern deception cluster tracker (`ALLEGED` → `CORROBORATED PATTERN`).
7. **$0 paid data.** Free market/bond/commodity data (`yfinance`, FRED, official feeds) + live web search + open-syndication body-first verification.

---

## 2. The 8+1 Desk Architecture (Strict Ownership, Zero Overlap)

Every topic has **one owner**; other desks pass a 1-line pointer instead of duplicating searches.

| Desk ID | Owner | Daily Scope (Mon–Sat, ≤1,400w) | Sunday Deep Pass (Slow Clock) |
|---|---|---|---|
| `01-ccp-politics-society` | **CCP, Elite Politics & Social Contract** | Xi's inner circle, Politburo, CCDI purges/absences, Party directives, CDT censorship alerts, social incidents | *Qiushi / Study Times*, translated WeChat/academic debates (Pekingnology, Ginger River, CDT), demographics & social contract |
| `02-domestic-economy-sectors` | **Domestic Economy & Real-Economy Sectors** | NBS/PBOC/MoF policy, property & LGFVs, manufacturing overcapacity, consumption/deflation, real sectors (autos, solar, steel, chemicals, banking, internet platforms, pharma) | Provincial fiscal health, sector profit/capacity cycles, foreign MNC China earnings read-throughs |
| `03-ai-compute-semis` | **AI Models, Compute & Semiconductors** | DeepSeek, Qwen, Kimi/Moonshot, ByteDance/Seed, Zhipu, MiniMax (weights, pricing, benchmarks, enterprise adoption vs. AI bubble); Huawei Ascend, SMIC, DUV/EUV, HBM, data-center power, Nvidia/ASML spillover | Practitioner cross-lab comparison, AI-bubble unit economics, domestic compute self-sufficiency |
| `04-hardtech-robotics-space` | **Physical Hard Tech, Robotics, EVs & Space** | Humanoid & industrial robotics (aging workforce), autonomous driving, EVs & next-gen batteries (BYD/CATL/solid-state), drones, commercial & military space (constellations, lunar, Pakistan links), quantum, biotech | Demographic-automation flywheel, hidden champions under the radar from India, dual-use space trajectory |
| `05-pla-cmc-maritime` | **PLA, CMC & Maritime Hard Power** | PLA modernization, CMC purges & *PLA Daily* tells, nuclear/missile, PLAN in IOR/Pacific, Taiwan Strait, **South China Sea bullying**, East China Sea, **distant-water fishing fleets & maritime militia** | Capability trajectory, civil-military trust, distant-water fishing & maritime militia disputes |
| `06-china-wider-world` | **China & The Wider World** *(Non-US Quota Protected)* | **US–China** (tariffs, diplomacy, sanctions) **PLUS protected non-US lane:** **Japan, South Korea, ASEAN, APEC, Europe** (EU EV/trade/de-risking, member splits), **Brazil/LatAm, Africa**, China's backing of **Russia & Iran** (Beijing lens), third-country Chinese proxies/transshipment | Full regional sweep across Japan, SK, ASEAN, APEC, EU, Brazil/LatAm, Africa, Russia/Iran & proxy transshipment |
| `07-india-china-direct` | **India–China Direct & Supply Friction** *(Daily Pulse)* | LAC/border posture & infra, PLAN in IOR, India–China trade deficit, customs/visa/shipment/equipment delays hitting Indian companies (APIs, electronics, solar, rare earths, machinery), MEA/MFA diplomacy | Structural Indian supply-chain dependency mapping, slow-burn friction, how Chinese internal media frames India |
| `08-pakistan-sasia-influence` | **Pakistan/CPEC, South Asia & Shadow Influence** | Pakistan weapons/space/debt propping, **CPEC reality check**, encirclement & shadow strategy in **Bangladesh, Nepal, Sri Lanka, Myanmar, Maldives**; alleged anti-India/TikTok/Global South ops (Africa, Brazil, Singapore, US) | Local press sweep (*Daily Star, Kathmandu Post, Dawn, Business Recorder, Daily Mirror, Irrawaddy, Straits Times*) + Haystack pattern review |
| `09-quant-markets-commodities` | **Quant Desk: Bonds, Sector X-Rays & Dual Commodities** | Runs `market-data-china.py`: China 10Y/30Y CGBs, CNY/CNH fixing gap, CSI 300 / HSTECH / STAR 50 & sector bellwethers (Alibaba, Tencent, BYD, CATL, SMIC, Moutai, Vanke/banks); **Buyer** vs. **Supplier/Restricted** commodities + causal WHY | Bond-curve deflation trends, overcapacity dumping price impacts, raw-material chokepoint shifts |

---

## 3. Data Schemas

### A. Bounded Hot-Tier Node Schema (`graph/nodes/{id}.json`, hard cap ≤ 1,500 tokens)
```json
{
  "id": "pla-cmc",
  "name": "PLA & Central Military Commission (CMC)",
  "type": "institution | tech_lab | company_champion | capability | macro_pillar | commodity_chokepoint | country | corridor_zone | influence_vector | person",
  "cluster": "ccp | economy | ai_semis | hardtech_space | pla_maritime | wider_world | india_direct | sasia_influence | markets_commodities",
  "created": "2026-11-26",
  "last_updated": "2026-11-26",
  "plain_english_explainer": "2-3 evergreen sentences explaining who/what this entity is, where it sits in China's power or economic map, and why movements here ripple outward.",
  "summary": "Living institutional memory (~250-450 words max). Always kept consistent with latest signals.",
  "current": {
    "status": "Concise live state snapshot",
    "key_metrics": {}
  },
  "active_triggers": [
    {
      "id": "cmc-purge-vc",
      "condition": "Concrete observable threshold",
      "status": "watching | active | fired | expired | resolved",
      "cascade": ["pla-cmc", "taiwan-strait"],
      "added": "2026-11-26",
      "note_2026-11-26": "Latest evidence note (max 2 dated notes kept hot; older archive)"
    }
  ],
  "top_edges": [],
  "recent_signals": [
    {
      "date": "2026-11-26",
      "headline": "Context-complete 2-3 sentence signal understandable 6 months later.",
      "epistemic": "CONFIRMED_ACTION | CORROBORATED_PATTERN | REPORTED | ALLEGED_NARRATIVE_OP",
      "sources": ["Outlet 1 (YYYY-MM-DD)", "Outlet 2 (YYYY-MM-DD)"],
      "significance": "high | medium | low"
    }
  ],
  "historical_summaries": [
    {
      "period": "2026-11",
      "summary": "Compressed monthly synthesis",
      "signal_count": 3
    }
  ]
}
```
- **Hard budget rules (`scripts/check_node_budgets.py`):** Every node ≤ 1,500 tokens (soft warn 1,400, hard fail 1,650 unless explicit `budget_override`). `recent_signals` keeps rolling 14 days (min 3, max 7); older roll to `historical_summaries` + `graph/archive/signals_archive.json`. `top_edges` (top 8 by weight) derived automatically from `graph/edges.json`.
- **Edge Weight Formula (quarterly recency decay for structural intelligence):**
  `weight = min(10.0, frequency * recency_factor * directness_multiplier)`
  where `frequency = min(20, activation_count)`, `recency_factor = exp(-days_since_activation / 60.0)` (today = 1.0, 30d = 0.61, 60d = 0.37, 120d = 0.14), and `directness_multiplier = {1: 2.5, 2: 1.5, 3: 1.0}`.

### B. Competing-Thesis Ledger (`graph/theses/{id}.json`)
```json
{
  "id": "ai-leap-vs-bubble",
  "title": "China AI: Structural Efficiency Leap vs. Bursting Bubble",
  "camp_a": "Structural efficiency leap (DeepSeek/Qwen/Kimi + Ascend) matching/beating US frontier at fraction of cost",
  "camp_b": "Capital-starved AI price war / bubble bursting with weak enterprise monetization and compute walls",
  "current_lean": "balanced | leaning_a | strong_a | leaning_b | strong_b",
  "confidence": "low | medium | high",
  "last_updated": "2026-11-26",
  "summary": "Plain-English 3-sentence state of the debate today.",
  "evidence_for_a": [
    {"date": "2026-11-26", "epistemic": "CONFIRMED_ACTION", "evidence": "...", "sources": ["..."]}
  ],
  "evidence_for_b": [
    {"date": "2026-11-26", "epistemic": "CONFIRMED_ACTION", "evidence": "...", "sources": ["..."]}
  ],
  "falsifiers": {
    "favors_a_if": ["Observable dated/quantifiable threshold"],
    "favors_b_if": ["Observable dated/quantifiable threshold"]
  },
  "linked_nodes": ["china-ai-ecosystem", "deepseek", "qwen-alibaba", "kimi-moonshot", "huawei-ascend"]
}
```

### C. Haystack-to-Pattern Shadow Clusters (`state/haystack-clusters.json`)
```json
{
  "clusters": [
    {
      "id": "anti-india-global-south-narrative",
      "title": "Coordinated Anti-India Narrative Ops in Global South & Social Media",
      "status": "collecting | corroborated_pattern | dormant | falsified",
      "linked_nodes": ["china-info-ops-global-south", "india-china-relations"],
      "promotion_threshold": "3+ independent needles across distinct channels/geographies + OSINT/researcher corroboration",
      "needles": [
        {"date": "2026-11-26", "channel": "TikTok / local press / OSINT report", "epistemic": "ALLEGED_NARRATIVE_OP", "detail": "...", "source": "..."}
      ],
      "falsifier": "What evidence would refute Beijing coordination"
    }
  ]
}
```

### D. 4-Tier Epistemic Ladder
| Tag | Standard | Edge Weight | Trigger Eligibility | Brief Language |
|---|---|---|---|---|
| `CONFIRMED_ACTION` | 2+ independent sources OR hard operational/official data (bonds, customs, AIS, satellite, published weights/code) | `+1.5 to +2.0` | Eligible to fire triggers | Stated as fact with natural attribution |
| `CORROBORATED_PATTERN` | 3+ independent indirect indicators over time (tenders + AIS + local press + OSINT report) | `+1.0` | Elevates watch; never fires kinetic red-line alone | Framed explicitly as converging multi-signal pattern |
| `REPORTED` | 1 credible outlet or anonymous-official scoop | `+0.5` | Never fires triggers | Hedged (*"reports suggest..."*, *"according to Caixin..."*) |
| `ALLEGED_NARRATIVE_OP` | One-sided claim, unverified social-media/TikTok allegation, or state rhetoric without proof | `0.0` | Never fires triggers; logged in Haystack | Explicitly attributed with counter-view |

---

## 4. Model-Agnostic Architecture & Thin Runners

- **Canonical specs (`skills/*.md`)** never reference vendor-specific tool names or model IDs. They define strict inputs, outputs, gate checks, epistemic rules, and JSON/Markdown contracts.
- **Routing (`config/model-routing.json`)** maps every pipeline stage (`desks`, `cos_reconcile`, `graph_update`, `brief_writer`, `red_team_verifier`, `deep_dive`) to a logical tier + concrete runner model, backed by `evals/EVAL_REPORT.md`.
- **Adapters (`runners/`):**
  - `runners/antigravity/` — Production primary (`agy-china-brief-workflow.py`, `run-china-brief-agy.sh`, launchd plist targeting **07:30 IST**).
  - `runners/claude-code/` — Symlinks `.claude/commands/*.md → skills/*.md` for interactive Claude Code execution.
  - `runners/generic/` — Runner-agnostic execution spec (`RUNNER_CONTRACT.md`) so any future CLI/API agent (Codex, Gemini CLI, DeepSeek/Qwen agent, etc.) can plug straight in.
