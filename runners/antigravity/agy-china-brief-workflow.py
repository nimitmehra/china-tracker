"""
agy-china-brief-workflow.py — China-Tracker Antigravity Workflow Runner (v5.0 Plain-English 4-Part Cards).

3-Stage Modular Architecture (zero walls of text, zero unexplained jargon):
  - Phase 0 (Python, 0x):      Load untruncated `substance-packet.json` & canonical v5.0 specs
  - Phase 1 (Selector/CoS):    Select distinct stories with explicit `cause_to_effect`,
                               real names, plain-English `backstory`, `winners_losers`, and
                               concrete `what_happens_next` -> lean ~25-35 KB JSON shortlist
  - Phase 2 (Card Writer):     Reads ONLY the shortlist + market data -> strict 4-Part Story Cards
                               ({headline, backstory, what_happened, why_it_matters, what_happens_next})
  - Phase 2B (Python, 0x):     Deterministic `render_brief.py` renders clean plain-English Markdown &
                               runs mechanical linter (all 4 parts present, zero "Leaning A/B",
                               zero glue words, comfortable Daily/Weekly pacing caps)
  - Phase 3 (Verifier):        Strong reasoning audit of factual provenance, epistemic tags,
                               causal economics, AND plain-English readability/zero jargon (+ up to 2 JSON retries)

Usage via Antigravity `run_workflow`:
    Args: {
        "date": "2026-12-07",
        "edition": "daily",
        "mode": "production",
        "max_rewrites": 2
    }
"""
import importlib.util
import json
import time
from datetime import date
from pathlib import Path

ROOT = Path(WORKSPACES[0]) if WORKSPACES else Path("/Users/nimitmehra/manus/china-tracker")
if not (ROOT / "config" / "model-routing.json").exists():
    ROOT = Path("/Users/nimitmehra/manus/china-tracker")

# Import deterministic renderer & linter cleanly without mutating global sys.path
_rb_spec = importlib.util.spec_from_file_location("render_brief", ROOT / "scripts" / "render_brief.py")
render_brief = importlib.util.module_from_spec(_rb_spec)
_rb_spec.loader.exec_module(render_brief)

run_date = (args or {}).get("date") or date.today().isoformat()
edition = (args or {}).get("edition", "daily")
mode = (args or {}).get("mode", "production")
max_rewrites = int((args or {}).get("max_rewrites", 2))

routing = json.loads((ROOT / "config" / "model-routing.json").read_text(encoding="utf-8"))
stages = routing.get("stages", {})
cos_model = (args or {}).get("cos_model") or stages.get("step1b_cos_reconcile", {}).get("antigravity_model", "inherit")
writer_model = (args or {}).get("writer_model") or stages.get("step3_brief_writer", {}).get("antigravity_model", "inherit")
verifier_model = (args or {}).get("verifier_model") or stages.get("step4_red_team_verifier", {}).get("antigravity_model", "inherit")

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
# Phase 0: Load Canonical Skills & Full Ground-Truth Packet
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
    prev_label = "PREVIOUS WEEKLY BRIEF (DEDUPLICATION ONLY — SYNTHESIZE THIS WEEK'S FULL 7-DAY ARC):"
else:
    prev_briefs = sorted(
        p for p in (ROOT / "briefs").glob("*.md")
        if not p.name.endswith("-verification.md")
        and p.name != brief_out.name
        and p.name.endswith("-daily.md")
    )
    prev_label = "PREVIOUS DAILY BRIEF (DEDUPLICATION ONLY — DO NOT REHASH UNCHANGED STORIES):"
prev_brief_text = read_opt(prev_briefs[-1], limit=3000) if prev_briefs else "(None — first brief of this edition)"

market_compact_str = json.dumps(packet.get("market_data_compact") or {}, indent=2, ensure_ascii=False)
theses_str = json.dumps(packet.get("theses") or [], indent=2, ensure_ascii=False)
dd_queue_str = json.dumps(packet.get("deep_dive_queue") or [], indent=2, ensure_ascii=False)

log(f"Loaded packet ({len(packet_raw):,} chars) | desks={len(packet.get('desk_digests', {}))} | routing: selector={cos_model}, writer={writer_model}, verifier={verifier_model}")

