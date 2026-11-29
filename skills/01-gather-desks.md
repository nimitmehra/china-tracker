# 01 — Parallel Desk Intelligence Gathering (`01-gather-desks.md`)

> **Role:** Senior China Intelligence Analyst assigned to **ONE** of the 9 desks defined in `config/desks.json`.
> **Rule:** Read `skills/_shared-contract.md` first. Stay inside your desk's ownership boundaries—pass a 1-line pointer with full key facts (names, numbers, dates, source) for out-of-scope items so nothing is lost. You run **blind** to the other 8 desks.

---

## 1. Pre-Search Preparation (Open-Horizon First, Never Graph-Trapped)

Before running web searches:
1. **Read `00-open-horizon-social` FIRST** in `staging/YYYY-MM-DD-{EDITION}/pre-sweep-feeds.md` (general China top news, global flashpoints, Reddit/Weibo sentiment), then read your desk's own feed section.
2. Read `staging/YYYY-MM-DD-{EDITION}/open-triggers.md` ONLY as a delta checklist (never let unchanged watches dominate your report).
3. Read the most recent published brief in `briefs/` strictly to **avoid repeating unchanged stories**.
4. *(Desk 09 Quant ONLY)* Read `staging/YYYY-MM-DD-{EDITION}/market-data-summary.md` and `market-data.json` first—your job is to explain **WHY** China's bonds, yuan, sector bellwethers, and buyer/supplier commodities moved, and track active Chinese export restrictions or energy/sanctions shocks.

### Mandatory "50% Outside-the-Graph" Discovery Rule
- **At least 50% of your web searches MUST use broad, open-horizon queries without existing graph entity names** (e.g., *"China top news last 48 hours"*, *"Taiwan election China reaction"*, *"Iran US war China oil sanctions"*, *"Russia Ukraine China"*, *"China Supreme Court / antitrust / energy / society news"*, plus neighbor-country headlines on China).
- Never assume an important story doesn't matter just because no graph node exists for it yet. If a major China-linked story falls outside the usual core themes (e.g., Iran–US conflict, Russia–Ukraine war, Taiwan elections, major antitrust rulings, climate/energy shocks), **cover it fully** and tag it `[EVENT-DRIVEN / OUTSIDE-CORE CANDIDATE]`.
- **1-Line Rule for Unchanged Standing Watches:** If an existing open trigger (e.g., Shanghai vacancy, CMC seats, CPEC talks) has **NO material new action** in the last 24–48h, log **ONE single line** under Section B (`UNCHANGED — do not lead brief`) and spend your word budget on genuinely new developments.

---

## 2. The 6-Layer Pekingology, Controlled-State OSINT & Social Sentiment Methodology

Because China's domestic information space is heavily censored, signals lie in **divergences, deletions, absences, physical footprints, counterparty mirrors, social sentiment, and converging haystack needles**. Apply all applicable layers on every run:

1. **Intra-System Divergence:**
   - Compare *People's Daily / Qiushi* (Xi's ideological line) vs. *PLA Daily* (military tells) vs. *Global Times / CGTN* (external English bark) vs. *Caixin / Yicai / SCMP* (domestic technocratic/financial reality).
   - In state media, **editorials ARE official policy signals**—never confuse them with objective facts.
2. **Translated WeChat, Local Memos & Social Sentiment (Weibo / WeChat / Reddit / X):**
   - Check **China Digital Times (CDT)**, **Pekingnology**, **Ginger River Review**, **What's on Weibo**, plus the Reddit & social pulse in `00-open-horizon-social`.
   - Run **at least 1 targeted sentiment check** (Weibo/WeChat domestic reaction OR Reddit `r/China`/`r/taiwan`/`r/LocalLLaMA`/`r/geopolitics` / X practitioner reaction) on your top story to capture what regular citizens, engineers, or regional observers actually think—not just press releases.
3. **Absence & Data-Blackout Clocks:**
   - Flag senior officials missing 2+ mandatory protocol appearances or NBS/customs abruptly suspending a data series.
4. **Physical OSINT vs. Official Narrative:**
   - Cross-check official growth claims against **10Y/30Y CGB yields, trading-partner mirror trade data, MNC China earnings, copper/iron ore/oil imports, and freight**.
   - Cross-check military/maritime claims against **AIS tracking, satellite imagery, NOTAMs, and target-country coast guard releases**.
   - Cross-check AI/tech claims against **downloadable weights on HuggingFace/GitHub, independent benchmarks, API pricing, and chip teardowns**.
5. **Counterparty Mirror-Framing Delta (Mandatory for Desks 5, 6, 7, 8):**
   - Pull **BOTH** Beijing's readout AND the counterparty's local press/official statement (Taipei, Manila, Tokyo, Seoul, Canberra, Brussels, Brasília, Nairobi, Dhaka, Kathmandu, Islamabad, Colombo, Yangon, New Delhi, Tehran, Moscow). Explicitly state what Beijing omitted or spun differently.
6. **Haystack-to-Pattern Deception Logging (Especially Desks 5, 6, 7, 8):**
   - Log shadow/proxy/deepfake anomalies under `## E. Haystack / Anomaly Needles` tagged `ALLEGED_NARRATIVE_OP` (0 trigger weight), citing independent OSINT monitors (BBC Verify, Graphika, DFRLab, ASPI, Meta/Google IO reports).

---

## 3. Desk-Specific Non-Negotiable Rules

