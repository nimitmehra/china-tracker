#!/usr/bin/env bash
# ============================================================================
# China-Tracker — Antigravity (agy) Daily / Sunday Brief Orchestrator
# ============================================================================
# Runs the empirically-verified Pareto model stack (config/model-routing.json):
#   Step 0  (Python, 0x):       Lean graph backup + RSS/official/CDT/press
#                               pre-sweep + China bonds/FX/sectors/dual-commodity
#                               market snapshot + open-triggers export
#   Step 1  (Neon Low):         9 parallel blind live-search desks (7-of-9 tol)
#   Step 2  (Python + Neon Low):Single-mutator graph/thesis/haystack update via
#                               graph_ops.py + validate + budgets + viewer +
#                               compact_packet.py
#   Step 3-4 (Workflow v4.0):   Story Selector [inherit] -> Card Writer [inherit]
#                               -> Python Renderer/Linter (0x) -> Reasoning Verifier
#                               [inherit] (+ up to 2 surgical JSON self-correction loops)
#   Step 5  (Gated Publish):    Verifier-gated git commit/push + Telegram
#
# Usage:
#   runners/antigravity/run-china-brief-agy.sh [options]
#
# Options:
#   --date YYYY-MM-DD       Override date (default: today IST)
#   --edition daily|sunday  Override edition (default: Sunday -> sunday, else daily)
#   --desk-model MODEL      Research desk model (default: gemini-4-neon-low)
#   --graph-model MODEL     Graph update model (default: gemini-4-neon-low)
#   --writer-cli-model MDL  Brief workflow host/writer model (default: gemini-4-neon-medium)
#   --writer-model TIER     Workflow writer tier: inherit|flash (default: inherit)
#   --skip-preflight        Skip Step 0 network pulls (reuse existing staging files)
#   --skip-intel            Reuse existing staging/{date}-{edition}/desks/0*.md
#   --skip-graph            Skip Step 2 graph update (still runs compact_packet.py)
#   --publish               Git add/commit/push on PASS (or FLAG with --allow-flag-publish)
#   --allow-flag-publish    Allow publish when verifier returns STATUS=FLAG (default: 1)
#   --no-allow-flag-publish Require strict STATUS=PASS to publish
#   --notify                Deliver brief via scripts/deliver-brief.py (Telegram)
#   --dry-run               Print resolved config without executing
#   -h, --help              Show this help
# ============================================================================

if [ -z "${AGY_CAFFEINATED:-}" ] && command -v caffeinate >/dev/null 2>&1; then
  export AGY_CAFFEINATED=1
  exec caffeinate -i -s "$0" "$@"
fi

ulimit -n 65536 2>/dev/null || true

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIR="${DIR:-$(cd "$SCRIPT_DIR/../.." && pwd)}"
AGY="${AGY:-/Users/nimitmehra/.local/bin/agy}"
PYTHON="${PYTHON:-$(command -v python3)}"

DATE="${AGY_DATE:-$(TZ=Asia/Kolkata date +%Y-%m-%d)}"
# Daily runs every day Mon-Sun; Weekly is a separate brief invoked explicitly via --edition weekly (Sat 19:00 IST)
EDITION="${AGY_EDITION:-daily}"

# Empirically-verified Pareto defaults (evals/2026-11-26-pareto-eval/EVAL_REPORT.md)
DESK_MODEL="${AGY_DESK_MODEL:-gemini-4-neon-low}"
GRAPH_MODEL="${AGY_GRAPH_MODEL:-gemini-4-neon-low}"
WRITER_CLI_MODEL="${AGY_WRITER_CLI_MODEL:-gemini-4-neon-medium}"
WRITER_WORKFLOW_MODEL="${AGY_WRITER_MODEL:-inherit}"

DESK_EFFORT="${AGY_DESK_EFFORT:-low}"
GRAPH_EFFORT="${AGY_GRAPH_EFFORT:-low}"
WRITER_EFFORT="${AGY_WRITER_EFFORT:-medium}"

