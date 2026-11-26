#!/usr/bin/env python3
"""
market-data-china.py — Diagnostic China Bonds, FX, Sector Barometers & Dual Commodity Snapshot.

Reads config/commodities-markets.json and pulls batched free yfinance history (3mo)
to compute latest close, 1D, 1W, 1M, and 3M changes, flagging significant moves (>2% 1D or >10% 1M).
Also lists web-searched physical/bond indicators (China 10Y/30Y CGB, iron ore, lithium, rare earths)
for Desk 09 to fill cleanly.

Usage:
    python3 scripts/market-data-china.py --json --out staging/2026-11-26-daily/market-data.json --md-out staging/2026-11-26-daily/market-data-summary.md
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import warnings

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
IST = timezone(timedelta(hours=5, minutes=30))


def pct(curr: float, prev: float) -> float | None:
    if prev is None or prev == 0:
        return None
    return round(((curr - prev) / prev) * 100.0, 2)


def main() -> int:
    ap = argparse.ArgumentParser(description="China-Tracker Diagnostic Markets & Dual Commodities Collector")
    ap.add_argument("--json", action="store_true", help="Print or save structured JSON")
    ap.add_argument("--out", type=str, default="", help="JSON output path")
    ap.add_argument("--md-out", type=str, default="", help="Markdown summary output path")
    args = ap.parse_args()

    try:
        import yfinance as yf
    except ImportError:
        print("ERROR: yfinance is not installed in this python3 environment.", file=sys.stderr)
        return 1

    cfg = json.loads((ROOT / "config" / "commodities-markets.json").read_text(encoding="utf-8"))
    d_thresh = cfg.get("alert_thresholds", {}).get("daily_pct", 2.0)
    m_thresh = cfg.get("alert_thresholds", {}).get("monthly_pct", 10.0)

    flat_specs = []
    for cat, items in cfg["yfinance_assets"].items():
        for it in items:
            row = dict(it)
            row["category"] = cat
            flat_specs.append(row)

    tickers = [x["ticker"] for x in flat_specs]
    now_ist = datetime.now(IST)

    data = yf.download(
        tickers=tickers,
        period="4mo",
        interval="1d",
        group_by="ticker",
        auto_adjust=False,
        progress=False,
        threads=True,
    )

    assets_out = []
    errors = []

    for spec in flat_specs:
        t = spec["ticker"]
        try:
            df = data[t] if len(tickers) > 1 else data
            closes = df["Close"].dropna()
            if len(closes) < 2:
                errors.append({"ticker": t, "name": spec["name"], "error": "insufficient history"})
                continue
            curr = float(closes.iloc[-1])
            curr_date = str(closes.index[-1].date())
            prev_1d = float(closes.iloc[-2])
            prev_1w = float(closes.iloc[-6]) if len(closes) >= 6 else float(closes.iloc[0])
            prev_1m = float(closes.iloc[-22]) if len(closes) >= 22 else float(closes.iloc[0])
            prev_3m = float(closes.iloc[-64]) if len(closes) >= 64 else float(closes.iloc[0])

            d1 = pct(curr, prev_1d)
            d1w = pct(curr, prev_1w)
            d1m = pct(curr, prev_1m)
            d3m = pct(curr, prev_3m)
            alert = bool(
                (d1 is not None and abs(d1) >= d_thresh)
                or (d1m is not None and abs(d1m) >= m_thresh)
            )
            assets_out.append({
                "ticker": t,
                "name": spec["name"],
                "category": spec["category"],
                "sector": spec.get("sector", ""),
                "role": spec.get("role", ""),
                "price": round(curr, 4),
                "date": curr_date,
                "delta_1d": d1,
                "delta_1w": d1w,
                "delta_1m": d1m,
                "delta_3m": d3m,
                "alert": alert,
            })
        except Exception as exc:
            errors.append({"ticker": t, "name": spec["name"], "error": str(exc)[:140]})

    payload = {
        "pulled_ist": now_ist.strftime("%Y-%m-%d %H:%M IST"),
        "asset_count": len(assets_out),
        "alert_count": sum(1 for a in assets_out if a["alert"]),
        "assets": assets_out,
        "web_searched_physical_indicators": cfg.get("web_searched_physical_indicators", []),
        "errors": errors,
    }

    if args.out:
        op = Path(args.out)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build clean Markdown diagnostic summary
    cat_titles = {
        "china_fx_and_rates_proxies": "A. China FX & Global Rates Context",
        "china_equity_benchmarks": "B. China Equity Benchmarks (Onshore vs. Offshore)",
        "china_sector_bellwethers": "C. China Sector Bellwethers (Economic X-Rays, Not Stock-Picking)",
        "china_buyer_commodities": "D. China as Dominant Buyer (Demand Barometers)",
        "china_supplier_proxies": "E. China as Dominant Supplier / Global Tech Spillover Proxies",
    }
    md = [
        f"# China Diagnostic Markets & Dual Commodities Snapshot",
        f"*Pulled: {payload['pulled_ist']} · {payload['asset_count']} assets · {payload['alert_count']} flagged alerts (>={d_thresh}% 1D or >={m_thresh}% 1M)*",
        "",
        "## Flagged Alerts (Require Causal WHY from Desk 09)",
        "| Asset | Category | Price | Date | 1D | 1W | 1M | 3M | Diagnostic Role |",
        "|---|---|---:|---|---:|---:|---:|---:|---|",
    ]
    alerts = [a for a in assets_out if a["alert"]]
    if not alerts:
        md.append("| *(No threshold alerts today)* | — | — | — | — | — | — | — | — |")
    else:
        for a in sorted(alerts, key=lambda x: abs(x["delta_1d"] or 0), reverse=True):
            md.append(
                f"| **{a['name']}** (`{a['ticker']}`) | {a['category']} | {a['price']} | {a['date']} | "
                f"{a['delta_1d']:+.2f}% | {a['delta_1w']:+.2f}% | {a['delta_1m']:+.2f}% | {a['delta_3m']:+.2f}% | {a['role']} |"
            )

    for cat, heading in cat_titles.items():
        rows = [a for a in assets_out if a["category"] == cat]
        md.extend(["", f"## {heading}", "| Asset | Price | Date | 1D | 1W | 1M | 3M | Diagnostic Role |", "|---|---:|---|---:|---:|---:|---:|---|"])
        for a in rows:
            flag = " ⚡" if a["alert"] else ""
            md.append(
                f"| **{a['name']}**{flag} (`{a['ticker']}`) | {a['price']} | {a['date']} | "
                f"{a['delta_1d']:+.2f}% | {a['delta_1w']:+.2f}% | {a['delta_1m']:+.2f}% | {a['delta_3m']:+.2f}% | {a['role']} |"
            )

    md.extend([
        "",
        "## F. Mandatory Web-Searched Physical & Bond Indicators (Desk 09 Must Verify)",
        "| Indicator | Category | Cadence | Why It Matters |",
        "|---|---|---|---|",
    ])
    for w in cfg.get("web_searched_physical_indicators", []):
        md.append(f"| **{w['name']}** | {w['category']} | {w['cadence']} | {w['why']} |")

    if errors:
        md.extend(["", "## Fetch Errors"])
        for e in errors:
            md.append(f"- `{e['ticker']}` ({e['name']}): {e['error']}")

    md_text = "\n".join(md) + "\n"
    if args.md_out:
        mp = Path(args.md_out)
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(md_text, encoding="utf-8")

    if args.json and not args.out:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"market-data-china.py OK: {payload['asset_count']} assets, {payload['alert_count']} alerts, {len(errors)} errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
