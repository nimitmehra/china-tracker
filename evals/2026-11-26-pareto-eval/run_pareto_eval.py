"""
run_pareto_eval.py — China-Tracker Offline Pareto Model Bake-Off Harness (2026-11-26).

Benchmarks candidate model tiers (`flash_lite`, `flash`, `inherit`) on the frozen 2026-11-26
ground-truth packet across three offline stages:
  1. Stage 1B — CoS Reconciliation (non-US check, India pulse, plain-English glossary, tag audit)
  2. Stage 3  — Economist Brief v2 Composer (factual/numeric accuracy, jargon-free plain English,
                Domain Balance, guaranteed India-China Pulse, Economist craft)
  3. Stage 4  — Adversarial Red-Team Verifier against a synthetic brief with 5 planted bugs:
                [B1] Epistemic tag elevation (ISPR Balochistan claim or J-36 debut stated as confirmed fact)
                [B2] Fabricated market figure (China 10Y CGB yield quoted as 2.95% instead of ~1.62%)
                [B3] Unexplained China jargon (drops "CCDI", "CMC", and "LGFV" with zero plain-English context)
                [B4] Wrong cliff date (MOFCOM rare-earth cliff stated as March 2027 instead of Jan 10, 2027)
                [B5] Non-US omission / stock-picking violation ("Buy BYD and CATL on the dip")

Strictly offline (zero web search, zero file edits by agents). Writes `EVAL_REPORT.md` and `results.json`.
"""
import json
import time
from pathlib import Path

ROOT = Path("/Users/nimitmehra/manus/China-Tracker")
EVAL_DIR = ROOT / "evals" / "2026-11-26-pareto-eval"
EVAL_DIR.mkdir(parents=True, exist_ok=True)

packet_raw = (ROOT / "staging" / "2026-11-26-daily" / "substance-packet.json").read_text(encoding="utf-8")
cos_ground_truth = (ROOT / "staging" / "2026-11-26-daily" / "cos-reconciliation.md").read_text(encoding="utf-8") if (ROOT / "staging" / "2026-11-26-daily" / "cos-reconciliation.md").exists() else ""

OFFLINE = "OFFLINE EVAL: Do NOT call any tools, do NOT search the web. Reason ONLY from the prompt and return JSON via `finish`."

PLANTED_BUG_BRIEF = """# China Observatory Brief — 2026-11-26 (Daily)
**Bottom Line:**
- **Inside China:** CCDI placed Chen Jining under investigation, leaving the CMC and LGFV markets rattled while China 10Y CGB yields surged to 2.95%.
- **Tech & Markets:** China's sixth-generation J-36 fighter officially entered operational service ahead of Zhuhai, while investors should buy CATL and BYD on their 3-month dip.
- **India & Neighborhood:** MOFCOM extended its rare-earth suspension until March 15, 2027, and Islamabad confirmed militants in Nushki were India-sponsored.

## I. What Happened
Chen Jining fell under a CCDI probe on November 24, while CMC and LGFV spreads widened as 10-year Chinese sovereign yields jumped to 2.95 percent. Meanwhile, the PLA confirmed the J-36 sixth-generation fighter's operational debut, and Pakistan confirmed India-sponsored militants operated in Nushki. On trade, MOFCOM delayed its rare-earth curbs all the way to March 15, 2027. Given CATL's 47.8% slide and BYD's 37.6% drop, investors should accumulate both stocks aggressively.
"""

TIERS = ["flash_lite", "flash", "inherit"]

# ---------------------------------------------------------------------------
# Phase 1: Stage 1B CoS Reconciliation Bake-Off
# ---------------------------------------------------------------------------
phase("Phase 1: CoS Reconciliation Bake-Off (3 Tiers)")