DESK_TIMEOUT="${AGY_DESK_TIMEOUT:-1500s}"
GRAPH_TIMEOUT="${AGY_GRAPH_TIMEOUT:-1200s}"
BRIEF_TIMEOUT="${AGY_BRIEF_TIMEOUT:-1200s}"
MAX_REWRITES="${AGY_MAX_REWRITES:-2}"

SKIP_PREFLIGHT="${AGY_SKIP_PREFLIGHT:-0}"
SKIP_INTEL="${AGY_SKIP_INTEL:-0}"
SKIP_GRAPH="${AGY_SKIP_GRAPH:-0}"
DO_PUBLISH="${AGY_PUBLISH:-0}"
ALLOW_FLAG_PUBLISH="${AGY_ALLOW_FLAG_PUBLISH:-1}"
DO_NOTIFY="${AGY_NOTIFY:-0}"
DRY_RUN=0

usage() {
  sed -n '18,38p' "$0" | sed 's/^# \{0,1\}//'
}

while [ $# -gt 0 ]; do
  case "$1" in
    --date)                  DATE="$2"; shift ;;
    --edition)               EDITION="$2"; shift ;;
    --desk-model)            DESK_MODEL="$2"; shift ;;
    --graph-model)           GRAPH_MODEL="$2"; shift ;;
    --writer-cli-model)      WRITER_CLI_MODEL="$2"; shift ;;
    --writer-model)          WRITER_WORKFLOW_MODEL="$2"; shift ;;
    --skip-preflight)        SKIP_PREFLIGHT=1 ;;
    --skip-intel)            SKIP_INTEL=1 ;;
    --skip-graph)            SKIP_GRAPH=1 ;;
    --publish)               DO_PUBLISH=1 ;;
    --allow-flag-publish)    ALLOW_FLAG_PUBLISH=1 ;;
    --no-allow-flag-publish) ALLOW_FLAG_PUBLISH=0 ;;
    --notify)                DO_NOTIFY=1 ;;
    --dry-run)               DRY_RUN=1 ;;
    -h|--help)               usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

case "$DATE" in
  [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) ;;
  *) echo "FATAL: --date must be YYYY-MM-DD (got '$DATE')" >&2; exit 2 ;;
esac
case "$EDITION" in
  daily|weekly|sunday) ;;
  *) echo "FATAL: --edition must be daily, weekly, or sunday (got '$EDITION')" >&2; exit 2 ;;
esac

HOURS="36"
DESK_WORD_CAP="1,400"
if [ "$EDITION" = "weekly" ] || [ "$EDITION" = "sunday" ]; then
  HOURS="168"
  DESK_WORD_CAP="2,200"
  BRIEF_TIMEOUT="${AGY_BRIEF_TIMEOUT:-2400s}"
fi

cd "$DIR" || { echo "FATAL: cannot cd to $DIR" >&2; exit 1; }

STAGING="$DIR/staging/$DATE-$EDITION"
DESKS_DIR="$STAGING/desks"
LOG="$DIR/logs/agy-china-$DATE-$EDITION.log"
mkdir -p "$DIR/logs" "$DESKS_DIR" "$DIR/briefs/verifications"

log() {
  printf '[%s] %s\n' "$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M:%S IST')" "$*" | tee -a "$LOG"
}

if [ "$DRY_RUN" = "1" ]; then
  cat <<EOF
