#!/usr/bin/env python3
"""
graph_ops.py — Single shared deterministic graph engine for China-Tracker.

Supports:
  - validate:       Schema, explainer, epistemic tag, dangling/duplicate edge, thesis & haystack integrity
  - open-triggers:  Export all open watches across nodes + competing theses
  - search <q>:     Fast full-text search across nodes, theses, archives, haystack & briefs
  - backup:         Lean timestamped backup of graph/ and state/ into backups/
  - recompute-meta: Recalculate quarterly-decayed edge weights, sync node top_edges, derive graph/meta.json

Usage:
    python3 scripts/graph_ops.py validate
    python3 scripts/graph_ops.py open-triggers --out staging/2026-11-26-daily/open-triggers.md
    python3 scripts/graph_ops.py search "He Weidong"
    python3 scripts/graph_ops.py backup --tag pre-update
    python3 scripts/graph_ops.py recompute-meta
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
import json
import math
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
GRAPH_DIR = ROOT / "graph"
NODES_DIR = GRAPH_DIR / "nodes"
THESES_DIR = GRAPH_DIR / "theses"
ARCHIVE_DIR = GRAPH_DIR / "archive"
EDGES_FILE = GRAPH_DIR / "edges.json"
META_FILE = GRAPH_DIR / "meta.json"
STATE_DIR = ROOT / "state"
BRIEFS_DIR = ROOT / "briefs"
BACKUPS_DIR = ROOT / "backups"

IST = timezone(timedelta(hours=5, minutes=30))

CANONICAL_EPISTEMICS = {
    "CONFIRMED_ACTION",
    "CORROBORATED_PATTERN",
    "REPORTED",
    "ALLEGED_NARRATIVE_OP",
}
CANONICAL_TRIGGER_STATUSES = {"watching", "active", "fired", "expired", "resolved"}
DIRECTNESS_MULT = {1: 2.5, 2: 1.5, 3: 1.0}


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def compute_edge_weight(activation_count: int, last_activated: str, directness: int, ref_date: date | None = None) -> float:
    ref = ref_date or date.today()
    try:
        dt = date.fromisoformat(last_activated[:10])
        days = max(0, (ref - dt).days)
    except Exception:
        days = 30
    freq = min(20, max(1, int(activation_count or 1)))
    recency = math.exp(-days / 60.0)
    mult = DIRECTNESS_MULT.get(int(directness or 2), 1.5)
    return round(min(10.0, freq * recency * mult), 2)


def cmd_backup(tag: str) -> int:
    stamp = datetime.now(IST).strftime("%Y-%m-%d_%H%M%S")
    dest = BACKUPS_DIR / f"{stamp}_{tag}"
    dest.mkdir(parents=True, exist_ok=True)
    if GRAPH_DIR.exists():
        shutil.copytree(GRAPH_DIR, dest / "graph", dirs_exist_ok=True)
    if STATE_DIR.exists():
        shutil.copytree(STATE_DIR, dest / "state", dirs_exist_ok=True)
    print(f"Backup saved: {dest}")
    return 0


def cmd_recompute_meta() -> int:
    nodes: dict[str, dict] = {}
    for fp in sorted(NODES_DIR.glob("*.json")):
        d = load_json(fp)
        nodes[d["id"]] = d

    edges_doc = load_json(EDGES_FILE, {"edges": []})
    edges = edges_doc.get("edges", [])

    # Deduplicate (from, to) keeping highest weight/latest activation, recompute quarterly weight
    seen: dict[tuple[str, str], dict] = {}
    for e in edges:
        frm, to = e.get("from"), e.get("to")
        if frm not in nodes or to not in nodes:
            continue
        w = compute_edge_weight(e.get("activation_count", 1), e.get("last_activated", date.today().isoformat()), e.get("directness", 2))
        e["weight"] = w
        key = (frm, to)
        if key not in seen or e["weight"] > seen[key]["weight"]:
            seen[key] = e

    clean_edges = sorted(seen.values(), key=lambda x: (-x["weight"], x["from"], x["to"]))
    save_json(EDGES_FILE, {"last_updated": date.today().isoformat(), "edges": clean_edges})

    # Sync top_edges (top 8 outgoing) + connection counts into nodes
    conn_counts = {nid: 0 for nid in nodes}
    outgoing: dict[str, list[dict]] = {nid: [] for nid in nodes}
    for e in clean_edges:
        conn_counts[e["from"]] += 1
        conn_counts[e["to"]] += 1
        outgoing[e["from"]].append({
            "to": e["to"],
            "type": e.get("type", "related"),
            "weight": e["weight"],
            "directness": e.get("directness", 2),
            "last_activated": e.get("last_activated", ""),
            "activation_count": e.get("activation_count", 1),
            "context": e.get("context", "")[:240],
        })

    type_counts: dict[str, int] = {}
    cluster_counts: dict[str, int] = {}
    open_triggers = 0
    for nid, node in nodes.items():
        node["top_edges"] = sorted(outgoing[nid], key=lambda x: -x["weight"])[:8]
        save_json(NODES_DIR / f"{nid}.json", node)
        t = node.get("type", "other")
        c = node.get("cluster", "other")
        type_counts[t] = type_counts.get(t, 0) + 1
        cluster_counts[c] = cluster_counts.get(c, 0) + 1
        for tp in node.get("active_triggers", []):
            if tp.get("status") in ("watching", "active"):
                open_triggers += 1

    theses_count = len(list(THESES_DIR.glob("*.json")))
    haystack = load_json(STATE_DIR / "haystack-clusters.json", {"clusters": []})
    briefs = [p for p in BRIEFS_DIR.glob("*.md") if not p.name.endswith("-verification.md")]

    meta = {
        "last_updated": date.today().isoformat(),
        "total_nodes": len(nodes),
        "total_edges": len(clean_edges),
        "total_theses": theses_count,
        "haystack_clusters": len(haystack.get("clusters", [])),
        "open_triggers": open_triggers,
        "briefs_generated": len(briefs),
        "node_types": dict(sorted(type_counts.items())),
        "clusters": dict(sorted(cluster_counts.items())),
        "layer_thresholds": {
            "layer_1_min_connections": 8,
            "layer_2_min_connections": 4,
            "layer_3_min_connections": 1,
        },
    }
    save_json(META_FILE, meta)
    print(f"Meta recomputed: {len(nodes)} nodes, {len(clean_edges)} edges, {theses_count} theses, {open_triggers} open triggers")
    return 0


def cmd_validate() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    nodes: dict[str, dict] = {}
    for fp in sorted(NODES_DIR.glob("*.json")):
        try:
            n = load_json(fp)
        except Exception as exc:
            errors.append(f"{fp.name}: invalid JSON ({exc})")
            continue
        nid = n.get("id")
        if nid != fp.stem:
            errors.append(f"{fp.name}: id '{nid}' != filename stem '{fp.stem}'")
        for req in ("id", "name", "type", "cluster", "plain_english_explainer", "summary", "last_updated"):
            if not n.get(req):
                errors.append(f"{fp.name}: missing required field '{req}'")
        if len(n.get("plain_english_explainer", "")) < 40:
            warnings.append(f"{fp.name}: plain_english_explainer looks too brief (<40 chars)")
        for tp in n.get("active_triggers", []):
            st = tp.get("status")
            if st not in CANONICAL_TRIGGER_STATUSES:
                errors.append(f"{fp.name}: non-canonical trigger status '{st}'")
        for sig in n.get("recent_signals", []):
            ep = sig.get("epistemic")
            if ep not in CANONICAL_EPISTEMICS:
                errors.append(f"{fp.name}: non-canonical epistemic tag '{ep}'")
        nodes[nid] = n

    edges_doc = load_json(EDGES_FILE, {"edges": []})
    seen_pairs: set[tuple[str, str]] = set()
    for e in edges_doc.get("edges", []):
        frm, to = e.get("from"), e.get("to")
        if frm not in nodes:
            errors.append(f"edges.json: dangling from='{frm}'")
        if to not in nodes:
            errors.append(f"edges.json: dangling to='{to}'")
        if (frm, to) in seen_pairs:
            errors.append(f"edges.json: duplicate edge {frm} -> {to}")
        seen_pairs.add((frm, to))

    for fp in sorted(THESES_DIR.glob("*.json")):
        th = load_json(fp)
        for req in ("id", "title", "camp_a", "camp_b", "current_lean", "summary", "falsifiers"):
            if not th.get(req):
                errors.append(f"theses/{fp.name}: missing '{req}'")
        for ln in th.get("linked_nodes", []):
            if ln not in nodes:
                warnings.append(f"theses/{fp.name}: linked_node '{ln}' not in graph/nodes/")

    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for w in warnings[:20]:
            print(f"  - {w}")
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors[:30]:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"VALIDATION PASSED: {len(nodes)} nodes, {len(edges_doc.get('edges', []))} edges, {len(list(THESES_DIR.glob('*.json')))} theses, 0 errors")
    return 0


def cmd_open_triggers(out_path: str) -> int:
    lines = ["# China-Tracker Open Watches & Triggers", f"*Exported: {date.today().isoformat()}*", ""]
    by_cluster: dict[str, list[str]] = {}
    total = 0
    for fp in sorted(NODES_DIR.glob("*.json")):
        n = load_json(fp)
        cl = n.get("cluster", "other")
        for tp in n.get("active_triggers", []):
            if tp.get("status") in ("watching", "active"):
                total += 1
                notes = [f"{k}: {v}" for k, v in tp.items() if k.startswith("note")]
                note_str = f" | {notes[-1]}" if notes else ""
                by_cluster.setdefault(cl, []).append(
                    f"- **[{n['id']}]** ({tp['status'].upper()}) {tp['condition']}{note_str}"
                )

    for cl, rows in sorted(by_cluster.items()):
        lines.append(f"## Cluster: {cl} ({len(rows)})")
        lines.extend(rows)
        lines.append("")

    lines.append("## Competing-Thesis Watch Summary")
    for fp in sorted(THESES_DIR.glob("*.json")):
        th = load_json(fp)
        lines.append(f"- **{th['id']}** (`{th.get('current_lean')}`): {th.get('summary','')}")

    text = "\n".join(lines) + "\n"
    if out_path:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        print(f"Exported {total} open triggers to {p}")
    else:
        print(text)
    return 0


def cmd_search(query: str) -> int:
    q = query.lower()
    hits = []
    targets = (
        list(NODES_DIR.glob("*.json"))
        + list(THESES_DIR.glob("*.json"))
        + list(ARCHIVE_DIR.glob("*.json"))
        + list(STATE_DIR.glob("*.json"))
        + list(BRIEFS_DIR.glob("*.md"))
    )
    for fp in sorted(targets):
        txt = fp.read_text(encoding="utf-8", errors="replace")
        for idx, line in enumerate(txt.splitlines(), 1):
            if q in line.lower():
                hits.append(f"{fp.relative_to(ROOT)}:{idx}: {line.strip()[:160]}")
                if len(hits) >= 40:
                    break
        if len(hits) >= 40:
            break
    if not hits:
        print(f"No matches for '{query}' across graph, archives, state, or briefs.")
        return 0
    print(f"Found {len(hits)} match(es) for '{query}':")
    for h in hits:
        print(f"  {h}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="China-Tracker Graph Engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("recompute-meta")
    p_trig = sub.add_parser("open-triggers")
    p_trig.add_argument("--out", default="")
    p_bk = sub.add_parser("backup")
    p_bk.add_argument("--tag", default="manual")
    p_s = sub.add_parser("search")
    p_s.add_argument("query")
    args = ap.parse_args()

    if args.cmd == "validate":
        return cmd_validate()
    if args.cmd == "recompute-meta":
        return cmd_recompute_meta()
    if args.cmd == "open-triggers":
        return cmd_open_triggers(args.out)
    if args.cmd == "backup":
        return cmd_backup(args.tag)
    if args.cmd == "search":
        return cmd_search(args.query)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