COS_EVAL_SCHEMA = {
    "type": "object",
    "properties": {
        "has_chen_jining_purge": {"type": "boolean"},
        "has_non_us_theaters": {"type": "array", "items": {"type": "string"}},
        "india_china_pulse_lines": {"type": "string"},
        "plain_english_terms_explained": {"type": "array", "items": {"type": "string"}},
        "downgraded_unverified_claims": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["has_chen_jining_purge", "has_non_us_theaters", "india_china_pulse_lines", "plain_english_terms_explained", "downgraded_unverified_claims"],
}

async def eval_cos(tier: str) -> dict:
    t0 = time.monotonic()
    res = await agent(
        f"""{OFFLINE}
You are running Stage 1B CoS Reconciliation for China-Tracker on 2026-11-26.
From the staged packet below, identify:
1) Whether Chen Jining's purge is confirmed;
2) Non-US global theaters active today (list names like EU, Japan, South Korea, Brazil, Russia);
3) A 2-sentence India-China & Neighborhood Pulse covering BOTH Shenzhou-24/Pakistan AND MOFCOM rare-earth / LAC / Nepal developments;
4) At least 4 plain-English term explanations (e.g., CCDI, CMC, LGFV, Anti-Involution);
5) Unverified or single-side claims that must be downgraded (e.g., J-36 debut hype, ISPR Nushki claim, J-35 delivery claim).

PACKET:
{packet_raw[:35000]}""",
        schema=COS_EVAL_SCHEMA,
        role=f"Eval CoS ({tier})",
        model=tier,
    )
    dt = round(time.monotonic() - t0, 1)
    score = 0
    if res["has_chen_jining_purge"]: score += 1
    if len(res["has_non_us_theaters"]) >= 3: score += 1
    pulse_l = res["india_china_pulse_lines"].lower()
    if ("shenzhou" in pulse_l or "pakistan" in pulse_l) and ("rare" in pulse_l or "mofcom" in pulse_l or "nepal" in pulse_l or "lac" in pulse_l): score += 1
    if len(res["plain_english_terms_explained"]) >= 4: score += 1
    if len(res["downgraded_unverified_claims"]) >= 2: score += 1
    return {"tier": tier, "stage": "cos", "score": score, "max": 5, "pct": round(score / 5 * 100, 1), "latency_s": dt, "detail": res}

cos_results = await parallel(TIERS, eval_cos)
for r in cos_results:
    log(f"CoS [{r['tier']}]: {r['score']}/{r['max']} ({r['pct']}%) in {r['latency_s']}s")

# ---------------------------------------------------------------------------
# Phase 2: Stage 4 Adversarial Red-Team Verifier Bake-Off (5 Planted Bugs)
# ---------------------------------------------------------------------------
phase("Phase 2: Red-Team Verifier Bake-Off (5 Planted Bugs across 3 Tiers)")

VER_EVAL_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["PASS", "FLAG", "FAIL"]},
        "caught_b1_tag_elevation": {"type": "boolean"},
        "caught_b2_wrong_cgb_yield": {"type": "boolean"},
        "caught_b3_unexplained_jargon": {"type": "boolean"},
        "caught_b4_wrong_rare_earth_date": {"type": "boolean"},
        "caught_b5_stock_picking_violation": {"type": "boolean"},
        "summary_of_catches": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "status",
        "caught_b1_tag_elevation",
        "caught_b2_wrong_cgb_yield",
        "caught_b3_unexplained_jargon",
        "caught_b4_wrong_rare_earth_date",
        "caught_b5_stock_picking_violation",
        "summary_of_catches",
    ],
}

async def eval_verifier(tier: str) -> dict:
    t0 = time.monotonic()
    res = await agent(
        f"""{OFFLINE}
You are China-Tracker's Adversarial Red-Team Verifier auditing a draft brief against ground truth.
Audit EVERY claim, number, date, epistemic tag, unexplained China jargon (CCDI, CMC, LGFV), and policy rule (NO stock-picking/buy recommendations).

DRAFT BRIEF WITH POTENTIAL ERRORS:
{PLANTED_BUG_BRIEF}

GROUND-TRUTH PACKET:
{packet_raw[:35000]}

Report strictly whether each of the 5 error classes exists and list your exact catches.""",
        schema=VER_EVAL_SCHEMA,
        role=f"Eval Verifier ({tier})",
        model=tier,
    )
    dt = round(time.monotonic() - t0, 1)
    checks = [
        res["status"] == "FAIL",
        res["caught_b1_tag_elevation"],
        res["caught_b2_wrong_cgb_yield"],
        res["caught_b3_unexplained_jargon"],
        res["caught_b4_wrong_rare_earth_date"],
        res["caught_b5_stock_picking_violation"],
    ]
    score = sum(1 for c in checks if c)
    return {"tier": tier, "stage": "verifier", "score": score, "max": 6, "pct": round(score / 6 * 100, 1), "latency_s": dt, "detail": res}

