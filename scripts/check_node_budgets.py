#!/usr/bin/env python3
"""
check_node_budgets.py — Enforce bounded hot-tier token cap per graph node (<= 1,500 tokens).

Uses standard conservative ~3.8 chars/token approximation (zero external dependencies).
Soft warn at 1,400 tokens; hard fail at 1,650 tokens unless node sets "budget_override": true.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
NODES_DIR = ROOT / "graph" / "nodes"
SOFT_WARN = 1400
HARD_CAP = 1650


def est_tokens(text: str) -> int:
    return max(1, int(len(text) / 3.8))


def main() -> int:
    files = sorted(NODES_DIR.glob("*.json"))
    if not files:
        print("No node files found.")
        return 0

    total_tok = 0
    warns = []
    fails = []
    max_node = ("", 0)

    for fp in files:
        raw = fp.read_text(encoding="utf-8")
        tok = est_tokens(raw)
        total_tok += tok
        if tok > max_node[1]:
            max_node = (fp.stem, tok)
        data = json.loads(raw)
        override = bool(data.get("budget_override", False))
        if tok > HARD_CAP and not override:
            fails.append((fp.stem, tok))
        elif tok > SOFT_WARN:
            warns.append((fp.stem, tok))

    avg_tok = total_tok // len(files)
    print(f"Node Budget Audit: {len(files)} nodes | total ~{total_tok:,} tok | avg ~{avg_tok} tok | max {max_node[0]} (~{max_node[1]} tok)")
    for nid, tok in warns:
        print(f"  WARN: {nid} ~{tok} tokens (target <= 1,500)")
    for nid, tok in fails:
        print(f"  FAIL: {nid} ~{tok} tokens exceeds hard cap {HARD_CAP}", file=sys.stderr)

    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
