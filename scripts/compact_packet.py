#!/usr/bin/env python3
"""
compact_packet.py — Deterministic context compactor for China-Tracker.

Compacts raw 9-desk staging dossiers, market-data.json, graph metadata, node plain-English
explainers, competing theses, and CoS reconciliation into a single crisp `substance-packet.json`
(~85-90% token reduction) consumed by the offline Brief Writer and Red-Team Verifier.

Usage:
    python3 scripts/compact_packet.py --date 2026-11-26 --edition daily
"""
from __future__ import annotations

import argparse
from datetime import date, timedelta
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def read_opt(path: Path, max_chars: int = 0) -> str:
    if not path.exists():
        return ""
    txt = path.read_text(encoding="utf-8", errors="replace")
    return txt[:max_chars] if max_chars and len(txt) > max_chars else txt


def compact_desk(path: Path, max_chars: int = 4000) -> str:
    txt = read_opt(path)
    if not txt or len(txt) <= max_chars:
        return txt
    parts = ["\n".join(txt.splitlines()[:3])]
    for sec in ("## Bottom Line", "## Daily India", "## A.", "## B.", "## C.", "## D.", "## E."):
        m = re.search(rf"({re.escape(sec)}[^\n]*\n[\s\S]*?)(?=\n## |\Z)", txt, re.I)
        if m:
            parts.append(m.group(1).strip()[:1400])
    return "\n\n".join(parts)[:max_chars]


