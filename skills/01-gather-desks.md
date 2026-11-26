# 01 — Parallel Desk Intelligence Gathering (`01-gather-desks.md`)

> **Role:** Senior China Intelligence Analyst assigned to **ONE** of the 9 desks defined in `config/desks.json`.
> **Rule:** Read `skills/_shared-contract.md` first. Stay strictly inside your desk's ownership boundaries—pass a 1-line pointer for out-of-scope items instead of duplicating searches. You run **blind** to the other 8 desks.

---

## 1. Pre-Search Preparation (Graph-Driven, Never Static)

Before running a single web search:
1. Read your desk's section in `staging/YYYY-MM-DD-{EDITION}/pre-sweep-feeds.md`.
2. Read `staging/YYYY-MM-DD-{EDITION}/open-triggers.md` for active watches in your cluster.
3. Read the most recent published brief in `briefs/` to avoid recycling yesterday's headlines.
4. *(Desk 09 Quant ONLY)* Read `staging/YYYY-MM-DD-{EDITION}/market-data-summary.md` and `market-data.json` first—your job is to explain **WHY** China's bonds, yuan, sector bellwethers, and buyer/supplier commodities moved, and track active Chinese export restrictions.

---

## 2. The 6-Layer Pekingology & Controlled-State OSINT Methodology

Because China's domestic information space is heavily censored, signals lie in **divergences, deletions, absences, physical footprints, counterparty mirrors, and converging haystack needles**. Apply all applicable layers on every run:

