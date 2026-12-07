#!/usr/bin/env python3
"""
deliver-brief.py — Deliver China-Tracker daily/sunday brief via Telegram.

Reads credentials from China-Tracker/telegram_bot_token.txt & telegram_chat_id.txt
(or optional --fallback-hivemind-creds if you want to route through the HiveMind bot
until a dedicated China-Tracker bot token is created).

Usage:
    python3 scripts/deliver-brief.py --date 2026-11-26 --edition daily --dry-run
    python3 scripts/deliver-brief.py --date 2026-11-26 --edition daily
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import uuid
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
GITHUB_BRIEF_URL_TEMPLATE = (
    "https://github.com/nimitmehra/china-tracker/blob/main/briefs/{date}-{edition}.md"
)
GITHUB_VIEWER_URL = "https://nimitmehra.com/china-tracker/viewer.html"


def read_cred(path: Path) -> str | None:
    if not path.exists():
        return None
    val = path.read_text(encoding="utf-8").strip()
    return val or None


def _truncate_clean(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return cut + "…"


def build_summary(brief_text: str, date_str: str, edition: str) -> str:
    title = f"China Observatory Brief — {date_str} ({edition.title()})"
    m_bl = re.search(
        r"(?:##\s+(?:The Week in 4 Takeaways|Today's Takeaways|(?:1\.\s+)?The Week in China)|\*\*The Week in 4 Lines:?\*\*|\*\*The Week in China:?\*\*|\*\*Bottom Line:?\*\*)\s*\n+([\s\S]+?)(?=\n---|\n##\s)",
        brief_text,
    )
    bottom_line = m_bl.group(1).strip() if m_bl else ""
    m_ind = re.search(
        r"##+ (?:II\.\s+)?India[,–-]\s*China[^\n]*\n+([\s\S]+?)(?=\n---|\n##\s|\n###\s)",
        brief_text,
    )
    ind_raw = m_ind.group(1).strip() if m_ind else ""
    # For v5.0 4-part story cards, extract crisp headlines for Telegram summary so it stays scannable
    ind_headlines = re.findall(r"^####\s+(.+)$", ind_raw, flags=re.M)
    ind_pulse = "\n".join(f"- {h.strip()}" for h in ind_headlines) if ind_headlines else ind_raw

    m_sig = re.search(r"\*\*The Signal You Might Miss:[^\n]*\*\*\s*\n+([\s\S]+?)(?=\n\*\*|\n---|\Z)", brief_text)
    sig = m_sig.group(1).strip() if m_sig else ""

    parts = [title, ""]
    if bottom_line:
        label = "THE WEEK IN 4 TAKEAWAYS:" if edition in ("weekly", "sunday") else "TODAY'S TAKEAWAYS:"
        parts.extend([label, _truncate_clean(re.sub(r"\*\*", "", bottom_line), 1700), ""])
    if ind_pulse:
        parts.extend(["INDIA, CHINA & SOUTH ASIA:", _truncate_clean(re.sub(r"\*\*", "", ind_pulse), 900), ""])
    if sig:
        parts.extend(["SIGNAL YOU MIGHT MISS:", _truncate_clean(re.sub(r"\*\*", "", sig), 700), ""])
    github_url = GITHUB_BRIEF_URL_TEMPLATE.format(date=date_str, edition=edition)
    parts.append(f"Full brief (GitHub): {github_url}")
    parts.append(f"Graph viewer: {GITHUB_VIEWER_URL}")
    parts.append("Full plain-English brief attached (.md).")
    return _truncate_clean("\n".join(parts), 3900)


def send_text(token: str, chat_id: str, text: str) -> dict:
    data = urlencode({"chat_id": chat_id, "text": text}).encode("utf-8")
    req = Request(f"https://api.telegram.org/bot{token}/sendMessage", data=data, method="POST")
    with urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_doc(token: str, chat_id: str, filepath: Path, caption: str = "") -> dict:
    boundary = f"----ChinaTracker{uuid.uuid4().hex}"
    parts = [
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption[:900]}\r\n".encode(),
        (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{filepath.name}\"\r\n"
            f"Content-Type: text/markdown\r\n\r\n"
        ).encode()
        + filepath.read_bytes()
        + b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ]
    req = Request(
        f"https://api.telegram.org/bot{token}/sendDocument",
        data=b"".join(parts),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--edition", default="daily", choices=["daily", "weekly", "sunday"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--fallback-hivemind-creds", action="store_true")
    args = ap.parse_args()

    brief_path = ROOT / "briefs" / f"{args.date}-{args.edition}.md"
    if not brief_path.exists():
        print(f"ERROR: Brief not found at {brief_path}", file=sys.stderr)
        return 1

    summary = build_summary(brief_path.read_text(encoding="utf-8"), args.date, args.edition)
    if args.dry_run:
        print("=== DRY RUN TELEGRAM PAYLOAD ===\n" + summary)
        return 0

    token = read_cred(ROOT / "telegram_bot_token.txt")
    chat_id = read_cred(ROOT / "telegram_chat_id.txt")
    if (not token or not chat_id) and args.fallback_hivemind_creds:
        hm = ROOT.parent / "hive-mind"
        token = token or read_cred(hm / "telegram_bot_token.txt")
        chat_id = chat_id or read_cred(hm / "telegram_chat_id.txt")

    if not token or not chat_id:
        print("Credentials missing: create China-Tracker/telegram_bot_token.txt and telegram_chat_id.txt (or pass --fallback-hivemind-creds).", file=sys.stderr)
        return 2

    r1 = send_text(token, chat_id, summary)
    r2 = send_doc(token, chat_id, brief_path, caption=f"China Observatory Brief — {args.date} ({args.edition})")
    print(f"Telegram sent: text_ok={r1.get('ok')} doc_ok={r2.get('ok')}")
    return 0 if (r1.get("ok") and r2.get("ok")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