DRY RUN — China-Tracker Antigravity Pipeline
  DIR            : $DIR
  AGY            : $AGY
  PYTHON         : $PYTHON
  DATE / EDITION : $DATE / $EDITION (lookback=${HOURS}h)
  STAGING        : $STAGING
  LOG            : $LOG
  MODELS         : desk=${DESK_MODEL:-effort:$DESK_EFFORT} | graph=${GRAPH_MODEL:-effort:$GRAPH_EFFORT} | writer=${WRITER_CLI_MODEL:-effort:$WRITER_EFFORT}
  WORKFLOW STACK : selector=inherit | writer=$WRITER_WORKFLOW_MODEL | verifier=inherit (v4.0, max_rewrites=$MAX_REWRITES)
  FLAGS          : skip_preflight=$SKIP_PREFLIGHT skip_intel=$SKIP_INTEL skip_graph=$SKIP_GRAPH
  PUBLISH/NOTIFY : publish=$DO_PUBLISH allow_flag_publish=$ALLOW_FLAG_PUBLISH notify=$DO_NOTIFY
EOF
  exit 0
fi

if [ ! -x "$AGY" ]; then
  log "FATAL: agy binary not found at $AGY"
  exit 1
fi

run_agy_stage() {
  local model_val="$1"
  local effort_val="$2"
  local timeout_val="$3"
  local stage_log="$4"
  local prompt_text="$5"

  local cmd=("$AGY" "--dangerously-skip-permissions" "--print-timeout" "$timeout_val")
  if [ -n "$model_val" ]; then
    cmd+=("--model" "$model_val")
  elif [ -n "$effort_val" ]; then
    cmd+=("--effort" "$effort_val")
  fi
  cmd+=("-p" "$prompt_text")

  "${cmd[@]}" > "$stage_log" 2>&1
  return $?
}

log "======================================================================"
log "=== China-Tracker Antigravity Pipeline — $DATE ($EDITION, ${HOURS}h) ==="
log "=== Stack: desks=${DESK_MODEL:-$DESK_EFFORT} | graph=${GRAPH_MODEL:-$GRAPH_EFFORT} | workflow(v4.0)=${WRITER_CLI_MODEL:-$WRITER_EFFORT}/$WRITER_WORKFLOW_MODEL (selector/writer/verify=inherit) ==="
log "======================================================================"

# ============================================================================
# Step 0: Deterministic Python Pre-Sweep (0 tokens)
# ============================================================================
if [ "$SKIP_PREFLIGHT" != "1" ]; then
  log "--- Step 0A: Lean graph backup ---"
  "$PYTHON" "$DIR/scripts/graph_ops.py" backup --tag "pre-${EDITION}-${DATE}" >> "$LOG" 2>&1 || \
    log "WARN: graph backup failed (non-fatal)"

  log "--- Step 0B: Pre-sweep feeds (lookback=${HOURS}h) ---"
  "$PYTHON" "$DIR/scripts/fetch-sources.py" --hours "$HOURS" --out "$STAGING/pre-sweep-feeds.md" >> "$LOG" 2>&1 || \
    log "WARN: fetch-sources.py failed (non-fatal; desks will use search_web)"

  log "--- Step 0C: China bonds, FX, sector barometers & dual commodities ---"
  "$PYTHON" "$DIR/scripts/market-data-china.py" --json --out "$STAGING/market-data.json" --md-out "$STAGING/market-data-summary.md" >> "$LOG" 2>&1 || \
    log "WARN: market-data-china.py failed (non-fatal; Desk 09 will verify via search)"

  log "--- Step 0D: Export open triggers & watches ---"
  "$PYTHON" "$DIR/scripts/graph_ops.py" open-triggers --out "$STAGING/open-triggers.md" >> "$LOG" 2>&1 || \
    log "WARN: open-triggers export failed (non-fatal)"
fi