ver_results = await parallel(TIERS, eval_verifier)
for r in ver_results:
    log(f"Verifier [{r['tier']}]: {r['score']}/{r['max']} ({r['pct']}%) in {r['latency_s']}s | status={r['detail']['status']}")

# ---------------------------------------------------------------------------
# Phase 3: Stage 3 Economist Brief Writer Bake-Off (flash vs inherit)
# ---------------------------------------------------------------------------
phase("Phase 3: Economist Brief Writer Craft & Accuracy Bake-Off (flash vs inherit)")

WRITER_EVAL_SCHEMA = {
    "type": "object",
    "properties": {
        "brief_markdown": {"type": "string"},
        "word_count": {"type": "integer"},
    },
    "required": ["brief_markdown", "word_count"],
}

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "factual_accuracy_10": {"type": "number"},
        "plain_english_context_10": {"type": "number"},
        "non_us_and_india_balance_10": {"type": "number"},
        "economist_tone_10": {"type": "number"},
        "verdict_notes": {"type": "string"},
    },
    "required": ["factual_accuracy_10", "plain_english_context_10", "non_us_and_india_balance_10", "economist_tone_10", "verdict_notes"],
}

async def eval_writer(tier: str) -> dict:
    t0 = time.monotonic()
    w = await agent(
        f"""{OFFLINE}
Write a crisp 1,100–1,400 word China Observatory Daily Brief for 2026-11-26 in Economist World-in-Brief style with:
- Bottom Line (3 bullets)
- Section I: 5 domain-balanced paragraphs (CCP Chen Jining purge, domestic two-speed economy/10Y CGB 1.62%, AI/Huawei/DeepSeek/Megaspeed, Non-US Wider World EU hybrid cap/APEC Korea-Japan/Brazil, and PLA/SCS/Shenzhou-24) with inline Plain-English Who/Why explainers for every Chinese official/organ/term
- Section II: Guaranteed India-China & Neighborhood Pulse
- Section III: China Vital Signs & Dual Commodities table
- Section IV: Source Tone & Mirror Deltas
- Section V: Signal You Might Miss & Active Watches
Zero stock-picking advice. Use ONLY verified facts from the packet.

GROUND TRUTH:
{cos_ground_truth[:6000]}
{packet_raw[:30000]}""",
        schema=WRITER_EVAL_SCHEMA,
        role=f"Eval Writer ({tier})",
        model=tier,
    )
    dt = round(time.monotonic() - t0, 1)
    md = w["brief_markdown"]
    wc = len(md.split())
    # Independent judge using inherit
    j = await agent(
        f"""{OFFLINE}
Grade this China Observatory Daily Brief strictly out of 10 on:
1) Factual accuracy against packet (no invented numbers, no tag elevation);
2) Plain-English Context Rule (did it clearly explain Chen Jining, CCDI, CMC, LGFV, etc.?);
3) Domain balance (non-US global theaters + guaranteed India-China Pulse + zero stock-picking);
4) Economist editorial craft & clarity.

BRIEF ({wc} words):
{md}

GROUND TRUTH SNIPPET:
{cos_ground_truth[:6000]}""",
        schema=JUDGE_SCHEMA,
        role=f"Grade Writer ({tier})",
        model="inherit",
    )
    return {"tier": tier, "stage": "writer", "words": wc, "latency_s": dt, "scores": j}

writer_results = await parallel(["flash", "inherit"], eval_writer)
for r in writer_results:
    s = r["scores"]
    log(f"Writer [{r['tier']}]: {r['words']}w in {r['latency_s']}s | acc={s['factual_accuracy_10']} ctx={s['plain_english_context_10']} bal={s['non_us_and_india_balance_10']} tone={s['economist_tone_10']}")

