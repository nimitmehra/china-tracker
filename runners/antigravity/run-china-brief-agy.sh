#!/usr/bin/env bash
set -euo pipefail

# run-china-brief-agy.sh — End-to-end daily/sunday launcher for China-Tracker
# Runs Step 0 deterministic Python pre-sweep, prepares staging, and prints or launches
# the Antigravity workflow + post-run validation & Telegram delivery.

REPO="/Users/nimitmehra/manus/China-Tracker"
cd "$REPO"

RUN_DATE="${1:-$(date +%Y-%m-%d)}"
DOW="$(date +%u)" # 7 = Sunday
DEFAULT_EDITION="daily"
if [ "$DOW" = "7" ]; then
  DEFAULT_EDITION="sunday"
fi
EDITION="${2:-$DEFAULT_EDITION}"
HOURS="36"
if [ "$EDITION" = "sunday" ]; then
  HOURS="168"
fi

STAGING="staging/${RUN_DATE}-${EDITION}"
mkdir -p "$STAGING/desks" logs

echo "[China-Tracker] Step 0 pre-sweep: date=${RUN_DATE} edition=${EDITION} lookback=${HOURS}h"
python3 scripts/fetch-sources.py --hours "$HOURS" --out "$STAGING/pre-sweep-feeds.md"
python3 scripts/market-data-china.py --json --out "$STAGING/market-data.json" --md-out "$STAGING/market-data-summary.md"
python3 scripts/graph_ops.py open-triggers --out "$STAGING/open-triggers.md"

echo "[China-Tracker] Step 0 complete. Next:"
echo "  1) Run parallel 9-desk sweep + CoS + Graph Update + Economist Brief + Verifier via Antigravity or Claude Code (/china-brief)."
echo "  2) Validate & publish:"
echo "     python3 scripts/graph_ops.py validate && python3 scripts/check_node_budgets.py && python3 scripts/rebuild-viewer.py"
echo "     python3 scripts/deliver-brief.py --date ${RUN_DATE} --edition ${EDITION}"