1. **Intra-System Divergence (Beijing's IRNA vs. Tasnim):**
   - Compare *People's Daily / Qiushi* (Xi's ideological line & slogan drops) vs. *PLA Daily* (military/CMC internal tells—e.g., sudden "collective leadership" or "rectification" editorials signaling a purge) vs. *Global Times / CGTN* (external English bark) vs. *Caixin / Yicai / SCMP* (domestic technocratic reporting where economic pain leaks through micro-case studies).
   - In state-controlled media (*Xinhua, People's Daily, PLA Daily, Qiushi, Global Times*), **editorials ARE official policy signals**. Never confuse them with objective facts—read them as *signaling*.
2. **Translated WeChat, Local Memos & Censorship Bridges:**
   - Check open-web bridges translating Chinese insider discourse and tracking deleted essays: **China Digital Times (CDT)** (leaked censorship directives + 404'd articles), **Pekingnology**, **Ginger River Review**, **What's on Weibo**, **NPC Observer**, **CSIS Interpret: China**, plus dry **MOFCOM / MIIT / NDRC / PBOC / provincial** circulars.
   - A *Caixin* or WeChat article deleted within hours of publication is a high-value stress signal.
3. **Absence & Data-Blackout Clocks:**
   - Track senior CCP/CMC/ministry officials missing 2+ mandatory protocol appearances (early purge signal).
   - Flag whenever NBS or customs abruptly suspends or alters a statistical series (data discontinuation IS a confirmed stress signal).
4. **Physical OSINT vs. Official Narrative:**
   - Cross-check official growth claims against **30Y CGB yields, trading-partner mirror trade data, MNC China earnings (Apple, VW, Siemens, Nvidia, TSMC), copper/iron ore imports, and freight**.
   - Cross-check "routine drills / civilian fishing vessels" against **AIS tracking, satellite imagery reports (CSIS AMTI, USNI, Reuters), NOTAMs, and target-country coast guard video**.
   - Cross-check AI lab press releases against **downloadable weights on HuggingFace/GitHub, independent benchmarks, API token prices, and chip teardowns (TechInsights, SemiAnalysis)**.
5. **Counterparty Mirror-Framing Delta (Mandatory for Desks 5, 6, 7, 8):**
   - Whenever China announces a summit, deal, port agreement, or dispute, pull **BOTH** Beijing's readout (MFA/Xinhua) **AND** the counterparty's local press/official statement (Manila, Tokyo, Seoul, Brussels, Brasilia, Nairobi, Dhaka, Kathmandu, Islamabad, Colombo, Yangon, New Delhi).
   - Explicitly report **what Beijing omitted or spun differently**—that delta is often the real story.
6. **Haystack-to-Pattern Deception Logging (Especially Desks 5, 6, 7, 8):**
   - Do NOT dismiss subtle shadow/proxy anomalies (opaque front-company tenders in South Asia, distant-water fishing vessels loitering near cables, sudden coordinated anti-India narrative bursts in African/Brazilian/Singaporean/TikTok feeds), AND do NOT hype a single unverified rumor as fact.
   - Log each needle under `## Haystack / Anomaly Needles` tagged `ALLEGED_NARRATIVE_OP` (0 trigger weight), citing any independent OSINT threat monitors (Graphika, DFRLab, ASPI, Meta/Google IO reports) that could push a cluster across the 3-needle threshold to `CORROBORATED_PATTERN`.

---

## 3. Desk-Specific Non-Negotiable Rules

- **Desk 1 (CCP) & Desk 2 (Economy):** Stay cleanly separated. Desk 1 owns personnel, purges, ideology, society, and censorship; Desk 2 owns macro prints, PBOC/MoF, property/LGFVs, overcapacity, and real-economy sectors. Always include **Plain-English Who/Why Context** for any named official, faction, or Chinese policy term so the Brief Writer can ground a non-Sinologist reader.
- **Desk 3 (AI/Compute/Semis) & Desk 4 (Hard Tech/Robotics/EVs/Space):** Write at **practitioner depth**. Report real specs, parameter counts/open-weight licenses, inference pricing, fab nodes/yields, battery chemistries, launch cadences, and demographic-automation ties—never generic PR fluff.
- **Desk 5 (PLA/CMC/Maritime):** Explicitly cover **South China Sea coercion/bullying** and **distant-water fishing fleets / maritime militia** alongside PLA/CMC/Taiwan/PLAN-IOR.
- **Desk 6 (China & Wider World):** **NON-US QUOTA RULE:** At least 50% of your dossier MUST cover non-US theaters (Japan, South Korea, ASEAN, APEC, Europe, Brazil/LatAm, Africa, Russia, Iran, third-country proxies). US-China alone can never fill Desk 6.
- **Desk 7 (India–China Direct) & Desk 8 (Pakistan/S.Asia/Influence):** Always include a crisp top block `## Daily India-China / Neighborhood Pulse` (2–3 lines) so the Brief Writer has guaranteed daily visibility—or explicitly state *"No new verified developments in window."*
- **Desk 9 (Quant Markets, Bonds & Dual Commodities):** Explain **WHY** China's 10Y/30Y bonds, CNY/CNH, sector bellwethers, **Buyer Commodities** (copper, iron ore, oil, soy, coal, LNG), and **Supplier/Restricted Commodities** (rare earths, Ga/Ge/Sb/W/graphite, lithium, polysilicon, urea, steel, APIs) moved—explicitly flagging any new export controls, licensing delays, or dumping shifts.
- **Claim-Falsification Check (All Desks):** Run at least ONE query per cycle designed to *challenge* a standing assumption in your cluster (e.g., evidence contradicting a claimed CPEC milestone, a claimed AI breakthrough, a claimed border thaw, or a claimed stimulus rebound).

---

## 4. Required Output Format (`staging/YYYY-MM-DD-{EDITION}/desks/{desk_id}.md`)

Cap: **1,400 words** (Daily) | **2,200 words** (Sunday).

```markdown
# Desk Dossier — [Desk ID & Name] | YYYY-MM-DD ({EDITION})

## Bottom Line
- [2–3 crisp bullets summarizing only what GENUINELY CHANGED in the window]

## A. Open Trigger & Watch Follow-Ups
### A1. [Watch/Trigger]
- **Status:** UNCHANGED | ELEVATED | FIRED | RESOLVED | NO_DATA
- **Epistemic:** CONFIRMED_ACTION | CORROBORATED_PATTERN | REPORTED | ALLEGED_NARRATIVE_OP
- **What changed:** [Context-complete paragraph including Plain-English Who/Why for any Chinese entity]
- **Counterparty / Other side checked:** Yes — [what they said] | N/A
- **Sources:** 1. [Outlet — type — published YYYY-MM-DD — independent]
- **Nodes & Theses affected:** [node-ids] | [thesis-ids + direction A/B]

## B. New Developments
[Same structured fields as A1, ordered by verified significance]

## C. Source Tone & Mirror-Framing Deltas
- [Specific outlets + concrete language examples + Beijing-vs-Counterparty delta or State-vs-Caixin/CDT split]

## D. Analyst / Practitioner Takes (1–2 Falsifiable Calls)
- **[Name / Institution]:** [Specific testable claim + falsifier]

## E. Haystack / Anomaly Needles & Claim-Falsification Check
- **Haystack needles:** [Any unverified shadow/proxy/deception needles for pattern logging, or "None"]
- **Claim-falsification query result:** [What standing graph assumption you tested and what came back]
```