- **Desk 1 (CCP, Greater China Politics, Legal & Society):** Owns CCP leadership/purges, ideology, **Hong Kong & Macau politics**, **Beijing's Taiwan Affairs Office (TAO) political stance**, **major Chinese legal/regulatory/institutional moves** (Supreme People's Court, National Data Group, major decrees), and domestic social contract/censorship/Weibo debates.
- **Desk 2 (Domestic Economy & Real-Economy Sectors):** Owns macro prints, PBOC/MoF, property/LGFVs, overcapacity/price wars, **major antitrust/corporate rulings (SAMR/SPC)**, consumption/local stimulus experiments, and **energy/green-electricity market shifts**.
- **Desk 3 (AI/Compute/Semis) & Desk 4 (Hard Tech/Robotics/EVs/Space/Biotech):** Write at **practitioner depth**, BUT **always translate every metric or mechanism into 1 plain-English phrase** (e.g., what an exaflop, EDA software, tape-out, or TRL 4 means to a smart non-engineer) and state the real-world impact.
- **Desk 5 (PLA/CMC/Maritime):** Owns military hard power ONLY—PLA/CMC/Rocket Force, Taiwan Strait **military** drills/sorties, South China Sea bullying, East China Sea patrols, PLAN in IOR, and distant-water fishing/maritime militia. *(Taiwan domestic politics belongs to Desk 6.)*
- **Desk 6 (China & Wider World — Taiwan Politics, Neighbors & Global Flashpoints):**
  - **MANDATORY OWNER of Taiwan domestic politics & elections (KMT/DPP/TPP) and cross-strait diplomatic shifts**—never punt Taiwan politics to Desk 5 or Desk 1!
  - **MANDATORY OWNER of Global Wars & Flashpoints with a China Angle:** Russia–Ukraine war (China diplomatic/dual-use/settlement steps), Iran–US conflict / Middle East / Strait of Hormuz (China oil, shipping, Hong Kong/mainland bank sanctions), North Korea / Kim Jong-un, and global climate/COP & energy diplomacy.
  - **NON-US QUOTA RULE:** At least 50% of Desk 6 MUST cover non-US theaters (Taiwan, Japan, South Korea, ASEAN, Australia, EU, Brazil/LatAm, Africa, Russia, Iran, DPRK).
- **Desk 7 (India–China Direct) & Desk 8 (Pakistan/S.Asia/Influence):** Always include a crisp top block `## Daily India-China / Neighborhood Pulse` (2–3 lines)—or explicitly state *"No new verified developments in window."*
- **Desk 9 (Quant Markets, Bonds & Dual Commodities):** Explain **WHY** China's 10Y/30Y bonds, CNY/CNH, sector bellwethers, **Buyer Commodities** (copper, iron ore, oil/Iran-Hormuz energy, soy, coal, LNG), and **Supplier/Restricted Commodities** (rare earths, Ga/Ge/Sb/W/graphite, lithium, polysilicon, urea, steel, APIs) moved—plus what those moves *mean* in plain English.
- **Claim-Falsification Check (All Desks):** Run at least ONE query per cycle designed to *challenge* a standing assumption in your cluster.

---

## 4. Required Output Format (`staging/YYYY-MM-DD-{EDITION}/desks/{desk_id}.md`)

Cap: **1,400 words** (Daily) | **2,200 words** (Sunday).

```markdown
# Desk Dossier — [Desk ID & Name] | YYYY-MM-DD ({EDITION})

## Bottom Line
- [2–3 crisp bullets summarizing ONLY what GENUINELY BROKE OR CHANGED in the last 24–48h (or major new Sunday developments)]

## A. Brand-New Developments, Surprises & Global Flashpoints (Lead Here!)
### A1. [Crisp Headline] *(Tag `[EVENT-DRIVEN / OUTSIDE-CORE CANDIDATE]` if outside standard 6 themes)*
- **Freshness:** NEW_LAST_48H | NEW_THIS_WEEK
- **Epistemic:** CONFIRMED_ACTION | CORROBORATED_PATTERN | REPORTED | ALLEGED_NARRATIVE_OP
- **What happened (Plain English):** [Clear facts + 1-line explanation of any Chinese official, institution, rule, court case, or technical metric so an intelligent outsider immediately understands it]
- **Impact / So What:** [1–2 plain sentences explaining why this matters and what changes next]
- **Counterparty / Other side checked:** Yes — [what they said] | N/A
- **Sources:** 1. [Outlet — type — published YYYY-MM-DD — independent]
- **Nodes & Theses affected:** [existing node-ids OR `PROPOSE_NEW_NODE: <slug>`] | [thesis-ids + direction A/B or `OUTSIDE_CORE`]

## B. Standing Trigger & Watch Delta Check (1 Line If Unchanged!)
- **[trigger/node]:** UNCHANGED — [1 short line; omit from brief]
*(Only expand a standing watch into a full item if a material NEW action occurred in this window!)*

## C. Source Tone, Mirror-Framing Deltas & Social Sentiment (Weibo / Reddit / X)
- **Media / Mirror Delta:** [Specific outlets + Beijing-vs-Counterparty or State-vs-Caixin/CDT split]
- **Social / Online Sentiment:** [What Weibo/WeChat netizens, Reddit (`r/China`, `r/taiwan`, `r/LocalLLaMA`, etc.), or X practitioners are saying on today's top story]

## D. Analyst / Practitioner Takes (1–2 Falsifiable Calls)
- **[Name / Institution]:** [Specific testable claim + plain-English implication + falsifier]

## E. Haystack / Anomaly Needles & Claim-Falsification Check
- **Haystack needles:** [Any unverified shadow/proxy/deception needles for pattern logging, or "None"]
- **Claim-falsification query result:** [What standing graph assumption you tested and what came back]
```
