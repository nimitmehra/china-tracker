# Shared Intelligence Contract (`_shared-contract.md`)

> **Applies to every stage, every desk, and every runner/model executing `China-Tracker`.**
> This contract is 100% model-agnostic. Whether executed by Antigravity, Claude Code, Codex, or a future 2027 model, every handoff MUST conform to these exact rules.

---

## 1. The 4-Tier Epistemic Ladder (Non-Negotiable)

Tags flow untouched from **Desks → CoS Reconcile → Graph Update → Brief Writer → Red-Team Verifier**. **No downstream stage may ever upgrade a tag.**

| Tag | Verification Bar | Graph Weight Impact | Trigger Eligibility | Brief Prose Standard |
|---|---|---|---|---|
| `CONFIRMED_ACTION` | 2+ genuinely independent sources (not wire syndications of one scoop) **OR** hard operational/official data (bond/market prints, customs data, AIS tracks, satellite imagery, published model weights/code, official ministry circulars) | `+1.5` to `+2.0` | Eligible to move trigger to `active` / `fired` | State as fact with natural inline attribution |
| `CORROBORATED_PATTERN` | 3+ independent indirect indicators converging over time/channels (e.g., local tender + AIS track + local press + OSINT researcher report) pointing to a shadow/proxy or gray-zone pattern | `+1.0` | May elevate watch; **never** fires kinetic red-line alone | Explicitly frame as a converging pattern (*"procurement records, ship tracking, and local reporting point to..."*) |
| `REPORTED` | 1 credible outlet, or multiple outlets tracing back to a single wire/scoop | `+0.5` | Never fires triggers | Hedged (*"reports suggest..."*, *"according to Caixin..."*) |
| `ALLEGED_NARRATIVE_OP` | One-sided assertion, unverified TikTok/social-media campaign allegation, or state-media rhetoric without operational proof | **`0.0`** | Never fires triggers; logged in `state/haystack-clusters.json` for pattern accumulation | Explicitly attributed with counter-view (*"researchers allege...; unconfirmed"*) |

---

## 2. Anti-Hallucination & Provenance Discipline

1. **Body-First / Open-Syndication Rule:** Never promote a bare search-snippet headline behind a paywall (`FT`, `WSJ`, `NYT`, `Bloomberg`, `Reuters.com`, `Caixin`). Trace the story to an open full-text syndication or full RSS excerpt in `pre-sweep-feeds.md`. If ONLY a headline exists with zero readable body anywhere, tag `[HEADLINE ONLY — DO NOT PROMOTE]` and exclude from Section I leads.
2. **Exact Publication Date Rule (Year-Stale Defense):** Every `CONFIRMED_ACTION` source MUST record its exact `YYYY-MM-DD` publication date captured from the article body or metadata—never inferred from a URL or month-day string. If publication within the active window cannot be verified, drop to `REPORTED`.
3. **Wire Deduplication:** Five outlets republishing one Reuters or AP dispatch equals **1 source**, not 5. Always trace to the original reporting desk.
4. **Both Sides / Counterparty Mirror:** Whenever Beijing announces a deal, accusation, or diplomatic outcome, check the counterparty's official readout and local press. The delta between Beijing's readout and the partner's readout IS intelligence.
5. **Mandatory History Lookup Before "First / Record / New":** Before claiming any event, purge, weapon test, or policy is a `"first"` or `"record"`, run:
   ```bash
   python3 scripts/graph_ops.py search "<key phrase>"
   ```
6. **Zero Cross-Tracker Leakage:** Never read files from sibling trackers (`hive-mind`, `NSE-Tracker`, `US-Stock-Tracker`, `Global-Macro`). China-Tracker is an independent observatory.

---

## 3. The "Explain It To Me" Plain-English Context Standard

The principal is a sharp, deeply technical reader who is **not** a China-politics insider. Write **UP** to them, never down—and **never assume familiarity with Chinese internal names, organs, or slogans**:

- Every time a brief mentions a Chinese official (especially in a purge, promotion, or absence watch), a Party/state body (`CMC`, `CCDI`, `NDRC`, `MOFCOM`, `MIIT`, `UFWD`, `MSS`), or a policy term (`LGFV`, `"new quality productive forces"`, `"dual circulation"`, `"involution/neijuan"`), weave **1–2 crisp plain-English sentences** into the paragraph explaining:
  1. **Who / what it is** (role, rank, tie to Xi or the economy),
  2. **Why it matters** in practical terms, and
  3. **How it ripples** across politics, real-economy sectors, or China's external posture.
- Every graph node maintains a permanent `plain_english_explainer` field so this context stays consistent across runs.

---

## 4. Standard Staging Directory Layout

All runs write to `staging/YYYY-MM-DD-{daily|sunday}/`:
- `pre-sweep-feeds.md` — Output of `scripts/fetch-sources.py`
- `market-data.json` + `market-data-summary.md` — Output of `scripts/market-data-china.py`
- `open-triggers.md` — Output of `scripts/graph_ops.py open-triggers`
- `desks/01-*.md` ... `desks/09-*.md` — Parallel blind desk dossiers
- `cos-reconciliation.md` + `substance-packet.json` — Output of Step 1B + `scripts/compact_packet.py`
- `graph-changelog.md` — Output of Step 2 (`02-update-graph.md`)
- `brief-draft.md` — Pre-verification draft from Step 3 (`03-write-brief.md`)
- Final outputs: `briefs/YYYY-MM-DD-{daily|sunday}.md` and `briefs/verifications/YYYY-MM-DD-{daily|sunday}-verification.md`