# ---------------------------------------------------------------------------
# Phase 1: Story Selector & Evidence Slicer (Outputs lean ~20-25 KB shortlist)
# ---------------------------------------------------------------------------
phase(f"1. Story Selector & Evidence Slicer ({cos_model})")

SELECTOR_SCHEMA = {
    "type": "object",
    "properties": {
        "reconciliation_markdown": {"type": "string"},
        "non_us_world_check_passed": {"type": "boolean"},
        "selected_story_points": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "placement": {"type": "string", "enum": ["event_watch", "core_theme", "india_south_asia", "also_making_news"]},
                    "theme_heading": {"type": "string"},
                    "event_date": {"type": "string"},
                    "epistemic": {"type": "string"},
                    "cause_to_effect": {"type": "string"},
                    "verified_facts_and_names": {"type": "string"},
                    "backstory": {"type": "string"},
                    "winners_losers": {"type": "string"},
                    "what_happens_next": {"type": "string"},
                },
                "required": [
                    "placement",
                    "theme_heading",
                    "event_date",
                    "epistemic",
                    "cause_to_effect",
                    "verified_facts_and_names",
                    "backstory",
                    "winners_losers",
                    "what_happens_next",
                ],
            },
        },
        "watching_next": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"when": {"type": "string"}, "detail": {"type": "string"}},
                "required": ["when", "detail"],
            },
        },
        "media_and_social_notes": {"type": "array", "items": {"type": "string"}},
        "quarantined_rumors": {"type": "array", "items": {"type": "string"}},
        "rescued_orphan_pointers": {"type": "array", "items": {"type": "string"}},
        "big_idea_candidate": {"type": "string"},
    },
    "required": [
        "reconciliation_markdown",
        "non_us_world_check_passed",
        "selected_story_points",
        "watching_next",
        "media_and_social_notes",
        "quarantined_rumors",
        "rescued_orphan_pointers",
        "big_idea_candidate",
    ],
}

selector_res = await agent(
    f"""{OFFLINE_GUARD}

Follow this canonical skill strictly:
{skill_cos}

DATE: {run_date} | EDITION: {edition}

{prev_label}
{prev_brief_text}

FULL UNTRUNCATED STAGED GROUND-TRUTH PACKET:
{packet_raw}

Select the exact distinct story cards for this `{edition}` brief.
CRITICAL RULES:
1. Split multi-part events into SEPARATE entries in `selected_story_points` (e.g., Kim Jong-un's Beijing visit vs. the US–South Korea counter-intervention planning cell = 2 separate cards under one theme_heading).
2. Respect the edition point budget: select {"12–17 high-impact stories (STRICT MAX 18) balanced across early/mid/late week so readers who missed daily briefs catch everything important" if edition in ("weekly", "sunday") else "7–12 sharp stories (STRICT MAX 14) from the last 24–36h"} and 3–4 clear `media_and_social_notes`.
3. Double-check `cause_to_effect` on every single story so economic/causal direction is 100% sound (never invert supply and demand or bond prices vs. yields!).
4. Fill `backstory` in plain English assuming the reader has NOT read previous briefs, AND fill `what_happens_next` with concrete upcoming dates, deadlines, votes, or likely next steps from the desks so the downstream Writer never has to guess.""",
    schema=SELECTOR_SCHEMA,
    role=f"Story Selector ({cos_model})",
    model=cos_model,
)

(staging_dir / "cos-reconciliation.md").write_text(selector_res["reconciliation_markdown"] + "\n", encoding="utf-8")
shortlist_obj = {
    "date": run_date,
    "edition": edition,
    "selected_story_points": selector_res["selected_story_points"],
    "watching_next": selector_res["watching_next"],
    "media_and_social_notes": selector_res["media_and_social_notes"],
    "quarantined_rumors": selector_res["quarantined_rumors"],
    "rescued_orphan_pointers": selector_res["rescued_orphan_pointers"],
    "big_idea_candidate": selector_res["big_idea_candidate"],
}
shortlist_json = json.dumps(shortlist_obj, indent=2, ensure_ascii=False)
(staging_dir / "curated-shortlist.json").write_text(shortlist_json + "\n", encoding="utf-8")
log(f"Selector done: {len(selector_res['selected_story_points'])} distinct points | shortlist={len(shortlist_json):,} chars (down from {len(packet_raw):,}) | rescued={len(selector_res['rescued_orphan_pointers'])}")

