#!/usr/bin/env python3
"""
render_brief.py — Deterministic JSON-to-Markdown Brief Renderer & Structural Linter (v4.0).

Replaces free-form markdown prompting with strict structured Story Cards:
  - Renders clean, scannable Daily or Weekly Economist briefs with zero bold-name soup.
  - Enforces mechanical word budgets, per-point caps (<=95w), core_story caps (<=30w),
    zero glue-word cramming ("Simultaneously,", "Meanwhile,", "Separately,"),
    specific market sector lenses, and required sections — deterministically in Python (0 tokens).

Can be imported by `agy-china-brief-workflow.py` OR run from CLI:
    python3 scripts/render_brief.py --in staging/.../brief-data.json --out briefs/...md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

GLUE_PATTERNS = [
    re.compile(r"(?:^|[.!?]\s+)(Simultaneously|Meanwhile|Separately),?\s+", re.I),
]

GENERIC_LENSES = {"sector", "commodity", "bond", "equity", "fx", "market", "rates"}


MD_PUNCT_RE = re.compile(r"^[|\-#*·_=]+$")


def wc(text: str) -> int:
    """Count real prose/data tokens while ignoring pure Markdown syntax tokens (pipes, rules, hashes)."""
    return sum(1 for tok in (text or "").split() if not MD_PUNCT_RE.match(tok))


def clean_inline(text: str) -> str:
    s = re.sub(r"\s+", " ", (text or "").strip())
    return s


def strip_excess_bold(text: str) -> str:
    """Remove bold clutter inside detail/impact prose so only the core story lead is bold."""
    return re.sub(r"\*\*([^*]+)\*\*", r"\1", text or "")


def ensure_period(text: str) -> str:
    s = clean_inline(strip_excess_bold(text))
    if not s:
        return ""
    # Do not append a second period when text ends with punctuation inside closing quotes/parens
    if re.search(r'[.!?]["\'\u201d\u2019)]*$', s):
        return s
    return s + "."


def clean_taken_together(text: str) -> str:
    s = clean_inline(strip_excess_bold(text))
    s = re.sub(r"^(?:Taken\s+together\s*[:,]\s*)+", "", s, flags=re.I)
    return ensure_period(s)


def render_point_bullet(point: dict) -> str:
    core = ensure_period(point.get("core_story", ""))
    details = ensure_period(point.get("details_and_names", ""))
    impact = ensure_period(point.get("impact", ""))

    parts = [f"- **{core}**"]
    if details:
        parts.append(details)
    if impact:
        parts.append(f"*Impact:* {impact}")
    return " ".join(parts)


def lint_brief_data(data: dict, edition: str) -> tuple[list[str], list[str], dict]:
    """
    Deterministic mechanical linter.
    Returns (critical_errors, warnings, stats).
    """
    critical: list[str] = []
    warnings: list[str] = []

    is_weekly = edition in ("weekly", "sunday")
    point_word_hard_cap = 100
    point_word_soft_cap = 85
    core_word_hard_cap = 32
    max_total_words = 3300 if is_weekly else 1850
    max_points = 17 if is_weekly else 16
    max_market_rows = 12 if is_weekly else 11

    bottom_line = data.get("bottom_line") or []
    if is_weekly:
        if len(bottom_line) != 4:
            critical.append(
                f"'The Week in 4 Lines' has {len(bottom_line)} bullets (must be exactly 4 to match the heading)."
            )
    else:
        if not (3 <= len(bottom_line) <= 4):
            warnings.append(f"Daily Bottom Line has {len(bottom_line)} bullets (target 3–4).")

    sections_to_check: list[tuple[str, list[dict]]] = []
    for ev in data.get("event_watches") or []:
        sections_to_check.append((f"Event Watch: {ev.get('title', 'Untitled')}", ev.get("points") or []))
    for th in data.get("themes") or []:
        sections_to_check.append((f"Theme: {th.get('heading', 'Untitled')}", th.get("points") or []))
    if data.get("also_making_news"):
        sections_to_check.append(("Also Making News", data.get("also_making_news") or []))
    if data.get("india_south_asia_pulse"):
        sections_to_check.append(("India–China & South Asia Pulse", data.get("india_south_asia_pulse") or []))

    total_points = 0
    max_point_words = 0

    for sec_name, pts in sections_to_check:
        if not pts:
            warnings.append(f"Section '{sec_name}' has 0 points.")
            continue
        for idx, pt in enumerate(pts, 1):
            total_points += 1
            core = clean_inline(pt.get("core_story", ""))
            details = clean_inline(pt.get("details_and_names", ""))
            impact = clean_inline(pt.get("impact", ""))
            cw, dw, iw = wc(core), wc(details), wc(impact)
            pw = cw + dw + iw
            max_point_words = max(max_point_words, pw)
            label = f"{sec_name} [point #{idx}]"

            if not core:
                critical.append(f"{label}: missing core_story.")
            elif cw > core_word_hard_cap:
                critical.append(f"{label}: core_story is {cw} words (max {core_word_hard_cap}) — tighten to 1 crisp sentence.")

            if not impact:
                critical.append(f"{label}: missing impact.")

            if pw > point_word_hard_cap:
                critical.append(
                    f"{label}: total point is {pw} words (hard cap {point_word_hard_cap}) — split into 2 separate points instead of clubbing."
                )
            elif pw > point_word_soft_cap:
                warnings.append(f"{label}: point is {pw} words (target <= {point_word_soft_cap}).")

            combined = f"{core} {details}"
            for pat in GLUE_PATTERNS:
                m = pat.search(combined)
                if m:
                    critical.append(
                        f"{label}: uses glue word '{m.group(1)}' to combine a second event — split into two separate points in points[]."
                    )

    if total_points == 0:
        critical.append("Brief contains 0 story points.")
    elif total_points > max_points:
        critical.append(
            f"Brief contains {total_points} story points (hard cap {max_points} for {edition}) — keep only the highest-impact points instead of padding."
        )

    # Check Markets Table
    mkt_rows = data.get("market_rows") or []
    if len(mkt_rows) < 5:
        warnings.append(f"Markets table has only {len(mkt_rows)} rows (expected 6–10).")
    elif len(mkt_rows) > max_market_rows:
        critical.append(
            f"Markets table has {len(mkt_rows)} rows (hard cap {max_market_rows} for {edition}) — keep only the highest-signal indicators."
        )
    for r in mkt_rows:
        lens = clean_inline(r.get("lens", ""))
        if lens.lower() in GENERIC_LENSES or not lens:
            critical.append(f"Market row '{r.get('indicator', '?')}' uses generic lens '{lens}' — must specify exact sector/role (e.g. 'Sector — Property').")

    media_items = data.get("media_and_social") or []
    if len(media_items) > 5:
        critical.append(f"Media & Social section has {len(media_items)} bullets (hard cap 5; target 3–4).")
    elif len(media_items) > 4:
        warnings.append(f"Media & Social section has {len(media_items)} bullets (target 3–4 crisp bullets).")

    # Check Weekly-specific required blocks
    if is_weekly:
        theses = data.get("theses_scorecard") or []
        if len(theses) != 7:
            critical.append(f"Weekly Competing Narrative Scorecard has {len(theses)} rows (must include all 7 theses).")
        if not clean_inline(data.get("big_idea_decoded", "")):
            critical.append("Weekly brief missing Section VI 'big_idea_decoded'.")

    rendered = render_markdown(data, edition)
    total_words = wc(rendered)
    if total_words > int(max_total_words * 1.10):
        critical.append(
            f"Total rendered brief is {total_words} words (hard cap {max_total_words}, +10% overflow ceiling {int(max_total_words * 1.10)}) — trim lower-priority points."
        )
    elif total_words > max_total_words:
        warnings.append(f"Total rendered brief is {total_words} words (slightly above {max_total_words} cap).")

    stats = {
        "total_words": total_words,
        "total_points": total_points,
        "max_point_words": max_point_words,
        "market_rows": len(mkt_rows),
        "critical_lint_count": len(critical),
        "warning_lint_count": len(warnings),
    }
    return critical, warnings, stats


def clean_event_title(title: str) -> str:
    return re.sub(r"^(?:Event\s+Watch\s*:\s*)+", "", clean_inline(title), flags=re.I)


def clean_watching_next(text: str) -> str:
    raw = (text or "").strip()
    if not raw:
        return ""
    # Normalize inline or multiline "- Item" lists into clean semicolon/dot separated clauses
    items = [clean_inline(strip_excess_bold(p)) for p in re.split(r"(?:^|\s+)-\s+", raw) if clean_inline(p)]
    return " · ".join(items) if len(items) > 1 else clean_inline(strip_excess_bold(raw))


def render_markdown(data: dict, edition: str, footer_line: str = "") -> str:
    is_weekly = edition in ("weekly", "sunday")
    run_date = data.get("date", "")
    subtitle = clean_inline(data.get("subtitle", ""))
    lines: list[str] = []

    if is_weekly:
        lines.append(f"# China Observatory Weekly Brief — Week Ending {run_date}")
        lines.append(f"*Weekly Structural Synthesis (Ready for Sunday Briefing) · {subtitle}*")
        lines.append("")
        lines.append("**The Week in 4 Lines:**")
    else:
        lines.append(f"# China Observatory Daily Brief — {run_date}")
        lines.append(f"*Last 24–36 hours · {subtitle}*")
        lines.append("")
        lines.append("**Bottom Line:**")

    for bl in data.get("bottom_line") or []:
        lbl = clean_inline(strip_excess_bold(bl.get("label", "")))
        txt = clean_inline(strip_excess_bold(bl.get("text", "")))
        if lbl and txt:
            lines.append(f"- **{lbl}:** {txt}")

    lines.extend(["", "---", ""])

    if is_weekly:
        # Section I: Big Event Watches (if any)
        evs = data.get("event_watches") or []
        if evs:
            lines.append("## I. Big Event Watches")
            lines.append("")
            for ev in evs:
                lines.append(f"### Event Watch: {clean_event_title(ev.get('title', ''))}")
                for pt in ev.get("points") or []:
                    lines.append(render_point_bullet(pt))
                tt = clean_taken_together(ev.get("taken_together", ""))
                if tt:
                    lines.append("")
                    lines.append(f"*Taken together:* {tt}")
                lines.append("")
            lines.extend(["---", ""])

        # Section II: The Week by Theme
        lines.append("## II. The Week by Theme")
        lines.append("")
        for th in data.get("themes") or []:
            lines.append(f"### {clean_inline(th.get('heading', ''))}")
            for pt in th.get("points") or []:
                lines.append(render_point_bullet(pt))
            tt = clean_taken_together(th.get("taken_together", ""))
            if tt:
                lines.append("")
                lines.append(f"*Taken together:* {tt}")
            lines.append("")

        # India & South Asia inside Section II (or guaranteed block)
        ind_pts = data.get("india_south_asia_pulse") or []
        if ind_pts:
            lines.append("### India–China & South Asia")
            for pt in ind_pts:
                lines.append(render_point_bullet(pt))
            ind_tt = clean_taken_together(data.get("india_taken_together", ""))
            if ind_tt:
                lines.append("")
                lines.append(f"*Taken together:* {ind_tt}")
            lines.append("")

        also = data.get("also_making_news") or []
        if also:
            lines.append("### Also Making News (Outside Core Themes)")
            for pt in also:
                lines.append(render_point_bullet(pt))
            lines.append("")

        lines.extend(["---", ""])

        # Section III: Competing Narrative Scorecard
        lines.append("## III. Competing Narrative Scorecard (7 Structural Debates)")
        lines.append("| Debate | Where It Leans | What Moved This Week (Plain English) | What Would Flip It |")
        lines.append("|---|---|---|---|")
        for row in data.get("theses_scorecard") or []:
            lines.append(
                f"| **{clean_inline(strip_excess_bold(row.get('debate', '')))}** "
                f"| {clean_inline(strip_excess_bold(row.get('lean', '')))} "
                f"| {clean_inline(strip_excess_bold(row.get('moved_this_week', '')))} "
                f"| {clean_inline(strip_excess_bold(row.get('falsifier', '')))} |"
            )
        lines.extend(["", "---", ""])

        # Section IV: Press & Social Pulse
        lines.append("## IV. How China Saw It vs. The World (Press & Social Pulse)")
        for item in data.get("media_and_social") or []:
            lbl = clean_inline(strip_excess_bold(item.get("label", "")))
            txt = clean_inline(strip_excess_bold(item.get("text", "")))
            if lbl and txt:
                lines.append(f"- **{lbl}:** {txt}")
        lines.extend(["", "---", ""])

        # Section V: Markets Table
        lines.append("## V. Markets, Bonds & Commodity Chokepoints (Weekly Scorecard)")
        lines.append("| Indicator / Sector / Commodity | Lens | Level | Move (1D / 1M) | Plain-English Driver & Signal |")
        lines.append("|---|---|---|---|---|")
        for r in data.get("market_rows") or []:
            lines.append(
                f"| **{clean_inline(strip_excess_bold(r.get('indicator', '')))}** "
                f"| {clean_inline(strip_excess_bold(r.get('lens', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('level', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('move', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('driver', '')))} |"
            )
        lines.extend(["", "---", ""])

        # Section VI: One Big Idea Decoded
        lines.append("## VI. One Big Idea Decoded (Plain English)")
        lines.append("")
        lines.append(clean_inline(data.get("big_idea_decoded", "")))
        lines.extend(["", "---", ""])

        # Section VII: Deep-Dive Queue
        dd = data.get("deep_dive_queue") or []
        if dd:
            lines.append("## VII. Deep-Dive Queue (For Your Pick)")
            for item in dd:
                lines.append(f"- **{clean_inline(strip_excess_bold(item.get('title', '')))}:** {clean_inline(strip_excess_bold(item.get('pitch', '')))}")
            lines.extend(["", "---"])
    else:
        # DAILY EDITION
        lines.append("## I. What Happened Today")
        lines.append("")
        for ev in data.get("event_watches") or []:
            lines.append(f"### Event Watch: {clean_event_title(ev.get('title', ''))}")
            for pt in ev.get("points") or []:
                lines.append(render_point_bullet(pt))
            tt = clean_taken_together(ev.get("taken_together", ""))
            if tt:
                lines.append("")
                lines.append(f"*Taken together:* {tt}")
            lines.append("")

        for th in data.get("themes") or []:
            lines.append(f"### {clean_inline(th.get('heading', ''))}")
            for pt in th.get("points") or []:
                lines.append(render_point_bullet(pt))
            tt = clean_taken_together(th.get("taken_together", ""))
            if tt:
                lines.append("")
                lines.append(f"*Taken together:* {tt}")
            lines.append("")

        also = data.get("also_making_news") or []
        if also:
            lines.append("### Also Making News")
            for pt in also:
                lines.append(render_point_bullet(pt))
            lines.append("")

        wn = clean_watching_next(data.get("watching_next", ""))
        if wn:
            lines.append(f"*Watching next:* {wn}")
            lines.append("")

        lines.extend(["---", ""])

        # Section II: India-China Pulse
        lines.append("## II. India–China & Neighborhood Pulse")
        for pt in data.get("india_south_asia_pulse") or []:
            lines.append(render_point_bullet(pt))
        lines.extend(["", "---", ""])

        # Section III: Vital Signs & Commodities
        lines.append("## III. China Vital Signs & Commodities")
        lines.append("| Indicator / Sector / Commodity | Lens | Level | Move (1D / 1M) | What Moved & What It Signals (Plain English) |")
        lines.append("|---|---|---|---|---|")
        for r in data.get("market_rows") or []:
            lines.append(
                f"| **{clean_inline(strip_excess_bold(r.get('indicator', '')))}** "
                f"| {clean_inline(strip_excess_bold(r.get('lens', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('level', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('move', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('driver', '')))} |"
            )
        lines.extend(["", "---", ""])

        # Section IV: Media Splits, Online Sentiment & Key Take
        lines.append("## IV. Media Splits, Online Sentiment & Key Take")
        for item in data.get("media_and_social") or []:
            lbl = clean_inline(strip_excess_bold(item.get("label", "")))
            txt = clean_inline(strip_excess_bold(item.get("text", "")))
            if lbl and txt:
                lines.append(f"- **{lbl}:** {txt}")
        lines.extend(["", "---"])

    if footer_line:
        lines.append(footer_line)
    else:
        lines.append("*Verified: pending Red-Team audit · Interactive graph & 7 competing theses in `viewer.html`.*")

    return "\n".join(lines).strip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Render & lint structured China-Tracker brief JSON")
    ap.add_argument("--in", dest="inp", required=True, help="Input brief JSON path")
    ap.add_argument("--edition", default="daily", choices=["daily", "weekly", "sunday"])
    ap.add_argument("--out", default="", help="Optional output markdown path")
    ap.add_argument("--footer", default="", help="Optional verification footer line")
    args = ap.parse_args()

    data = json.loads(Path(args.inp).read_text(encoding="utf-8"))
    crit, warns, stats = lint_brief_data(data, args.edition)
    md = render_markdown(data, args.edition, footer_line=args.footer)

    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(md, encoding="utf-8")

    print(json.dumps({"stats": stats, "critical": crit, "warnings": warns}, indent=2))
    return 1 if crit else 0


if __name__ == "__main__":
    raise SystemExit(main())