def main() -> int:
    ap = argparse.ArgumentParser(description="Build compact ground-truth substance packet")
    ap.add_argument("--date", required=True)
    ap.add_argument("--edition", default="daily", choices=["daily", "weekly", "sunday"])
    args = ap.parse_args()

    staging = ROOT / "staging" / f"{args.date}-{args.edition}"
    staging.mkdir(parents=True, exist_ok=True)

    meta = json.loads(read_opt(ROOT / "graph" / "meta.json") or "{}")
    mkt_path = staging / "market-data.json"
    if not mkt_path.exists() and args.edition == "weekly":
        for alt in (f"{args.date}-daily", f"{args.date}-sunday"):
            cand = ROOT / "staging" / alt / "market-data.json"
            if cand.exists():
                mkt_path = cand
                break
    mkt_raw = read_opt(mkt_path)
    mkt_compact = {}
    if mkt_raw:
        md = json.loads(mkt_raw)
        mkt_compact = {
            "pulled_ist": md.get("pulled_ist"),
            "alerts": [a for a in md.get("assets", []) if a.get("alert")],
            "key_barometers": [
                {
                    "name": a["name"],
                    "ticker": a["ticker"],
                    "category": a["category"],
                    "price": a["price"],
                    "1d": a["delta_1d"],
                    "1m": a["delta_1m"],
                    "date": a["date"],
                }
                for a in md.get("assets", [])
            ],
            "errors": md.get("errors", []),
        }

    desks_dir = staging / "desks"
    if (not desks_dir.exists() or not list(desks_dir.glob("*.md"))) and args.edition in ("weekly", "daily"):
        for alt in (f"{args.date}-daily", f"{args.date}-sunday", f"{args.date}-weekly"):
            cand = ROOT / "staging" / alt / "desks"
            if cand.exists() and list(cand.glob("*.md")):
                desks_dir = cand
                break
    desk_digests = {}
    raw_bytes = 0
    if desks_dir.exists():
        # In weekly mode, cap single-day desk digests tighter so Saturday's raw dump
        # NEVER drowns out Monday-Friday's daily briefs and 7-day graph signals!
        cap = 4000 if args.edition == "daily" else 2200
        for fp in sorted(desks_dir.glob("*.md")):
            raw_bytes += fp.stat().st_size
            desk_digests[fp.stem] = compact_desk(fp, max_chars=cap)

    # For weekly edition, build a balanced 7-day timeline from:
    # (1) past 7 days' published Daily Briefs AND
    # (2) all verified graph node signals dated within the past 7 days (grouped Mon->Sun)
    weekly_daily_briefs = {}
    weekly_graph_signals_by_day: dict[str, list[dict]] = {}
    if args.edition == "weekly":
        ref_dt = date.fromisoformat(args.date)
        cutoff_7d = (ref_dt - timedelta(days=6)).isoformat()
        for offset in range(6, -1, -1):
            d_str = (ref_dt - timedelta(days=offset)).isoformat()
            bf = ROOT / "briefs" / f"{d_str}-daily.md"
            if bf.exists():
                weekly_daily_briefs[d_str] = read_opt(bf, max_chars=9000)

        for fp in sorted((ROOT / "graph" / "nodes").glob("*.json")):
            n = json.loads(fp.read_text(encoding="utf-8"))
            for sig in n.get("recent_signals", []):
                sd = (sig.get("date") or "")[:10]
                if cutoff_7d <= sd <= args.date:
                    weekly_graph_signals_by_day.setdefault(sd, []).append({
                        "node": n.get("name"),
                        "cluster": n.get("cluster"),
                        "epistemic": sig.get("epistemic"),
                        "significance": sig.get("significance"),
                        "headline": sig.get("headline"),
                    })
        weekly_graph_signals_by_day = dict(sorted(weekly_graph_signals_by_day.items()))

    cos_text = read_opt(staging / "cos-reconciliation.md", max_chars=14000)
    changelog_path = staging / "graph-changelog.md"
    if not changelog_path.exists() and args.edition in ("weekly", "daily"):
        for alt in (f"{args.date}-daily", f"{args.date}-sunday"):
            cand = ROOT / "staging" / alt / "graph-changelog.md"
            if cand.exists():
                changelog_path = cand
                break
    changelog_text = read_opt(changelog_path, max_chars=12000)
    active_corpus = (
        "\n".join(desk_digests.values())
        + "\n"
        + "\n".join(weekly_daily_briefs.values())
        + "\n"
        + changelog_text
        + "\n"
        + cos_text
    ).lower()

    # Collect compact node plain_english_explainers ONLY for nodes referenced in this run
    # (keeps packet compact and guarantees zero truncation while preserving 100% relevant explainers)
    explainers = {}
    for fp in sorted((ROOT / "graph" / "nodes").glob("*.json")):
        n = json.loads(fp.read_text(encoding="utf-8"))
        nid = n["id"]
        nname = (n.get("name") or "").lower()
        name_head = nname.split("(")[0].strip()
        if nid.lower() in active_corpus or (name_head and len(name_head) >= 4 and name_head in active_corpus):
            explainers[nid] = {
                "name": n.get("name"),
                "cluster": n.get("cluster"),
                "explainer": n.get("plain_english_explainer", ""),
                "status": (n.get("current") or {}).get("status", ""),
            }

    theses = []
    for fp in sorted((ROOT / "graph" / "theses").glob("*.json")):
        t = json.loads(fp.read_text(encoding="utf-8"))
        theses.append({
            "id": t["id"],
            "title": t["title"],
            "lean": t.get("current_lean"),
            "summary": t.get("summary", ""),
            "falsifiers": t.get("falsifiers", {}),
        })

    haystack = json.loads(read_opt(ROOT / "state" / "haystack-clusters.json") or '{"clusters":[]}')
    dd_queue = json.loads(read_opt(ROOT / "state" / "deep-dive-queue.json") or '{"queue":[]}')
    emerging = json.loads(read_opt(ROOT / "state" / "emerging-themes.json") or '{"themes":[]}')

    packet = {
        "date": args.date,
        "edition": args.edition,
        "graph_meta": meta,
        "graph_changelog": changelog_text,
        "market_data_compact": mkt_compact,
        "desk_digests": desk_digests,
        "theses": theses,
        "haystack_clusters": haystack.get("clusters", []),
        "emerging_themes": emerging.get("themes", []),
        "deep_dive_queue": dd_queue.get("queue", []),
        "node_explainers": explainers,
    }
    if weekly_daily_briefs:
        packet["weekly_daily_briefs"] = weekly_daily_briefs
    if weekly_graph_signals_by_day:
        packet["weekly_graph_signals_by_day"] = weekly_graph_signals_by_day
    if cos_text:
        packet["cos_reconciliation"] = cos_text

    out = staging / "substance-packet.json"
    out.write_text(json.dumps(packet, indent=2, ensure_ascii=False), encoding="utf-8")
    out_bytes = out.stat().st_size
    sig_days = len(weekly_graph_signals_by_day)
    print(f"Built {out} ({out_bytes/1024:.1f} KB from {raw_bytes/1024:.1f} KB raw desks | desks={len(desk_digests)}, daily_briefs={len(weekly_daily_briefs)}, graph_signal_days={sig_days}, explainers={len(explainers)}, emerging={len(packet['emerging_themes'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
