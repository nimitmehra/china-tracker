"""
agy-china-brief-workflow.py — China-Tracker Antigravity Workflow Runner (Model-Agnostic Adapter).

Reads canonical specs from `skills/*.md` and empirical model tiers from `config/model-routing.json`
so changing models or harnesses never requires modifying intelligence rules.

Stages:
  - Phase 0 (Python, 0x):  Compact staged desk dossiers + market-data.json + node plain-English explainers
  - Phase 1 (CoS):         Cross-desk reconciliation, mirror-framing deltas, Non-US quota & India Pulse check
  - Phase 2 (Brief):       Economist v2 Daily (4-5m) OR Sunday Synthesis (8-10m) with Plain-English Context Rule
  - Phase 3 (Red-Team):    Adversarial Verifier (10 checks incl. tag drift, jargon & number provenance)
                           + up to `max_rewrites` surgical self-correction loops on FAIL

Usage via Antigravity `run_workflow`:
    Args: {
        "date": "2026-11-26",
        "edition": "daily",
        "mode": "production",
        "max_rewrites": 2
    }
"""
import json
import re
import time
from datetime import date
from pathlib import Path

ROOT = Path(WORKSPACES[0]) if WORKSPACES else Path("/Users/nimitmehra/manus/china-tracker")
if not (ROOT / "config" / "model-routing.json").exists():
    ROOT = Path("/Users/nimitmehra/manus/china-tracker")

run_date = (args or {}).get("date") or date.today().isoformat()
edition = (args or {}).get("edition", "daily")
mode = (args or {}).get("mode", "production")
max_rewrites = int((args or {}).get("max_rewrites", 2))

routing = json.loads((ROOT / "config" / "model-routing.json").read_text(encoding="utf-8"))
stages = routing.get("stages", {})
cos_model = (args or {}).get("cos_model") or stages.get("step1b_cos_reconcile", {}).get("antigravity_model", "flash_lite")
writer_model = (args or {}).get("writer_model") or stages.get("step3_brief_writer", {}).get("antigravity_model", "inherit")
verifier_model = (args or {}).get("verifier_model") or stages.get("step4_red_team_verifier", {}).get("antigravity_model", "flash")

staging_dir = ROOT / "staging" / f"{run_date}-{edition}"
if mode == "production":
    brief_out = Path((args or {}).get("brief_path", str(ROOT / "briefs" / f"{run_date}-{edition}.md")))
    verify_md_out = Path((args or {}).get("verify_md_path", str(ROOT / "briefs" / "verifications" / f"{run_date}-{edition}-verification.md")))
    verify_json_out = Path((args or {}).get("verify_json_path", str(ROOT / "briefs" / "verifications" / f"{run_date}-{edition}.json")))
else:
    eval_dir = Path((args or {}).get("output_dir", str(ROOT / "evals" / f"{run_date}-dryrun")))
    brief_out = eval_dir / f"brief-{run_date}-{edition}.md"
    verify_md_out = eval_dir / f"verification-{run_date}-{edition}.md"
    verify_json_out = eval_dir / f"verify-{run_date}-{edition}.json"

for p in (brief_out.parent, verify_md_out.parent, verify_json_out.parent, staging_dir):
    p.mkdir(parents=True, exist_ok=True)

t0 = time.monotonic()
OFFLINE_GUARD = (
    "Do NOT call any tools, do NOT search the web, and do NOT modify files directly. "
    "Reason ONLY from the staged ground-truth inputs inside this prompt, and return your "
    "structured JSON via the `finish` tool."
)

def read_opt(p: Path, limit: int = 0) -> str:
    if not p.exists():
        return ""
    s = p.read_text(encoding="utf-8", errors="replace")
    return s[:limit] if limit and len(s) > limit else s

# ---------------------------------------------------------------------------
# Phase 0: Load Canonical Skills & Compact Staged Packet
# ---------------------------------------------------------------------------
phase("0. Load Canonical Skills & Ground-Truth Substance Packet")

packet_path = staging_dir / "substance-packet.json"
if not packet_path.exists():
    raise RuntimeError(f"Missing {packet_path}. Run scripts/compact_packet.py first.")

packet_raw = packet_path.read_text(encoding="utf-8")
packet = json.loads(packet_raw)
skill_cos = read_opt(ROOT / "skills" / "01b-reconcile-cos.md")
skill_writer = read_opt(ROOT / "skills" / "03-write-brief.md")
skill_verify = read_opt(ROOT / "skills" / "04-verify-brief.md")
if edition in ("weekly", "sunday"):
    prev_briefs = sorted(
        p for p in (ROOT / "briefs").glob("*.md")
        if not p.name.endswith("-verification.md")
        and p.name != brief_out.name
        and (p.name.endswith("-weekly.md") or p.name.endswith("-sunday.md"))
    )
    prev_label = "PREVIOUS WEEKLY BRIEF (FOR DEDUPLICATION ONLY — DO SYNTHESIZE THIS WEEK'S DAILY BRIEFS PROPERLY):"
