"""
run_phase_b_neon_low.py — Phase B Writer Bake-Off: Gemini 4 Neon (Low) vs. Neon Medium & Flash.

Runs Stage 3 (Economist Brief v2 Composer) on `inherit` (currently Gemini 4 Neon Low)
against the exact same frozen 2026-11-26 packet, then audits it with:
  1) The exact same 4-axis rubric judge (Accuracy, Plain-English Context, Balance, Economist Tone)
  2) Our pinned `flash` Adversarial Red-Team Verifier (Pass-1 PASS/FLAG/FAIL + critical/jargon counts)

Appends Phase B results directly to `evals/2026-11-26-pareto-eval/EVAL_REPORT.md` and `phase_b_neon_low.json`.
"""
import json
import time
from pathlib import Path

ROOT = Path("/Users/nimitmehra/manus/China-Tracker")
EVAL_DIR = ROOT / "evals" / "2026-11-26-pareto-eval"
packet_raw = (ROOT / "staging" / "2026-11-26-daily" / "substance-packet.json").read_text(encoding="utf-8")
cos_ground_truth = (ROOT / "staging" / "2026-11-26-daily" / "cos-reconciliation.md").read_text(encoding="utf-8")
skill_verify = (ROOT / "skills" / "04-verify-brief.md").read_text(encoding="utf-8")

OFFLINE = "OFFLINE EVAL: Do NOT call any tools, do NOT search the web. Reason ONLY from the prompt and return JSON via `finish`."

phase("Phase B.1: Compose Day-1 Brief on Gemini 4 Neon (Low)")

WRITER_SCHEMA = {
    "type": "object",
    "properties": {
        "brief_markdown": {"type": "string"},
        "word_count": {"type": "integer"},
    },
    "required": ["brief_markdown", "word_count"],
}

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
    schema=WRITER_SCHEMA,
    role="Eval Writer (Neon Low)",
    model="inherit",
)
write_dt = round(time.monotonic() - t0, 1)
md = w["brief_markdown"].strip()
wc = len(md.split())
(EVAL_DIR / "brief-neon-low.md").write_text(md + "\n", encoding="utf-8")
log(f"Neon Low Writer: {wc} words in {write_dt}s")

phase("Phase B.2: Parallel Rubric Grade + Pinned `flash` Red-Team Verifier")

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

VERIFY_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["PASS", "FLAG", "FAIL"]},
        "claims_checked": {"type": "integer"},
        "critical_issues": {"type": "array", "items": {"type": "string"}},
        "minor_issues": {"type": "array", "items": {"type": "string"}},
        "unexplained_china_jargon": {"type": "array", "items": {"type": "string"}},
        "tone_score_out_of_10": {"type": "number"},
    },
    "required": ["status", "claims_checked", "critical_issues", "minor_issues", "unexplained_china_jargon", "tone_score_out_of_10"],
}

async def run_judge():
    t1 = time.monotonic()
    res = await agent(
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
        role="Rubric Judge (Neon Low)",
        model="inherit",
    )
    return res, round(time.monotonic() - t1, 1)

async def run_ver():
    t2 = time.monotonic()
    res = await agent(
        f"""{OFFLINE}
Follow this canonical verifier skill strictly:
{skill_verify}

DRAFT BRIEF TO AUDIT:
{md}

AUTHORITATIVE COS RECONCILIATION:
{cos_ground_truth[:6000]}

GROUND-TRUTH PACKET:
{packet_raw[:35000]}""",
        schema=VERIFY_SCHEMA,
        role="Pinned Red-Team Verifier (flash)",
        model="flash",
    )
    return res, round(time.monotonic() - t2, 1)

(judge_res, judge_dt), (ver_res, ver_dt) = await parallel(
    ["judge", "ver"],
    lambda k: run_judge() if k == "judge" else run_ver(),
)

avg_score = round(
    (
        judge_res["factual_accuracy_10"]
        + judge_res["plain_english_context_10"]
        + judge_res["non_us_and_india_balance_10"]
        + judge_res["economist_tone_10"]
    ) / 4.0,
    2,
)

out = {
    "model": "Gemini 4 Neon (Low)",
    "words": wc,
    "write_latency_s": write_dt,
    "rubric": judge_res,
    "rubric_avg": avg_score,
    "verifier_flash": ver_res,
    "verifier_latency_s": ver_dt,
}
(EVAL_DIR / "phase_b_neon_low.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

log(
    f"NEON LOW RESULT: {wc}w in {write_dt}s | rubric avg={avg_score} "
    f"(acc={judge_res['factual_accuracy_10']}, ctx={judge_res['plain_english_context_10']}, "
    f"bal={judge_res['non_us_and_india_balance_10']}, tone={judge_res['economist_tone_10']}) | "
    f"flash Verifier={ver_res['status']} (crit={len(ver_res['critical_issues'])}, minor={len(ver_res['minor_issues'])}, jargon={len(ver_res['unexplained_china_jargon'])}, tone={ver_res['tone_score_out_of_10']}/10) in {ver_dt}s"
)
