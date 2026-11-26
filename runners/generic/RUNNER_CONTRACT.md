# Generic Model-Agnostic Runner Contract (`runners/generic/RUNNER_CONTRACT.md`)

> **Why this exists:** `China-Tracker` is engineered so you can swap models or agent harnesses (Antigravity, Claude Code, Codex, Gemini CLI, DeepSeek/Qwen agent frameworks, or any 2027 runner) without touching a single line of intelligence logic.

---

## How to Plug In Any New Model or Harness

1. **Keep the canonical intelligence untouched:**
   - System rules & schemas: `ARCHITECTURE.md` and `skills/_shared-contract.md`
   - Stage prompts: `skills/00-orchestrator.md` through `skills/05-deep-dive.md`
   - Configurations: `config/desks.json`, `config/commodities-markets.json`, `config/model-routing.json`
   - Deterministic Python tools: `scripts/*.py`

2. **Execute the exact 6-stage file contract:**
   | Stage | Needs Web? | Inputs | Mandatory Output File(s) | Deterministic Validator |
   |---|---|---|---|---|
   | **0 · Pre-Sweep** | Network (RSS/yfinance) | `config/*.json`, `graph/` | `staging/{RUN}/pre-sweep-feeds.md`, `market-data.json`, `open-triggers.md` | Exit code `0` |
   | **1 · 9 Blind Desks** | Yes (live search) | `skills/01-gather-desks.md`, `pre-sweep-feeds.md`, `open-triggers.md` | `staging/{RUN}/desks/01-*.md` ... `09-*.md` | File existence + word cap |
   | **1B · CoS Reconcile** | **NO (Offline)** | `skills/01b-reconcile-cos.md`, all 9 desk files | `staging/{RUN}/cos-reconciliation.md` + `scripts/compact_packet.py` → `substance-packet.json` | JSON valid |
   | **2 · Graph Update** | **NO (Offline)** | `skills/02-update-graph.md`, `cos-reconciliation.md`, `market-data.json` | Mutated `graph/` + `state/` + `staging/{RUN}/graph-changelog.md` | `graph_ops.py validate` + `check_node_budgets.py` + `rebuild-viewer.py` |
   | **3 · Write Brief** | **NO (Offline)** | `skills/03-write-brief.md`, `substance-packet.json`, `graph-changelog.md` | `staging/{RUN}/brief-draft.md` | Word count check |
   | **4 · Red-Team Verify** | **NO (Offline)** | `skills/04-verify-brief.md`, `brief-draft.md`, `substance-packet.json` | `briefs/verifications/{RUN}-verification.md` + final `briefs/{RUN}.md` | `STATUS: PASS` or `FLAG` |

3. **Benchmark Before Promoting to Production (Pareto Rule):**
   - Add your new candidate model to `evals/` and run it on a frozen historical staging packet (`evals/grade_eval.py`).
   - Only update `config/model-routing.json` once the new model clears the **≥90% factual/tag accuracy**, **0 epistemic upgrades**, **0 unexplained China jargon**, and **≥8.5/10 Economist tone** floors at better speed/cost!