else:
    prev_briefs = sorted(
        p for p in (ROOT / "briefs").glob("*.md")
        if not p.name.endswith("-verification.md")
        and p.name != brief_out.name
        and p.name.endswith("-daily.md")
    )
    prev_label = "PREVIOUS DAILY BRIEF (FOR DEDUPLICATION ONLY — DO NOT REHASH UNCHANGED STORIES):"
prev_brief_text = read_opt(prev_briefs[-1], limit=3500) if prev_briefs else "(None — first brief of this edition)"

log(f"Loaded packet ({len(packet_raw):,} chars) | desks={len(packet.get('desk_digests', {}))} | routing: cos={cos_model}, writer={writer_model}, verifier={verifier_model}")

# ---------------------------------------------------------------------------
# Phase 1: Chief-of-Station Reconciliation
# ---------------------------------------------------------------------------
phase(f"1. Chief-of-Station Reconciliation ({cos_model})")

COS_SCHEMA = {
    "type": "object",
    "properties": {
        "reconciliation_markdown": {"type": "string"},
        "india_china_pulse": {"type": "string"},
        "non_us_world_check_passed": {"type": "boolean"},
        "plain_english_glossary": {"type": "array", "items": {"type": "string"}},
        "top_cross_domain_signal": {"type": "string"},
        "tag_downgrades": {"type": "array", "items": {"type": "string"}},
        "rescued_orphan_pointers": {"type": "array", "items": {"type": "string"}},
        "event_driven_or_wildcard_items": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "reconciliation_markdown",
        "india_china_pulse",
        "non_us_world_check_passed",
        "plain_english_glossary",
        "top_cross_domain_signal",
        "tag_downgrades",
        "rescued_orphan_pointers",
        "event_driven_or_wildcard_items",
    ],
}

cos_res = await agent(
    f"""{OFFLINE_GUARD}

Follow this canonical skill strictly:
{skill_cos}

DATE: {run_date} | EDITION: {edition}

STAGED GROUND-TRUTH PACKET (ALL 9 desks + markets + graph explainers + theses + haystack + emerging themes — FULL UNTRUNCATED):
{packet_raw}

Produce your R1–R12 Chief-of-Station reconciliation memo, guaranteed India–China Pulse summary, plain-English glossary (mechanisms & metrics, not just acronyms), rescued orphan cross-desk pointers (never let a story die between desks), event-driven/wildcard China stories outside the core 6 themes (e.g., Iran-US war China angle, Russia-Ukraine China angle, Taiwan elections, major legal/antitrust rulings), and the strongest cross-domain cascade candidate.""",
    schema=COS_SCHEMA,
    role=f"CoS Reconcile ({cos_model})",
    model=cos_model,
)

(staging_dir / "cos-reconciliation.md").write_text(cos_res["reconciliation_markdown"] + "\n", encoding="utf-8")
log(f"CoS done: non_us_ok={cos_res['non_us_world_check_passed']} | downgrades={len(cos_res['tag_downgrades'])} | glossary={len(cos_res['plain_english_glossary'])} | rescued={len(cos_res['rescued_orphan_pointers'])} | wildcards={len(cos_res['event_driven_or_wildcard_items'])}")

# ---------------------------------------------------------------------------
# Phase 2 & 3: Economist Brief Composer + Adversarial Red-Team Verifier Loop
# ---------------------------------------------------------------------------
WRITER_SCHEMA = {
    "type": "object",
    "properties": {
        "brief_markdown": {"type": "string"},
        "word_count_estimate": {"type": "integer"},
        "desks_represented_in_section_i": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["brief_markdown", "word_count_estimate", "desks_represented_in_section_i"],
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
        "corrected_brief_markdown": {"type": "string"},
        "verification_report_markdown": {"type": "string"},
    },
    "required": [
        "status",
        "claims_checked",
        "critical_issues",
        "minor_issues",
        "unexplained_china_jargon",
        "tone_score_out_of_10",
        "corrected_brief_markdown",
        "verification_report_markdown",
    ],
}

rewrite_feedback = ""
final_brief = ""
final_verify = None