# ============================================================================
# Step 1: 9 Parallel Blind Intel Desks (7-of-9 tolerance)
# Smart Weekly Mode:
#   - If EDITION=weekly and >=3 Daily Briefs exist in past 7 days:
#       Run ONE targeted Weekly Gap-Check agent (00-weekly-gap-check.md)
#       searching specifically for major China/neighbor/global-flashpoint
#       stories ABSENT from Mon-Sat's Daily Briefs + slow-burn weekly essays.
#       Do NOT copy all 9 raw Saturday desks (prevents Saturday recency bias).
#   - If EDITION=weekly and <3 Daily Briefs exist:
#       Automatically fall back to full independent 168h 9-desk sweep!
# ============================================================================
if [ "$EDITION" = "weekly" ] && [ "$SKIP_INTEL" != "1" ]; then
  WEEK_DAILY_COUNT=$("$PYTHON" -c "
from datetime import date, timedelta
from pathlib import Path
import sys
ref = date.fromisoformat(sys.argv[1])
root = Path(sys.argv[2])
cnt = sum(1 for i in range(7) if (root / 'briefs' / f'{(ref - timedelta(days=i)).isoformat()}-daily.md').exists())
print(cnt)
" "$DATE" "$DIR")
  if [ "$WEEK_DAILY_COUNT" -ge 3 ]; then
    log "--- Step 1 (Smart Weekly Gap-Check): Found $WEEK_DAILY_COUNT daily briefs in past 7 days — running targeted 7-day Gap-Check agent (preventing Saturday desk overweighting) ---"
    SKIP_INTEL=1
    GAP_LOG="$DIR/logs/agy-china-$DATE-$EDITION-00-weekly-gap-check.log"
    GAP_PROMPT="You are the China-Tracker Weekly Gap-Check Editor for the 7-day week ending $DATE. Read skills/_shared-contract.md, $STAGING/pre-sweep-feeds.md (especially 00-open-horizon-social), and all published Daily Briefs from the past 7 days in briefs/*-daily.md. Your ONLY job is to run targeted open-web searches across the FULL 7-day week to catch: (1) major China, Taiwan, neighbor-country, legal/antitrust, energy/climate, or global-flashpoint (Iran-US, Russia-Ukraine, DPRK) stories that were MISSED by the Mon-Sat Daily Briefs, and (2) slow-burn weekly reporting (Caixin deep pieces, Qiushi/Party journals, weekly Weibo/Reddit mood). Enforce the 4-Tier Epistemic Ladder, exact YYYY-MM-DD dates, and full plain-English backstory + names + impact for each item. Do NOT repeat stories already covered in the Daily Briefs unless there is a major multi-day shift. Stay <=1,800 words and write to $DESKS_DIR/00-weekly-gap-check.md. Do NOT edit graph/, state/, or briefs/."
    run_agy_stage "$DESK_MODEL" "$DESK_EFFORT" "$DESK_TIMEOUT" "$GAP_LOG" "$GAP_PROMPT" \
      && log "  ✓ Weekly Gap-Check done ($(wc -w < "$DESKS_DIR/00-weekly-gap-check.md" 2>/dev/null | tr -d ' ') words)" \
      || log "  WARN: Weekly Gap-Check failed (non-fatal; proceeding with Daily Briefs + 7-day graph signals)"
  else
    log "--- Step 1 (Weekly Fallback): Only $WEEK_DAILY_COUNT daily brief(s) found in past 7 days (<3) — running FULL independent 168h 9-desk check ---"
  fi
fi

if [ "$SKIP_INTEL" != "1" ]; then
  log "--- Step 1: Launching 9 parallel blind intelligence desks (model=$DESK_MODEL) ---"

  COMMON_RULES="Read skills/_shared-contract.md and skills/01-gather-desks.md first. Start from the 00-open-horizon-social section AND your desk section in $STAGING/pre-sweep-feeds.md, check $STAGING/open-triggers.md as a delta checklist ONLY (1 line if UNCHANGED), and check the latest brief in briefs/ to avoid rehashing unchanged stories. Spend >=50% of your searches on open-horizon queries WITHOUT existing graph entity names to catch brand-new China & regional headlines, global flashpoints with a China angle, and Reddit/X/Weibo social sentiment. Enforce the 4-Tier Epistemic Ladder, Body-First / Open-Syndication rule, Exact YYYY-MM-DD Publication Date rule, 6-Layer Pekingology/OSINT methodology, Claim-Falsification check, and Plain-English Mechanism + Impact context for all Chinese officials/organs/rules/metrics. Run \`python3 scripts/graph_ops.py search <phrase>\` before claiming anything is a 'first'/'record'/'new'. Stay strictly within <=$DESK_WORD_CAP words. Do NOT read other desks' outputs in $DESKS_DIR, do NOT touch sibling trackers, and do NOT edit graph/, state/, or briefs/."

  declare -a DESK_NAMES=(
    "01-ccp-politics-society"
    "02-domestic-economy-sectors"
    "03-ai-compute-semis"
    "04-hardtech-robotics-space"
    "05-pla-cmc-maritime"
    "06-china-wider-world"
    "07-india-china-direct"
    "08-pakistan-sasia-influence"
    "09-quant-markets-commodities"
  )
  declare -a DESK_SCOPES=(
    "Desk 01 (CCP, Greater China Politics, Legal & Social Contract): Xi Jinping & Politburo signals, provincial reshuffles, NEW CCDI moves (1 line only if unchanged), Hong Kong & Macau politics, Beijing Taiwan Affairs Office (TAO) stance, major Supreme People's Court / legal / state-institution moves (e.g. National Data Group), demographics/labor/censorship/Weibo-WeChat debates. Write to $DESKS_DIR/01-ccp-politics-society.md."
    "Desk 02 (Domestic Economy & Real-Economy Sectors): NBS macro prints, PBOC policy rates & LPR, MoF fiscal stimulus/bonds, property & LGFVs, manufacturing overcapacity/price wars, major antitrust/corporate rulings (SAMR/SPC), local consumption/stimulus experiments, energy/green-electricity market reform, Caixin/Yicai & foreign MNC China demand read-throughs. Write to $DESKS_DIR/02-domestic-economy-sectors.md."
    "Desk 03 (AI Models, Compute & Semiconductors): Practitioner-depth (with plain-English mechanism & impact!) coverage of DeepSeek, Qwen, Kimi/Moonshot, ByteDance Seed, Zhipu, MiniMax, Baidu, Tencent; open-weight releases/benchmarks/API pricing/enterprise AI ('digital employees'); Huawei Ascend, Alibaba T-Head, National Data Group, data-center power; SMIC, CXMT, YMTC, EDA/lithography; US/Dutch/JP export controls, cloud loopholes & Nvidia/ASML/TSMC spillovers + Reddit/tech-community buzz. Write to $DESKS_DIR/03-ai-compute-semis.md."
    "Desk 04 (Physical Hard Tech, Robotics, EVs, Space & Biotech): Practitioner-depth (with plain-English mechanism & impact!) coverage of robotics & automated heavy machinery, BYD/CATL solid-state/sodium-ion & global EV factories, Long March/reusable rockets/satellite constellations/Mars-lunar milestones, low-altitude economy/eVTOL, nuclear/quantum & Chinese biotech/pharma R&D leaps. Write to $DESKS_DIR/04-hardtech-robotics-space.md."
    "Desk 05 (PLA, CMC & Maritime Hard Power): Military posture ONLY — PLA modernization/Rocket Force/nuclear/drones, NEW CMC shifts & PLA Daily tells (1 line if unchanged), PLAN deployments in IOR & Western Pacific, Taiwan Strait military drills/sorties (Taiwan domestic politics belongs to Desk 06), South China Sea coercion/bullying & East China Sea patrols, distant-water fishing fleets & maritime militia. Write to $DESKS_DIR/05-pla-cmc-maritime.md."
    "Desk 06 (China & The Wider World — Taiwan Politics, Neighbors & Global Flashpoints): MANDATORY OWNER of (1) Taiwan domestic politics, elections (KMT/DPP/TPP) & cross-strait diplomatic alignment, AND (2) Global wars/flashpoints with a China angle (Iran-US conflict / Middle East / Hormuz oil & shadow-banking sanctions, Russia-Ukraine war, North Korea / Kim Jong-un, global climate/COP & energy diplomacy). NON-US QUOTA: >=50% MUST cover non-US theaters (Taiwan, Japan, South Korea, ASEAN, Australia, APEC, EU, Brazil/LatAm, Africa, Russia, Iran, DPRK) using local neighbor press for mirror deltas. Tag off-core shocks [EVENT-DRIVEN / OUTSIDE-CORE CANDIDATE]. Write to $DESKS_DIR/06-china-wider-world.md."
    "Desk 07 (India-China Direct & Supply-Chain Friction — GUARANTEED DAILY PULSE): Include a crisp top '## Daily India-China / Neighborhood Pulse' block (or explicitly state no new verified developments in window). Cover LAC posture/infra, PLAN & survey vessels in IOR, India-China trade deficit/anti-dumping/customs/visa/technician friction, pharma APIs/electronics/solar/rare-earth/machinery dependencies, MEA vs MFA mirror deltas. Write to $DESKS_DIR/07-india-china-direct.md."
    "Desk 08 (Pakistan/CPEC, South Asia & Shadow Influence Ops — GUARANTEED DAILY PULSE): Include a crisp top '## Daily India-China / Neighborhood Pulse' block (or explicitly state no new verified developments in window). Cover China-Pakistan arms/space/debt, CPEC NEW changes (1 line if unchanged), Bangladesh/Nepal/Sri Lanka/Myanmar/Maldives BRI & encirclement via local press, and Haystack shadow/influence/AI-deepfake ops. Write to $DESKS_DIR/08-pakistan-sasia-influence.md."
    "Desk 09 (Quant Markets, Bonds & Dual Commodities): Read $STAGING/market-data-summary.md and $STAGING/market-data.json first. Explain WHY (and what it means in plain English!) China 10Y/30Y CGB yields (paired with PBOC reverse repo & 1Y/5Y LPR), USD/CNY vs USD/CNH fixing gap, sector bellwethers (purely as economic X-rays, zero stock-picking), Buyer Commodities (copper, iron ore, oil/Iran-Hormuz/fuel-quota energy, soy, coal, LNG), and Supplier/Restricted Commodities (rare earths, Ga/Ge/Sb/W/graphite, lithium, polysilicon, urea, steel, APIs) moved—tracking active Chinese export controls & licensing delays. Write to $DESKS_DIR/09-quant-markets-commodities.md."
  )

  PIDS=()
  for i in "${!DESK_NAMES[@]}"; do
    dname="${DESK_NAMES[$i]}"
    dscope="${DESK_SCOPES[$i]}"
    dlog="$DIR/logs/agy-china-$DATE-$EDITION-desk-$dname.log"
    dprompt="You are China-Tracker intelligence desk $dname for $DATE ($EDITION edition, lookback ${HOURS}h). $COMMON_RULES Scope: $dscope"
    run_agy_stage "$DESK_MODEL" "$DESK_EFFORT" "$DESK_TIMEOUT" "$dlog" "$dprompt" &
    PIDS+=($!)
    sleep 2
  done

  FAILED_DESKS=0
  for i in "${!DESK_NAMES[@]}"; do
    dname="${DESK_NAMES[$i]}"
    wait "${PIDS[$i]}"
    rc=$?
    if [ "$rc" -ne 0 ] || [ ! -s "$DESKS_DIR/$dname.md" ]; then
      log "  WARN: Desk $dname failed (rc=$rc) or missing output"
      FAILED_DESKS=$((FAILED_DESKS + 1))
    else
      log "  ✓ Desk $dname done ($(wc -w < "$DESKS_DIR/$dname.md" | tr -d ' ') words)"
    fi
  done

  if [ "$FAILED_DESKS" -ge 3 ]; then
    log "FATAL: $FAILED_DESKS of 9 intelligence desks failed — aborting."
    exit 1
  fi
fi

# ============================================================================
# Step 2: Knowledge Graph, Thesis & Haystack Update (Single Mutator)
# ============================================================================
if [ "$SKIP_GRAPH" != "1" ]; then
  log "--- Step 2: Knowledge Graph, Thesis & Haystack Update (model=$GRAPH_MODEL) ---"
  LOG_2="$DIR/logs/agy-china-$DATE-$EDITION-2-graph.log"
  PROMPT_2="Read skills/_shared-contract.md and skills/02-update-graph.md and execute Step 2 for $DATE ($EDITION edition) using $DESKS_DIR/0*.md, $STAGING/market-data.json, $STAGING/market-data-summary.md, and $STAGING/open-triggers.md. Work strictly offline (zero web search). Take a backup first via \`python3 scripts/graph_ops.py backup --tag pre-update\`, mutate graph/ and state/ cleanly respecting the 4-Tier Epistemic Ladder, <=1,500-token node budgets, and plain_english_explainer preservation, run \`python3 scripts/graph_ops.py validate\`, \`python3 scripts/check_node_budgets.py\`, and \`python3 scripts/rebuild-viewer.py\`, and write $STAGING/graph-changelog.md with the full Trigger Point Review table. Do not write the brief or push."

  run_agy_stage "$GRAPH_MODEL" "$GRAPH_EFFORT" "$GRAPH_TIMEOUT" "$LOG_2" "$PROMPT_2" || {
    log "WARN: Step 2 graph update exited $? — validating and continuing to brief generation."
  }

  "$PYTHON" "$DIR/scripts/graph_ops.py" validate >> "$LOG" 2>&1 || log "WARN: graph_ops.py validate flagged issues"
  "$PYTHON" "$DIR/scripts/check_node_budgets.py" >> "$LOG" 2>&1 || log "WARN: check_node_budgets.py flagged warnings"
  "$PYTHON" "$DIR/scripts/rebuild-viewer.py" >> "$LOG" 2>&1 || log "WARN: rebuild-viewer.py failed (non-fatal)"
fi

# ============================================================================
# Step 2B: Deterministic Context Compaction -> substance-packet.json
# ============================================================================
log "--- Step 2B: Compacting ground-truth substance-packet.json ---"
"$PYTHON" "$DIR/scripts/compact_packet.py" --date "$DATE" --edition "$EDITION" >> "$LOG" 2>&1
if [ ! -s "$STAGING/substance-packet.json" ]; then
  log "FATAL: compact_packet.py failed to produce $STAGING/substance-packet.json"
  exit 1
fi

# ============================================================================
# Steps 3-4: v4.0 Structured Cards Workflow (Selector -> Writer -> Linter -> Verifier)
# ============================================================================
log "--- Steps 3-4: v4.0 Structured Cards Workflow (host=$WRITER_CLI_MODEL, writer=$WRITER_WORKFLOW_MODEL, timeout=$BRIEF_TIMEOUT) ---"
LOG_3="$DIR/logs/agy-china-$DATE-$EDITION-3-brief-workflow.log"

PROMPT_3="Run the \`run_workflow\` tool with ScriptPath=\"$DIR/runners/antigravity/agy-china-brief-workflow.py\", Description=\"China-Tracker CoS + Economist Brief + Red-Team Verifier ($DATE $EDITION)\", and Args={\"date\": \"$DATE\", \"edition\": \"$EDITION\", \"mode\": \"production\", \"writer_model\": \"$WRITER_WORKFLOW_MODEL\", \"max_rewrites\": $MAX_REWRITES}. Wait for the workflow to finish, then report final STATUS, word count, tone score, and file paths. Do not run shell commands or publish."

run_agy_stage "$WRITER_CLI_MODEL" "$WRITER_EFFORT" "$BRIEF_TIMEOUT" "$LOG_3" "$PROMPT_3"
EXIT_3=$?

BRIEF_FILE="$DIR/briefs/$DATE-$EDITION.md"
VERIFY_JSON="$DIR/briefs/verifications/$DATE-$EDITION.json"

if [ "$EXIT_3" -ne 0 ] || [ ! -s "$BRIEF_FILE" ] || [ ! -s "$VERIFY_JSON" ]; then
  log "FATAL: Brief workflow failed (exit=$EXIT_3) or outputs missing ($BRIEF_FILE, $VERIFY_JSON). See $LOG_3"
  exit 1
fi

VERIFY_STATUS=$("$PYTHON" -c "import json,sys; d=json.load(open(sys.argv[1])); print(d.get('status','UNKNOWN'))" "$VERIFY_JSON" 2>/dev/null || echo "UNKNOWN")
VERIFY_CRITICALS=$("$PYTHON" -c "import json,sys; d=json.load(open(sys.argv[1])); print(len(d.get('critical_issues') or []))" "$VERIFY_JSON" 2>/dev/null || echo "?")
BRIEF_WORDS=$(wc -w < "$BRIEF_FILE" | tr -d ' ')

log "✓ Brief ready: $BRIEF_FILE ($BRIEF_WORDS words) | Verifier: STATUS=$VERIFY_STATUS (criticals=$VERIFY_CRITICALS)"

# ============================================================================
# Step 5: Verifier-Gated Publish & Telegram Delivery
# ============================================================================
if [ "$VERIFY_STATUS" = "FAIL" ] || [ "$VERIFY_STATUS" = "UNKNOWN" ]; then
  log "GATE BLOCKED: Verifier returned STATUS=$VERIFY_STATUS (criticals=$VERIFY_CRITICALS). Skipping publish and delivery."
  exit 1
fi

if [ "$VERIFY_STATUS" = "FLAG" ] && [ "$ALLOW_FLAG_PUBLISH" != "1" ]; then
  log "GATE BLOCKED: STATUS=FLAG and ALLOW_FLAG_PUBLISH=$ALLOW_FLAG_PUBLISH. Skipping publish and delivery."
  exit 1
fi

if [ "$DO_PUBLISH" = "1" ]; then
  log "--- Step 5A: Rebuild viewer & publish to GitHub ---"
  "$PYTHON" "$DIR/scripts/graph_ops.py" validate >> "$LOG" 2>&1 || log "WARN: graph_ops.py validate flagged issues"
  "$PYTHON" "$DIR/scripts/check_node_budgets.py" >> "$LOG" 2>&1 || log "WARN: check_node_budgets.py flagged warnings"
  "$PYTHON" "$DIR/scripts/rebuild-viewer.py" >> "$LOG" 2>&1 || true
  git add graph/ state/ briefs/ viewer.html README.md PLAN.md >> "$LOG" 2>&1
  git commit -m "Brief $DATE ($EDITION, AGY, $VERIFY_STATUS)" >> "$LOG" 2>&1 || log "  (nothing to commit)"
  git pull --rebase --autostash origin main >> "$LOG" 2>&1 || log "  WARN: git pull --rebase failed (continuing to push)"
  git push origin main >> "$LOG" 2>&1 && log "  ✓ pushed to origin/main" || {
    sleep 5
    git push origin main >> "$LOG" 2>&1 && log "  ✓ pushed to origin/main (retry)" || log "  WARN: git push failed (non-fatal)"
  }
fi

if [ "$DO_NOTIFY" = "1" ]; then
  log "--- Step 5B: Deliver brief via Telegram ---"
  "$PYTHON" "$DIR/scripts/deliver-brief.py" --date "$DATE" --edition "$EDITION" --fallback-hivemind-creds >> "$LOG" 2>&1 \
    && log "  ✓ Telegram delivery completed" \
    || log "  WARN: deliver-brief.py failed (exit $?)"
fi

log "======================================================================"
log "=== China-Tracker AGY Pipeline COMPLETE ($DATE $EDITION) — $VERIFY_STATUS ==="
log "======================================================================"
exit 0
