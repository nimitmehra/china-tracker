#!/usr/bin/env python3
"""
render_brief.py — Deterministic JSON-to-Markdown Plain-English Brief Renderer & Linter (v5.0).

Renders structured 4-Part Story Cards ({headline, backstory, what_happened, why_it_matters,
what_happens_next}) into clean, readable, jargon-free Daily or Weekly briefs:
  - Enforces all 4 card sections on every story (no walls of text, no assumed backstory).
  - Enforces comfortable Daily & Weekly pacing budgets without forcing telegraph compression.
  - Bans cryptic "Leaning A" / "Leaning B" labels in the Weekly 7-Debates table.
  - Flags glue-word cramming ("Simultaneously,", "Meanwhile,", "Separately,") and dense acronym clusters.

Can be imported by `agy-china-brief-workflow.py` OR run from CLI:
    python3 scripts/render_brief.py --in staging/.../brief-data.json --edition weekly --out briefs/...md
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re

GLUE_PATTERNS = [
    re.compile(r"(?:^|[.!?]\s+)(Simultaneously|Meanwhile|Separately),?\s+", re.I),
]

LEANING_AB_RE = re.compile(r"\bleaning\s+(?:toward\s+)?[ab]\b", re.I)

GENERIC_LENSES = {"sector", "commodity", "bond", "equity", "fx", "market", "rates"}

MD_PUNCT_RE = re.compile(r"^[|\-#*·_=]+$")

COMMON_ACRONYMS = {
    "US", "UK", "EU", "UN", "AI", "EV", "IPO", "CEO", "GDP", "USD", "RMB", "CNY",
    "HK", "INR", "FY", "PM", "FM", "TV", "IT", "PC", "3D", "4G", "5G", "GW", "MW",
    "IQ", "IMF", "ADB", "WTO", "WHO", "G7", "G20", "NATO", "NASA", "BBC", "NYT",
    "SCMP", "SEC", "DOJ", "FBI", "CIA", "ETF", "BYD", "CATL", "SMIC", "TSMC",
    "ASML", "NVDA", "FX", "IP", "FDI", "LNG", "OIL", "GAS", "CEO", "CFO", "API",
}
ACRONYM_RE = re.compile(r"\b[A-Z]{3,}\b")


def wc(text: str) -> int:
    """Count real prose/data tokens while ignoring pure Markdown syntax tokens (pipes, rules, hashes)."""
    return sum(1 for tok in (text or "").split() if not MD_PUNCT_RE.match(tok))


def clean_inline(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def clean_paragraphs(text: str) -> str:
    """Preserve intentional paragraph breaks (\\n\\n) while normalizing inline whitespace."""
    raw = (text or "").strip()
    if not raw:
        return ""
    paras = [clean_inline(p) for p in re.split(r"\n\s*\n", raw) if clean_inline(p)]
    return "\n\n".join(paras)


def strip_excess_bold(text: str) -> str:
    """Remove bold clutter inside card body text so only structural labels are bold."""
    return re.sub(r"\*\*([^*]+)\*\*", r"\1", text or "")


def strip_field_prefix(text: str, prefixes: tuple[str, ...]) -> str:
    s = clean_inline(strip_excess_bold(text))
    for p in prefixes:
        s = re.sub(rf"^(?:{p})\s*[:—-]\s*", "", s, flags=re.I)
    return s


def ensure_period(text: str) -> str:
    s = clean_inline(strip_excess_bold(text))
    if not s:
        return ""
    if re.search(r'[.!?]["\'\u201d\u2019)]*$', s):
        return s
    return s + "."


def format_human_date(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return f"{dt.strftime('%B')} {dt.day}, {dt.year}"
    except Exception:
        return date_str


def clean_event_title(title: str) -> str:
    return re.sub(r"^(?:Event\s+Watch\s*:\s*)+", "", clean_inline(title), flags=re.I)


def clean_taken_together(text: str) -> str:
    s = clean_inline(strip_excess_bold(text))
    s = re.sub(r"^(?:Taken\s+together\s*[:,]\s*|Bottom\s+line\s*[:,]\s*)+", "", s, flags=re.I)
    return ensure_period(s)


def render_story_card(point: dict, is_weekly: bool) -> list[str]:
    headline = clean_inline(strip_excess_bold(point.get("headline", ""))).rstrip(".")
    backstory = ensure_period(
        strip_field_prefix(point.get("backstory", ""), ("The backstory", "Backstory"))
    )
    what_happened = ensure_period(
        strip_field_prefix(
            point.get("what_happened", ""),
            ("What happened this week", "What happened today", "What happened"),
        )
    )
    why_it_matters = ensure_period(
        strip_field_prefix(
            point.get("why_it_matters", ""),
            ("Why it matters(?: \\(the impact\\))?", "Impact", "So what"),
        )
    )
    what_happens_next = ensure_period(
        strip_field_prefix(point.get("what_happens_next", ""), ("What happens next", "Next"))
    )

    happened_label = "What happened this week" if is_weekly else "What happened today"
    out = [f"#### {headline}"]
    if backstory:
        out.append(f"- **The backstory:** {backstory}")
    if what_happened:
        out.append(f"- **{happened_label}:** {what_happened}")
    if why_it_matters:
        out.append(f"- **Why it matters:** {why_it_matters}")
    if what_happens_next:
        out.append(f"- **What happens next:** {what_happens_next}")
    out.append("")
    return out


def render_watching_next(watching_next) -> list[str]:
    """Render watching_next cleanly whether provided as a list of {when, detail} or a raw string."""
    lines: list[str] = []
    if isinstance(watching_next, list):
        for item in watching_next:
            if isinstance(item, dict):
                when = clean_inline(strip_excess_bold(item.get("when", "")))
                detail = ensure_period(item.get("detail", ""))
                if when and detail:
                    lines.append(f"- **{when}:** {detail}")
                elif detail:
                    lines.append(f"- {detail}")
            elif isinstance(item, str) and clean_inline(item):
                lines.append(f"- {ensure_period(item)}")
    elif isinstance(watching_next, str) and watching_next.strip():
        raw_items = [
            clean_inline(strip_excess_bold(p))
            for p in re.split(r"(?:^|\n)\s*-\s+", watching_next.strip())
            if clean_inline(p)
        ]
        for it in raw_items:
            lines.append(f"- {ensure_period(it)}")
    return lines


def lint_brief_data(data: dict, edition: str) -> tuple[list[str], list[str], dict]:
    """
    Deterministic mechanical linter for v5.0 Plain-English 4-Part Story Cards.
    Returns (critical_errors, warnings, stats).
    """
    critical: list[str] = []
    warnings: list[str] = []

    is_weekly = edition in ("weekly", "sunday")
    headline_hard_cap = 28 if is_weekly else 26
    card_soft_cap = 280 if is_weekly else 185
    card_hard_cap = 340 if is_weekly else 220
    happened_hard_cap = 130 if is_weekly else 90
    max_total_words = 6500 if is_weekly else 3200
    max_points = 18 if is_weekly else 14
    max_market_rows = 12 if is_weekly else 11

    bottom_line = data.get("bottom_line") or []
    if is_weekly:
        if len(bottom_line) != 4:
            critical.append(
                f"'The Week in 4 Takeaways' has {len(bottom_line)} items (must be exactly 4 to match the heading)."
            )
    else:
        if not (3 <= len(bottom_line) <= 4):
            warnings.append(f"Daily Takeaways has {len(bottom_line)} items (target 3–4).")

    sections_to_check: list[tuple[str, list[dict]]] = []
    for ev in data.get("event_watches") or []:
        sections_to_check.append((f"Big Story: {ev.get('title', 'Untitled')}", ev.get("points") or []))
    for th in data.get("themes") or []:
        sections_to_check.append((f"Topic: {th.get('heading', 'Untitled')}", th.get("points") or []))
    if data.get("india_south_asia_pulse"):
        sections_to_check.append(("India, China & South Asia", data.get("india_south_asia_pulse") or []))
    if data.get("also_making_news"):
        sections_to_check.append(("Also Making News", data.get("also_making_news") or []))

    total_points = 0
    max_card_words = 0

    for sec_name, pts in sections_to_check:
        if not pts:
            warnings.append(f"Section '{sec_name}' has 0 story cards.")
            continue
        for idx, pt in enumerate(pts, 1):
            total_points += 1
            headline = clean_inline(pt.get("headline", ""))
            backstory = clean_inline(pt.get("backstory", ""))
            what_happened = clean_inline(pt.get("what_happened", ""))
            why_it_matters = clean_inline(pt.get("why_it_matters", ""))
            what_happens_next = clean_inline(pt.get("what_happens_next", ""))

            hw = wc(headline)
            bw = wc(backstory)
            whw = wc(what_happened)
            wmw = wc(why_it_matters)
            wnw = wc(what_happens_next)
            cw = hw + bw + whw + wmw + wnw
            max_card_words = max(max_card_words, cw)
            label = f"{sec_name} [card #{idx}]"

            if not headline:
                critical.append(f"{label}: missing headline.")
            elif hw > headline_hard_cap:
                critical.append(f"{label}: headline is {hw} words (max {headline_hard_cap}) — keep it to 1 crisp sentence.")

            if not backstory:
                critical.append(f"{label}: missing backstory — orient a cold reader with zero assumed context.")
            if not what_happened:
                critical.append(f"{label}: missing what_happened.")
            elif whw > happened_hard_cap:
                warnings.append(f"{label}: what_happened is {whw} words (target <= {happened_hard_cap - 15}) — trim bureaucratic clutter.")
            if not why_it_matters:
                critical.append(f"{label}: missing why_it_matters.")
            if not what_happens_next:
                critical.append(f"{label}: missing what_happens_next — name a concrete upcoming date, decision, or next step.")

            if cw > card_hard_cap:
                critical.append(
                    f"{label}: total card is {cw} words (hard cap {card_hard_cap} for {edition}) — tighten or split into 2 cards."
                )
            elif cw > card_soft_cap:
                warnings.append(f"{label}: card is {cw} words (target <= {card_soft_cap}).")

            for pat in GLUE_PATTERNS:
                m = pat.search(what_happened)
                if m:
                    critical.append(
                        f"{label}: uses glue word '{m.group(1)}' inside what_happened — split unrelated events into separate cards."
                    )

            card_text = f"{headline} {backstory} {what_happened} {why_it_matters} {what_happens_next}"
            specialist_acronyms = sorted(
                {tok for tok in ACRONYM_RE.findall(card_text) if tok not in COMMON_ACRONYMS}
            )
            if len(specialist_acronyms) >= 5:
                warnings.append(
                    f"{label}: high specialist-acronym density ({', '.join(specialist_acronyms[:6])}) — prefer plain English words."
                )

    if total_points == 0:
        critical.append("Brief contains 0 story cards.")
    elif total_points > max_points:
        critical.append(
            f"Brief contains {total_points} story cards (hard cap {max_points} for {edition}) — keep only the highest-impact stories."
        )

    # Check Markets Table
    mkt_rows = data.get("market_rows") or []
    if len(mkt_rows) < 5:
        warnings.append(f"Markets table has only {len(mkt_rows)} rows (expected 6–12).")
    elif len(mkt_rows) > max_market_rows:
        critical.append(
            f"Markets table has {len(mkt_rows)} rows (hard cap {max_market_rows} for {edition})."
        )
    for r in mkt_rows:
        lens = clean_inline(r.get("lens", ""))
        if lens and lens.lower() in GENERIC_LENSES:
            warnings.append(f"Market row '{r.get('indicator', '?')}' uses generic lens '{lens}' — explain what it tracks in plain English.")

    media_items = data.get("media_and_social") or []
    if len(media_items) > 5:
        critical.append(f"Inside China / Media section has {len(media_items)} items (hard cap 5; target 3–4).")
    elif len(media_items) > 4:
        warnings.append(f"Inside China / Media section has {len(media_items)} items (target 3–4).")

    # Check Weekly-specific required blocks
    if is_weekly:
        theses = data.get("theses_scorecard") or []
        if len(theses) != 7:
            critical.append(f"Weekly 7 Big Debates table has {len(theses)} rows (must include all 7).")
        for idx, row in enumerate(theses, 1):
            lean = clean_inline(row.get("lean", ""))
            if LEANING_AB_RE.search(lean):
                critical.append(
                    f"Debate #{idx} uses cryptic '{lean}' — spell out the actual plain-English side (e.g., 'Leaning: Stagnation')."
                )
        if not clean_paragraphs(data.get("big_idea_decoded", "")):
            critical.append("Weekly brief missing Section VI 'big_idea_decoded'.")

    rendered = render_markdown(data, edition)
    total_words = wc(rendered)
    if total_words > int(max_total_words * 1.10):
        critical.append(
            f"Total rendered brief is {total_words} words (hard cap {max_total_words}, +10% ceiling {int(max_total_words * 1.10)})."
        )
    elif total_words > max_total_words:
        warnings.append(f"Total rendered brief is {total_words} words (slightly above {max_total_words} target cap).")

    stats = {
        "total_words": total_words,
        "total_points": total_points,
        "max_point_words": max_card_words,
        "market_rows": len(mkt_rows),
        "critical_lint_count": len(critical),
        "warning_lint_count": len(warnings),
    }
    return critical, warnings, stats


def render_markdown(data: dict, edition: str, footer_line: str = "") -> str:
    is_weekly = edition in ("weekly", "sunday")
    run_date = data.get("date", "")
    human_date = format_human_date(run_date)
    subtitle = clean_inline(strip_excess_bold(data.get("subtitle", "")))
    lines: list[str] = []

    if is_weekly:
        lines.append(f"# China Weekly Brief — Week Ending {human_date}")
        sub = subtitle or "A plain-English recap of the week's biggest stories, why they matter, and what happens next."
        lines.append(f"*{sub}*")
        lines.extend(["", "---", ""])
        lines.append("## The Week in 4 Takeaways")
        lines.append("")
        for idx, bl in enumerate(data.get("bottom_line") or [], 1):
            lbl = clean_inline(strip_excess_bold(bl.get("label", ""))).rstrip(".:")
            txt = ensure_period(bl.get("text", ""))
            if lbl and txt:
                lines.append(f"{idx}. **{lbl}.** {txt}")
            elif txt:
                lines.append(f"{idx}. {txt}")
    else:
        lines.append(f"# China Daily Brief — {human_date}")
        sub = subtitle or "Last 24–36 hours — what happened, why it matters, and what happens next in plain English."
        lines.append(f"*{sub}*")
        lines.extend(["", "---", ""])
        lines.append("## Today's Takeaways")
        lines.append("")
        for idx, bl in enumerate(data.get("bottom_line") or [], 1):
            lbl = clean_inline(strip_excess_bold(bl.get("label", ""))).rstrip(".:")
            txt = ensure_period(bl.get("text", ""))
            if lbl and txt:
                lines.append(f"{idx}. **{lbl}.** {txt}")
            elif txt:
                lines.append(f"{idx}. {txt}")

    lines.extend(["", "---", ""])

    if is_weekly:
        # Section I: The Biggest Stories of the Week
        evs = data.get("event_watches") or []
        if evs:
            lines.append("## I. The Biggest Stories of the Week")
            lines.append("")
            for idx, ev in enumerate(evs, 1):
                lines.append(f"### {idx}. {clean_event_title(ev.get('title', ''))}")
                lines.append("")
                for pt in ev.get("points") or []:
                    lines.extend(render_story_card(pt, is_weekly=True))
                tt = clean_taken_together(ev.get("taken_together", ""))
                if tt and len(ev.get("points") or []) > 1:
                    lines.append(f"*Taken together:* {tt}")
                    lines.append("")
                if idx < len(evs):
                    lines.extend(["---", ""])
            lines.extend(["---", ""])

        # Section II: The Rest of the Week, by Topic
        lines.append("## II. The Rest of the Week, by Topic")
        lines.append("")
        theme_blocks: list[tuple[str, list[dict], str]] = []
        for th in data.get("themes") or []:
            theme_blocks.append(
                (clean_inline(th.get("heading", "")), th.get("points") or [], th.get("taken_together", ""))
            )
        ind_pts = data.get("india_south_asia_pulse") or []
        if ind_pts:
            theme_blocks.append(("India, China & South Asia", ind_pts, data.get("india_taken_together", "")))
        also = data.get("also_making_news") or []
        if also:
            theme_blocks.append(("Also Making News This Week", also, ""))

        for idx, (heading, pts, tt_raw) in enumerate(theme_blocks, 1):
            lines.append(f"### {heading}")
            lines.append("")
            for pt in pts:
                lines.extend(render_story_card(pt, is_weekly=True))
            tt = clean_taken_together(tt_raw)
            if tt and len(pts) > 1:
                lines.append(f"*Taken together:* {tt}")
                lines.append("")
            if idx < len(theme_blocks):
                lines.extend(["---", ""])

        lines.extend(["---", ""])

        # Section III: Inside China (Media, Internet & Everyday Life)
        lines.append("## III. Inside China: Media, Internet & Everyday Life")
        lines.append("")
        for item in data.get("media_and_social") or []:
            lbl = clean_inline(strip_excess_bold(item.get("label", ""))).rstrip(":")
            txt = ensure_period(item.get("text", ""))
            if lbl and txt:
                lines.append(f"- **{lbl}:** {txt}")
        lines.extend(["", "---", ""])

        # Section IV: Markets & Economy
        lines.append("## IV. Markets & Economy: What the Numbers Actually Mean")
        lines.append("")
        lines.append("*These indicators are tracked as a health check on China's economy and supply chains—not investment advice.*")
        lines.append("")
        lines.append("| What We're Watching | Current Level | Move (1D / 1W or 1M) | What Happened & What It Means in Plain English |")
        lines.append("|---|---|---|---|")
        for r in data.get("market_rows") or []:
            ind = clean_inline(strip_excess_bold(r.get("indicator", "")))
            lens = clean_inline(strip_excess_bold(r.get("lens", "")))
            label = f"**{ind}** *({lens})*" if lens and lens.lower() not in ind.lower() else f"**{ind}**"
            lines.append(
                f"| {label} "
                f"| {clean_inline(strip_excess_bold(r.get('level', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('move', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('driver', '')))} |"
            )
        lines.extend(["", "---", ""])

        # Section V: The 7 Big Debates About China
        lines.append("## V. The 7 Big Debates About China — Where Things Stand")
        lines.append("")
        lines.append("*Every week, we track seven long-running questions about China's future and note which side gained evidence this week.*")
        lines.append("")
        lines.append("| The Big Question | Where It Leans Right Now | What Shifted This Week | What Would Change Our Mind |")
        lines.append("|---|---|---|---|")
        for idx, row in enumerate(data.get("theses_scorecard") or [], 1):
            debate = clean_inline(strip_excess_bold(row.get("debate", "")))
            if not re.match(r"^\d+\.", debate):
                debate = f"{idx}. {debate}"
            lines.append(
                f"| **{debate}** "
                f"| **{clean_inline(strip_excess_bold(row.get('lean', '')))}** "
                f"| {clean_inline(strip_excess_bold(row.get('moved_this_week', '')))} "
                f"| {clean_inline(strip_excess_bold(row.get('falsifier', '')))} |"
            )
        lines.extend(["", "---", ""])

        # Section VI: The Big Picture
        lines.append("## VI. The Big Picture: One Idea to Remember")
        lines.append("")
        lines.append(clean_paragraphs(data.get("big_idea_decoded", "")))
        lines.extend(["", "---", ""])

        # Section VII: What to Watch Next Week
        wn_lines = render_watching_next(data.get("watching_next"))
        if wn_lines:
            lines.append("## VII. What to Watch Next Week (Key Upcoming Dates)")
            lines.append("")
            lines.extend(wn_lines)
            lines.extend(["", "---", ""])

        # Section VIII: Deep-Dive Topics
        dd = data.get("deep_dive_queue") or []
        if dd:
            lines.append("## VIII. Deep-Dive Topics (Pick Any to Explore Further)")
            lines.append("")
            for item in dd:
                title = clean_inline(strip_excess_bold(item.get("title", ""))).rstrip(":")
                pitch = ensure_period(item.get("pitch", ""))
                lines.append(f"- **{title}:** {pitch}")
            lines.extend(["", "---"])
    else:
        # DAILY EDITION
        lines.append("## I. What Happened Today")
        lines.append("")
        daily_blocks: list[tuple[str, list[dict], str]] = []
        for ev in data.get("event_watches") or []:
            daily_blocks.append(
                (clean_event_title(ev.get("title", "")), ev.get("points") or [], ev.get("taken_together", ""))
            )
        for th in data.get("themes") or []:
            daily_blocks.append(
                (clean_inline(th.get("heading", "")), th.get("points") or [], th.get("taken_together", ""))
            )
        also = data.get("also_making_news") or []
        if also:
            daily_blocks.append(("Also Making News", also, ""))

        for idx, (heading, pts, tt_raw) in enumerate(daily_blocks, 1):
            lines.append(f"### {heading}")
            lines.append("")
            for pt in pts:
                lines.extend(render_story_card(pt, is_weekly=False))
            tt = clean_taken_together(tt_raw)
            if tt and len(pts) > 1:
                lines.append(f"*Taken together:* {tt}")
                lines.append("")
            if idx < len(daily_blocks):
                lines.extend(["---", ""])

        lines.extend(["---", ""])

        # Section II: India, China & South Asia
        lines.append("## II. India, China & South Asia")
        lines.append("")
        for pt in data.get("india_south_asia_pulse") or []:
            lines.extend(render_story_card(pt, is_weekly=False))
        lines.extend(["---", ""])

        # Section III: Markets & Economy
        lines.append("## III. Markets & Economy: What the Numbers Actually Mean")
        lines.append("")
        lines.append("*Tracked as a health check on China's economy and supply chains—not investment advice.*")
        lines.append("")
        lines.append("| What We're Watching | Current Level | Move (1D / 1M) | What Happened & What It Means in Plain English |")
        lines.append("|---|---|---|---|")
        for r in data.get("market_rows") or []:
            ind = clean_inline(strip_excess_bold(r.get("indicator", "")))
            lens = clean_inline(strip_excess_bold(r.get("lens", "")))
            label = f"**{ind}** *({lens})*" if lens and lens.lower() not in ind.lower() else f"**{ind}**"
            lines.append(
                f"| {label} "
                f"| {clean_inline(strip_excess_bold(r.get('level', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('move', '')))} "
                f"| {clean_inline(strip_excess_bold(r.get('driver', '')))} |"
            )
        lines.extend(["", "---", ""])

        # Section IV: Inside China (Media, Internet & Sentiment)
        lines.append("## IV. Inside China: Media, Internet & Everyday Sentiment")
        lines.append("")
        for item in data.get("media_and_social") or []:
            lbl = clean_inline(strip_excess_bold(item.get("label", ""))).rstrip(":")
            txt = ensure_period(item.get("text", ""))
            if lbl and txt:
                lines.append(f"- **{lbl}:** {txt}")
        lines.extend(["", "---", ""])

        # Section V: What to Watch Next
        wn_lines = render_watching_next(data.get("watching_next"))
        if wn_lines:
            lines.append("## V. What to Watch Next")
            lines.append("")
            lines.extend(wn_lines)
            lines.extend(["", "---"])

    if footer_line:
        lines.append(footer_line)
    else:
        lines.append("*Verified: pending Red-Team & Plain-English audit · Interactive graph & 7 competing theses in `viewer.html`.*")

    return "\n".join(lines).strip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Render & lint structured v5.0 plain-English China-Tracker brief JSON")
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