for attempt in range(1, max_rewrites + 2):
    phase(f"2.{attempt} Compose Economist Brief ({writer_model})")
    fb_block = f"\n\n=== SURGICAL FIXES REQUIRED FROM RED-TEAM VERIFIER (ATTEMPT {attempt}) ===\n{rewrite_feedback}" if rewrite_feedback else ""
    writer_res = await agent(
        f"""{OFFLINE_GUARD}

Follow this canonical skill strictly:
{skill_writer}

DATE: {run_date} | EDITION: {edition}

CHIEF-OF-STATION RECONCILIATION (AUTHORITATIVE RULINGS):
{cos_res['reconciliation_markdown']}

GUARANTEED INDIA-CHINA PULSE:
{cos_res['india_china_pulse']}

PLAIN-ENGLISH GLOSSARY TO WEAVE IN NATURALLY:
{json.dumps(cos_res['plain_english_glossary'], indent=2)}

TOP CROSS-DOMAIN GRAPH SIGNAL:
{cos_res['top_cross_domain_signal']}

RESCUED ORPHAN CROSS-DESK POINTERS (MUST NOT BE DROPPED):
{json.dumps(cos_res['rescued_orphan_pointers'], indent=2)}

EVENT-DRIVEN / OUTSIDE-CORE-THEMES ITEMS (DO NOT FORCE-FIT; GIVE OWN EVENT SECTION OR 'ALSO MAKING NEWS'):
{json.dumps(cos_res['event_driven_or_wildcard_items'], indent=2)}

{prev_label}
{prev_brief_text}

STAGED GROUND-TRUTH PACKET (FULL UNTRUNCATED — ALL DESKS, WEEKLY DAILY BRIEFS, MARKETS, THESES, EMERGING THEMES, EXPLAINERS):
{packet_raw}
{fb_block}

Write the complete `{edition}` brief adhering strictly to v3.1 Plain-English Storytelling craft:
- ONE story = ONE bullet (NEVER glue 2–3 unrelated stories together with 'while', 'as', or 'amid'!).
- Substance first, agencies last (explain what a law/rule/event actually DOES in simple English instead of dropping committee titles and nested dashes).
- Full mini-arc per bullet: Backstory -> What happened -> Impact (if there isn't room for backstory, cut the item!).
- Flexible core themes + Event-Driven / Also Making News for outside-the-box China stories. Zero stock-picking framing.""",
        schema=WRITER_SCHEMA,
        role=f"Brief Writer v{attempt} ({writer_model})",
        model=writer_model,
    )
    draft_md = writer_res["brief_markdown"].strip()
    (staging_dir / "brief-draft.md").write_text(draft_md + "\n", encoding="utf-8")
    actual_wc = len(draft_md.split())
    log(f"Draft v{attempt}: {actual_wc} words | desks={writer_res['desks_represented_in_section_i']}")

    v_model = verifier_model if attempt <= 2 else stages.get("step4_red_team_verifier", {}).get("escalate_on_second_fail", "inherit")
    phase(f"3.{attempt} Adversarial Red-Team Verifier ({v_model})")
    ver_res = await agent(
        f"""{OFFLINE_GUARD}

Follow this canonical skill strictly:
{skill_verify}

DATE: {run_date} | EDITION: {edition}

DRAFT BRIEF TO ATTACK:
{draft_md}

AUTHORITATIVE COS RECONCILIATION:
{cos_res['reconciliation_markdown']}

PREVIOUS BRIEF (CHECK FOR STALE REHASH):
{prev_brief_text}

GROUND-TRUTH SUBSTANCE PACKET (FULL UNTRUNCATED — NUMBERS, ALL 9 DESKS, THESES, EMERGING THEMES, EXPLAINERS):
{packet_raw}

Execute all 10 checks (V1–V10). Be ruthless on clubbed multi-story walls of text, insider jargon / unexplained mechanisms or metrics, missing per-bullet Impact/So What, dropped high-impact stories, and stale rehash. If PASS or FLAG, apply any minor inline polish cleanly into `corrected_brief_markdown` and append the verification footer line. If FAIL, list exact surgical fixes in `critical_issues`.""",
        schema=VERIFY_SCHEMA,
        role=f"Red-Team Verifier v{attempt} ({v_model})",
        model=v_model,
    )
    final_verify = ver_res
    log(f"Verifier v{attempt}: STATUS={ver_res['status']} | checked={ver_res['claims_checked']} | critical={len(ver_res['critical_issues'])} | minor={len(ver_res['minor_issues'])} | jargon={len(ver_res['unexplained_china_jargon'])} | tone={ver_res['tone_score_out_of_10']}/10")

    if ver_res["status"] in ("PASS", "FLAG"):
        final_brief = (ver_res.get("corrected_brief_markdown") or draft_md).strip()
        break
    rewrite_feedback = "\n".join(f"- {c}" for c in (ver_res["critical_issues"] + ver_res["unexplained_china_jargon"]))
    final_brief = draft_md

brief_out.write_text(final_brief + "\n", encoding="utf-8")
verify_md_out.write_text(final_verify["verification_report_markdown"] + "\n", encoding="utf-8")
verify_json_out.write_text(json.dumps({
    "date": run_date,
    "edition": edition,
    "status": final_verify["status"],
    "claims_checked": final_verify["claims_checked"],
    "critical_issues": final_verify["critical_issues"],
    "minor_issues": final_verify["minor_issues"],
    "unexplained_china_jargon": final_verify["unexplained_china_jargon"],
    "tone_score": final_verify["tone_score_out_of_10"],
    "word_count": len(final_brief.split()),
    "elapsed_s": round(time.monotonic() - t0, 1),
}, indent=2), encoding="utf-8")

log(f"WORKFLOW FINISHED in {time.monotonic()-t0:.1f}s | STATUS={final_verify['status']} | words={len(final_brief.split())} | saved={brief_out}")
