#!/usr/bin/env python3
"""
fetch-sources.py — Deterministic Step-0 RSS/Atom & FRED pre-sweep for China-Tracker.

Reads config/desks.json and config/commodities-markets.json, pulls official/open RSS feeds
and FRED macro CSVs in parallel, filters to the requested lookback window, and writes
clean UTC/IST timestamped entries with full summary/excerpt text (never bare headlines alone).

Usage:
    python3 scripts/fetch-sources.py --hours 36 --out staging/2026-11-26-daily/pre-sweep-feeds.md
    python3 scripts/fetch-sources.py --hours 168 --out staging/2026-11-29-sunday/pre-sweep-feeds.md
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import html
import io
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
IST = timezone(timedelta(hours=5, minutes=30))
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) ChinaTrackerFeedReader/2.0"


def strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_ts(raw: str | None) -> datetime | None:
    if not raw:
        return None
    s = raw.strip()
    try:
        dt = parsedate_to_datetime(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        pass
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def fetch_url(url: str, timeout: int = 15, retries: int = 2) -> bytes:
    last_exc = None
    for attempt in range(retries + 1):
        try:
            req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
            with urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except HTTPError as exc:
            last_exc = exc
            if exc.code == 429 and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    raise last_exc  # type: ignore[misc]


def fetch_rss_feed(feed: dict, cutoff_utc: datetime, max_items: int = 12) -> dict:
    name = feed["name"]
    url = feed["url"]
    limit = int(feed.get("max_items", max_items))
    keywords = [k.lower() for k in (feed.get("keywords") or [])]
    items = []
    error = None
    try:
        raw = fetch_url(url, timeout=15)
        root = ET.fromstring(raw)
        ns = {"atom": "http://www.w3.org/2005/Atom", "dc": "http://purl.org/dc/elements/1.1/"}

        entries = root.findall(".//item")
        is_atom = False
        if not entries:
            entries = root.findall(".//atom:entry", ns) or root.findall(".//{http://www.w3.org/2005/Atom}entry")
            is_atom = True

        for el in entries:
            if is_atom:
                title = strip_html(el.findtext("{http://www.w3.org/2005/Atom}title"))
                link_el = el.find("{http://www.w3.org/2005/Atom}link")
                link = link_el.attrib.get("href", "") if link_el is not None else ""
                pub_raw = (
                    el.findtext("{http://www.w3.org/2005/Atom}published")
                    or el.findtext("{http://www.w3.org/2005/Atom}updated")
                )
                desc = strip_html(
                    el.findtext("{http://www.w3.org/2005/Atom}summary")
                    or el.findtext("{http://www.w3.org/2005/Atom}content")
                )
            else:
                title = strip_html(el.findtext("title"))
                link = (el.findtext("link") or "").strip()
                pub_raw = (
                    el.findtext("pubDate")
                    or el.findtext("{http://purl.org/dc/elements/1.1/}date")
                    or el.findtext("updated")
                )
                desc = strip_html(
                    el.findtext("description")
                    or el.findtext("{http://purl.org/rss/1.0/modules/content/}encoded")
                )

            dt = parse_ts(pub_raw)
            if dt and dt < cutoff_utc:
                continue
            if not title:
                continue
            if keywords:
                hay = f"{title} {desc}".lower()
                if not any(kw in hay for kw in keywords):
                    continue
            items.append({
                "title": title,
                "link": link,
                "published_utc": dt.strftime("%Y-%m-%d %H:%M UTC") if dt else "unknown",
                "published_ist": dt.astimezone(IST).strftime("%Y-%m-%d %H:%M IST") if dt else "unknown",
                "excerpt": desc[:420] if desc and desc != title else "",
            })
            if len(items) >= limit:
                break
    except Exception as exc:
        error = str(exc)[:180]
    return {"name": name, "url": url, "items": items, "error": error}


def fetch_fred_series(series: dict) -> dict:
    sid = series["id"]
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
    try:
        raw = fetch_url(url, timeout=15).decode("utf-8", errors="replace")
        rows = [r for r in csv.reader(io.StringIO(raw)) if len(r) >= 2 and r[1] not in ("", ".")]
        if len(rows) >= 2:
            last_date, last_val = rows[-1][0], rows[-1][1]
            prev_date, prev_val = rows[-2][0], rows[-2][1] if len(rows) >= 3 else ("", "")
            return {
                "id": sid,
                "name": series["name"],
                "date": last_date,
                "value": last_val,
                "prev_date": prev_date,
                "prev_value": prev_val,
                "error": None,
            }
        return {"id": sid, "name": series["name"], "error": "empty CSV"}
    except Exception as exc:
        return {"id": sid, "name": series["name"], "error": str(exc)[:150]}


def main() -> int:
    ap = argparse.ArgumentParser(description="China-Tracker Step-0 Pre-Sweep Feed Collector")
    ap.add_argument("--hours", type=int, default=36, help="Lookback window in hours (default 36; use 168 for Sunday)")
    ap.add_argument("--out", type=str, default="", help="Output markdown path")
    ap.add_argument("--json-out", type=str, default="", help="Optional JSON output path")
    args = ap.parse_args()

    desks_cfg = json.loads((ROOT / "config" / "desks.json").read_text(encoding="utf-8"))
    mkt_cfg = json.loads((ROOT / "config" / "commodities-markets.json").read_text(encoding="utf-8"))

    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc.astimezone(IST)
    cutoff_utc = now_utc - timedelta(hours=args.hours)

    feed_jobs = []
    for f in desks_cfg.get("open_horizon_and_social_feeds", []):
        feed_jobs.append(("00-open-horizon-social", "Open-Horizon Breaking News & Social Sentiment Pulse", f))
    for d in desks_cfg["desks"]:
        for f in d.get("feeds", []):
            feed_jobs.append((d["id"], d["name"], f))

    results_by_desk: dict[str, list[dict]] = {"00-open-horizon-social": []}
    for d in desks_cfg["desks"]:
        results_by_desk[d["id"]] = []
    fred_results: list[dict] = []

    with ThreadPoolExecutor(max_workers=5) as pool:
        rss_futs = {pool.submit(fetch_rss_feed, f, cutoff_utc): (did, dname) for did, dname, f in feed_jobs}
        fred_futs = [pool.submit(fetch_fred_series, s) for s in mkt_cfg.get("fred_series", [])]

        for fut in as_completed(rss_futs):
            did, _ = rss_futs[fut]
            results_by_desk[did].append(fut.result())
        for fut in as_completed(fred_futs):
            fred_results.append(fut.result())

    lines = [
        f"# China-Tracker Step-0 Pre-Sweep Feeds",
        f"*Pulled: {now_ist.strftime('%Y-%m-%d %H:%M IST')} ({now_utc.strftime('%H:%M UTC')}) · Lookback: {args.hours}h*",
        "",
        "## Official Macro Series (FRED)",
        "| Series | Latest Date | Value | Prior | Status |",
        "|---|---|---|---|---|",
    ]
    for fr in sorted(fred_results, key=lambda x: x["id"]):
        if fr.get("error"):
            lines.append(f"| {fr['name']} (`{fr['id']}`) | — | — | — | Error: {fr['error']} |")
        else:
            lines.append(f"| {fr['name']} (`{fr['id']}`) | {fr['date']} | {fr['value']} | {fr.get('prev_value','')} ({fr.get('prev_date','')}) | OK |")

    total_items = 0
    total_ok = 0
    total_err = 0

    sections = [("00-open-horizon-social", "Open-Horizon Breaking News, Global Flashpoints & Social Sentiment (ALL DESKS READ FIRST)")] + [
        (d["id"], d["name"]) for d in desks_cfg["desks"]
    ]
    for did, dname in sections:
        lines.extend(["", f"## {did} — {dname}"])
        for res in results_by_desk[did]:
            if res["error"]:
                total_err += 1
                lines.append(f"- **{res['name']}:** *(feed error: {res['error']})*")
                continue
            total_ok += 1
            if not res["items"]:
                lines.append(f"- **{res['name']}:** 0 items within {args.hours}h window.")
                continue
            lines.append(f"### {res['name']} ({len(res['items'])} items)")
            for it in res["items"]:
                total_items += 1
                ex = f" — {it['excerpt']}" if it["excerpt"] else ""
                lines.append(f"- [{it['published_ist']}] **{it['title']}**{ex} ({it['link']})")

    md_text = "\n".join(lines) + "\n"
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md_text, encoding="utf-8")
        print(f"Wrote {out_path} ({total_items} items | {total_ok} feeds OK, {total_err} errors)")
    else:
        print(md_text)

    if args.json_out:
        jp = Path(args.json_out)
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(
            json.dumps(
                {
                    "pulled_ist": now_ist.isoformat(),
                    "hours": args.hours,
                    "fred": fred_results,
                    "desks": results_by_desk,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