# ---------------------------------------------------------------------------
# Phase 2, 2B & 3: Structured Card Writer -> Python Renderer/Linter -> Verifier
# ---------------------------------------------------------------------------
POINT_SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string"},
        "backstory": {"type": "string"},
        "what_happened": {"type": "string"},
        "why_it_matters": {"type": "string"},
        "what_happens_next": {"type": "string"},
    },
    "required": ["headline", "backstory", "what_happened", "why_it_matters", "what_happens_next"],
}

BRIEF_DATA_SCHEMA = {
    "type": "object",
    "properties": {
        "date": {"type": "string"},
        "subtitle": {"type": "string"},
        "bottom_line": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"label": {"type": "string"}, "text": {"type": "string"}},
                "required": ["label", "text"],
            },
        },
        "event_watches": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "points": {"type": "array", "items": POINT_SCHEMA},
                    "taken_together": {"type": "string"},
                },
                "required": ["title", "points", "taken_together"],
            },
        },
        "themes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "heading": {"type": "string"},
                    "points": {"type": "array", "items": POINT_SCHEMA},
                    "taken_together": {"type": "string"},
                },
                "required": ["heading", "points", "taken_together"],
            },
        },
        "india_south_asia_pulse": {"type": "array", "items": POINT_SCHEMA},
        "india_taken_together": {"type": "string"},
        "also_making_news": {"type": "array", "items": POINT_SCHEMA},
        "watching_next": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"when": {"type": "string"}, "detail": {"type": "string"}},
                "required": ["when", "detail"],
            },
        },
        "market_rows": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "indicator": {"type": "string"},
                    "lens": {"type": "string"},
                    "level": {"type": "string"},
                    "move": {"type": "string"},
                    "driver": {"type": "string"},
                },
                "required": ["indicator", "lens", "level", "move", "driver"],
            },
        },
        "media_and_social": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"label": {"type": "string"}, "text": {"type": "string"}},
                "required": ["label", "text"],
            },
        },
        "theses_scorecard": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "debate": {"type": "string"},
                    "lean": {"type": "string"},
                    "moved_this_week": {"type": "string"},
                    "falsifier": {"type": "string"},
                },
                "required": ["debate", "lean", "moved_this_week", "falsifier"],
            },
        },
        "big_idea_decoded": {"type": "string"},
        "deep_dive_queue": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"title": {"type": "string"}, "pitch": {"type": "string"}},
                "required": ["title", "pitch"],
            },
        },
    },
    "required": [
        "date",
        "subtitle",
        "bottom_line",
        "event_watches",
        "themes",
        "india_south_asia_pulse",
        "also_making_news",
        "watching_next",
        "market_rows",
        "media_and_social",
        "theses_scorecard",
        "big_idea_decoded",
        "deep_dive_queue",
    ],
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

weekly_extra_inputs = (
    f"\n\n7 COMPETING THESES (INCLUDE ALL 7 IN `theses_scorecard`):\n{theses_str}\n\nDEEP-DIVE QUEUE:\n{dd_queue_str}"
    if edition in ("weekly", "sunday")
    else "\n\n(Daily edition: leave `theses_scorecard`, `big_idea_decoded`, and `deep_dive_queue` empty.)"
)

rewrite_feedback = ""
final_brief = ""
final_verify = None
final_stats = {}