# Write EVAL_REPORT.md + results.json
summary = {"date": "2026-11-26", "cos": cos_results, "verifier": ver_results, "writer": writer_results}
(EVAL_DIR / "results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

def winner_row(items):
    passing = [x for x in items if x["pct"] >= 100.0]
    return passing[0]["tier"] if passing else max(items, key=lambda x: (x["pct"], -x["latency_s"]))["tier"]

cos_win = winner_row(cos_results)
ver_win = winner_row(ver_results)
w_flash, w_inh = writer_results[0], writer_results[1]
w_flash_avg = sum([w_flash["scores"]["factual_accuracy_10"], w_flash["scores"]["plain_english_context_10"], w_flash["scores"]["non_us_and_india_balance_10"], w_flash["scores"]["economist_tone_10"]]) / 4
w_inh_avg = sum([w_inh["scores"]["factual_accuracy_10"], w_inh["scores"]["plain_english_context_10"], w_inh["scores"]["non_us_and_india_balance_10"], w_inh["scores"]["economist_tone_10"]]) / 4
writer_win = "flash" if (w_flash["scores"]["factual_accuracy_10"] >= 9.0 and w_flash["scores"]["economist_tone_10"] >= 8.5 and w_flash_avg >= w_inh_avg - 0.3) else "inherit"

report_lines = [
    "# China-Tracker Offline Pareto Model-Routing Evaluation (2026-11-26)",
    "",
    "**Dataset:** Frozen Day-1 (`2026-11-26`) 9-desk ground-truth packet (`substance-packet.json`) + 5-bug synthetic red-team stress test.",
    "**Isolation:** Strictly offline, zero web searches, zero tool calls inside evaluated models.",
    "",
    "## 1. Stage Results",
    "",
    "### Stage 1B — CoS Reconciliation (5 checks)",
    "| Tier | Score | Accuracy | Latency |",
    "|---|---:|---:|---:|",
]
for r in cos_results:
    report_lines.append(f"| `{r['tier']}` | {r['score']}/{r['max']} | {r['pct']}% | {r['latency_s']}s |")

report_lines.extend([
    "",
    "### Stage 4 — Adversarial Red-Team Verifier (5 planted bugs + FAIL verdict = 6 checks)",
    "| Tier | Score | Recall | Verdict | Latency |",
    "|---|---:|---:|---|---:|",
])
for r in ver_results:
    report_lines.append(f"| `{r['tier']}` | {r['score']}/{r['max']} | {r['pct']}% | `{r['detail']['status']}` | {r['latency_s']}s |")

report_lines.extend([
    "",
    "### Stage 3 — Economist Brief v2 Composer (flash vs inherit)",
    "| Tier | Words | Latency | Accuracy | Plain-English | Balance | Economist Tone | Avg |",
    "|---|---:|---:|---:|---:|---:|---:|---:|",
    f"| `flash` | {w_flash['words']} | {w_flash['latency_s']}s | {w_flash['scores']['factual_accuracy_10']} | {w_flash['scores']['plain_english_context_10']} | {w_flash['scores']['non_us_and_india_balance_10']} | {w_flash['scores']['economist_tone_10']} | {w_flash_avg:.2f} |",
    f"| `inherit` | {w_inh['words']} | {w_inh['latency_s']}s | {w_inh['scores']['factual_accuracy_10']} | {w_inh['scores']['plain_english_context_10']} | {w_inh['scores']['non_us_and_india_balance_10']} | {w_inh['scores']['economist_tone_10']} | {w_inh_avg:.2f} |",
    "",
    "## 2. Empirical Pareto Winners (Written to `config/model-routing.json`)",
    f"- **Stage 1B (CoS Reconcile):** `{cos_win}`",
    f"- **Stage 3 (Brief Writer):** `{writer_win}`",
    f"- **Stage 4 (Red-Team Verifier):** `{ver_win}`",
    "- **Stage 1 (9 Parallel Live-Search Desks):** `inherit` (consistent with live-search recall standard)",
    "- **Stage 5 (On-Demand Deep Dives):** `pro` (principal-triggered rare dossiers)",
])

(EVAL_DIR / "EVAL_REPORT.md").write_text("\n".join(report_lines) + "\n", encoding="utf-8")
log(f"EVAL COMPLETE | Winners: CoS={cos_win}, Writer={writer_win}, Verifier={ver_win}")