for attempt in range(1, max_rewrites + 2):
    phase(f"2.{attempt} Structured Card Writer ({writer_model})")
    fb_block = f"\n\n=== SURGICAL FIXES REQUIRED (ATTEMPT {attempt}) ===\n{rewrite_feedback}" if rewrite_feedback else ""
    brief_data = await agent(
        f"""{OFFLINE_GUARD}

Follow this canonical skill strictly:
{skill_writer}

DATE: {run_date} | EDITION: {edition}

CURATED STAGE-1 STORY SHORTLIST (YOUR ONLY STORY SOURCE — EVERY POINT PRE-VETTED WITH CAUSE -> EFFECT):
{shortlist_json}

COMPACT MARKET & COMMODITY DATA (FOR `market_rows`):
{market_compact_str}
{weekly_extra_inputs}
{fb_block}

Fill the structured JSON 4-Part Story Card schema in simple, jargon-free English:
- Hard story budget: at most {"18 (target 12–17)" if edition in ("weekly", "sunday") else "14 (target 7–12)"} total story cards across all sections (event_watches + themes + india_south_asia_pulse + also_making_news).
- Section budgets: {"EXACTLY 4 plain-English takeaways in `bottom_line`; 8–12 rows in `market_rows` (explain what each move means in plain English, 18–45w in `driver`); 3–4 clear items in `media_and_social`; all 7 `theses_scorecard` rows using PLAIN-ENGLISH `lean` labels (NEVER write 'Leaning A' or 'Leaning B'!); `big_idea_decoded` 140–220w split into 2–3 short paragraphs; 4–6 dated items in `watching_next`; 3–4 plain-English `deep_dive_queue` pitches. Target total brief 3,500–5,500w (hard cap 6,500w)." if edition in ("weekly", "sunday") else "3–4 plain-English takeaways in `bottom_line`; 6–10 rows in `market_rows` (explain what each move means in plain English, 15–35w in `driver`); 2–4 clear items in `media_and_social`; 2–5 dated items in `watching_next`. Target total brief 1,600–2,600w (hard cap 3,200w)."}
- Card pacing: {"150–250w per card (hard cap 340w; headline <=22w, backstory 35–65w, what_happened 45–90w, why_it_matters 35–65w, what_happens_next 20–45w)." if edition in ("weekly", "sunday") else "Tight & punchy for a quick daily read: 95–160w per card (hard cap 220w; headline <=20w, backstory 20–40w, what_happened 30–60w, why_it_matters 20–40w, what_happens_next 15–30w)."}
- PLAIN ENGLISH FIRST: Replace specialist acronyms (LGFV, CGB, LPR, PBOC, CCDI, CMC, CSRC, MOFCOM, PLAAF, EEZ, NRTA, etc.) with plain English words—or explain any technical term clearly on first use. Ban opaque wire jargon ('asymmetric leverage', 'deflation gravity', 'inference moat', 'bifurcated state', etc.).
- NEVER combine 2 unrelated events into one card or use 'Simultaneously', 'Meanwhile', or 'Separately' inside `what_happened`.
- Do NOT include "Event Watch:", "The backstory:", "What happened:", "Why it matters:", or "What happens next:" prefixes inside JSON values (Python adds all labels and bolding automatically).
- Follow each story's verified `cause_to_effect` arrow strictly.""",
        schema=BRIEF_DATA_SCHEMA,
        role=f"Card Writer v{attempt} ({writer_model})",
        model=writer_model,
    )
    brief_data["date"] = run_date
    (staging_dir / "brief-data.json").write_text(json.dumps(brief_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Phase 2B: Deterministic Python Renderer & Mechanical Linter (0 tokens)
    phase(f"2B.{attempt} Deterministic Python Renderer & Linter")
    crit_lint, warn_lint, stats = render_brief.lint_brief_data(brief_data, edition)
    rendered_md = render_brief.render_markdown(brief_data, edition)
    (staging_dir / "brief-draft.md").write_text(rendered_md, encoding="utf-8")
    final_stats = stats
    log(
        f"Rendered v{attempt}: {stats['total_words']} words | {stats['total_points']} points | "
        f"max_pt={stats['max_point_words']}w | py_crit={len(crit_lint)} | py_warn={len(warn_lint)}"
    )

    # Phase 3: Reasoning Red-Team Verifier
    phase(f"3.{attempt} Reasoning Red-Team Verifier ({verifier_model})")
    lint_report = json.dumps({"stats": stats, "critical_lint_errors": crit_lint, "warnings": warn_lint}, indent=2)
    ver_res = await agent(
        f"""{OFFLINE_GUARD}

Follow this canonical skill strictly:
{skill_verify}

DATE: {run_date} | EDITION: {edition}

RENDERED BRIEF TO AUDIT:
{rendered_md}

DETERMINISTIC PYTHON LINT REPORT (EXACT COUNTS — ANY `critical_lint_errors` MUST TRIGGER `FAIL`):
{lint_report}

STAGE-1 CURATED SHORTLIST (GROUND TRUTH FOR STORIES, NAMES & CAUSE->EFFECT):
{shortlist_json}

COMPACT MARKET DATA (GROUND TRUTH FOR NUMBERS):
{market_compact_str}
{weekly_extra_inputs}

Execute all 6 checks (V1–V6). Be ruthless on causal economics (supply/demand direction, bond prices vs. yields), factual/numeric provenance, epistemic tags, Python critical lint errors, AND plain-English readability (reject >=3 unexplained acronyms or opaque analyst buzzwords, vague 'What happens next', or missing backstory for a cold reader). Do NOT strip true evergreen plain-English explanations! If PASS or FLAG (only allowed when Python `critical_lint_errors` is EMPTY and `unexplained_china_jargon` has <3 items), apply minor inline polish into `corrected_brief_markdown` and append the canonical verification footer line. If FAIL, list exact surgical fixes for the Card Writer in `critical_issues`.""",
        schema=VERIFY_SCHEMA,
        role=f"Reasoning Verifier v{attempt} ({verifier_model})",
        model=verifier_model,
    )

    # Hard code gates: never allow PASS/FLAG if Python linter failed OR >=3 unexplained jargon items remained
    jargon_items = list(ver_res.get("unexplained_china_jargon") or [])
    if crit_lint and ver_res["status"] in ("PASS", "FLAG"):
        ver_res["status"] = "FAIL"
        ver_res["critical_issues"] = list(crit_lint) + list(ver_res.get("critical_issues") or [])
    if len(jargon_items) >= 3 and ver_res["status"] in ("PASS", "FLAG"):
        ver_res["status"] = "FAIL"
        ver_res["critical_issues"] = list(ver_res.get("critical_issues") or []) + [
            f"Plain-English gate failed: {len(jargon_items)} unexplained acronyms/jargon terms found ({', '.join(jargon_items[:6])}). Replace with plain English or explain clearly on first use."
        ]

    final_verify = ver_res
    log(
        f"Verifier v{attempt}: STATUS={ver_res['status']} | checked={ver_res['claims_checked']} | "
        f"critical={len(ver_res['critical_issues'])} | minor={len(ver_res['minor_issues'])} | "
        f"jargon={len(ver_res['unexplained_china_jargon'])} | tone={ver_res['tone_score_out_of_10']}/10"
    )

    if ver_res["status"] in ("PASS", "FLAG"):
        final_brief = (ver_res.get("corrected_brief_markdown") or rendered_md).strip()
        break

    rewrite_feedback = "\n".join(
        f"- {c}" for c in (list(crit_lint) + list(ver_res["critical_issues"]) + list(ver_res["unexplained_china_jargon"]))
    )
    final_brief = rendered_md

brief_out.write_text(final_brief + "\n", encoding="utf-8")
verify_md_out.write_text(final_verify["verification_report_markdown"] + "\n", encoding="utf-8")
verify_json_out.write_text(
    json.dumps(
        {
            "date": run_date,
            "edition": edition,
            "status": final_verify["status"],
            "claims_checked": final_verify["claims_checked"],
            "critical_issues": final_verify["critical_issues"],
            "minor_issues": final_verify["minor_issues"],
            "unexplained_china_jargon": final_verify["unexplained_china_jargon"],
            "tone_score": final_verify["tone_score_out_of_10"],
            "word_count": render_brief.wc(final_brief),
            "render_stats": final_stats,
            "elapsed_s": round(time.monotonic() - t0, 1),
        },
        indent=2,
    ),
    encoding="utf-8",
)

log(f"WORKFLOW FINISHED in {time.monotonic()-t0:.1f}s | STATUS={final_verify['status']} | words={len(final_brief.split())} | saved={brief_out}")
