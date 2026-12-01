# Red-Team Verification Report — 2026-11-29 (Daily)

**Verdict:** `FLAG` (0 critical errors, 0 Python critical lint errors; 7 surgical inline polish corrections applied)  
**Claims Checked:** 78  
**Tone Score:** 9.0 / 10

---

## Check-by-Check Audit (V1–V6)

### V1 — Python Linter Gate: **PASS**
- `critical_lint_errors`: `[]` (0 critical errors; max point length 75 words, 19 points, 9 market rows).
- `warnings`: 1 soft warning (`Total rendered brief is 2017 words, slightly above 1850 cap`). Noted as a minor issue; does not trigger `FAIL`.

### V2 — Factual & Numeric Provenance: **PASS (with 2 minor wording polishes)**
- Audited all 78 concrete names, dates, quotes, percentages, and market figures across Sections I–IV and `Watching next` against the Stage-1 Curated Shortlist.
- **Exact matches confirmed:** Taiwan seat tallies (`5 to 10 of 22`, KMT `11`, `>62%` turnout, `~7.4M` / `~62%` nuclear yes votes, `Ho Hsin-chun`, `Johnny Chiang`, `Lu Shiow-yen`); Hormuz oil (`$90.84/bbl`, `-3.98% 1D`, `-21.23% 1M`, `7.12M` to `9.88M bpd`); AI compute (`285B Xing4.1-Preview`, `8,192 Ascend 910C`, `SMIC HK$53.40`, `+16.39% 1D / +18.77% 1M`, `Xinde >28%`, `CXMT ~20–30%`, `NVDA $150.49 / -30.13% 1M`, `GB300 NVL72`, `GB200`, `Megaspeed`, `Scott Bessent`, `AI OVERWATCH / MATCH / Chip Security`); Energy/Macro (`LI2706 CNY 69,600/t / $10,400/t / -7.2%`, Brazilian ore `$1,105/t`, `CATL <RMB 1T / -47.79% 3M`, State Grid `6.2B kWh` / `1.9B kWh` UHV, `5–10x` fines, `ChiNext +11.43%`, `Alibaba +7.03%`, `10Y CGB 1.6038% / -333 bps`, `ICBC -2.74%`, housing starts `-24.4%`, `<12%` mills profitable, PBOC fix `6.7075` vs spot `6.6541` / `534 pips` weak / `CNH 6.6480`, Gold `$3,668.50/oz / +3.75% 1D / $9/oz` prem., `Vanke HK$1.81 / -17.73% 1M`); PLA/Maritime (`JL-10`, `Tan Suo Er Hao`, `49 nm`, `¥4.3B / ~$27M`, `12th Tuo Chiang`); Also Making News (`KRI Sigalu-857`, `Nov 7`, `MV Star Line`, `405 tonnes`, `~100 missiles`, `54 pallets`, `Zhonglian Hotel` freeze through `Dec 4`, `Lee Jae-myung`, `Tianwan Unit 8`, `VVER-1200`, `~9.1 GW` vs `~8.0 GW`, Tetra Pak `¥492M / ~$74M`); India–China (`Lt. Gen. Girish Kalia`, `Upper Subansiri`, `Taksing`, `600B+ RMB`, `₹16,690 crore`, `$105.93B` 9M deficit, `6-APA >90%`, `Notification No. 28/2026`, `Muhammad Zeeshan Ali`, `Shehbaz Sharif`, `Asim Munir`, `$4B` rollover).
- **Minor polishes applied:**
  1. Point 16: Changed `"antitrust fine"` in the headline to `"antitrust payout"` to match the civil antitrust damages paid to domestic rivals.
  2. Point 2: Refined `"reopening nuclear baseload power"` to `"reopening a mandate for nuclear baseload power"`.

### V3 — Causal & Economic Logic: **PASS (with 2 minor clarity polishes)**
- Supply/demand and macro causal links are economically sound throughout: resumed Hormuz shipping restores supply (pulling Brent down and lifting China crude inflows), curtailed Chinese refined exports tighten Asian fuel supply, battery overcapacity + Western tariffs depress lithium futures and Brazilian ore, unified grid dispatch lowers eastern power costs while exposing overbuilt developers, and pinned CGB yields + falling ICBC shares show credit markets rejecting the state-led equity bounce.
- **Minor polishes applied:**
  1. Point 6: Clarified `"After Nov 19's cloud-rental ban, Xingchen AGI Lab trained..."` to `"Amid US curbs and Nov 19's cloud-rental ban, Xingchen AGI Lab unveiled 285B Xing4.1-Preview trained on 8,192 Ascend 910C chips..."` so readers do not think a 285B pre-training run was completed in 10 days.
  2. Section III (Brent Crude row): Expanded `"Restored Hormuz shipping lifted China imports to 9.88M bpd."` to `"Restored Hormuz shipping eased supply, cutting Brent and lifting China imports to 9.88M bpd."` to prevent misreading higher imports as causing lower crude prices.

### V4 — Epistemic Tag Discipline: **PASS (Zero Violations)**
- `REPORTED` (US Treasury sanctions on HK/UAE shadow banks): Explicitly hedged as `"reportedly hitting"` and `"reported shadow-bank sanctions"`, noting undisclosed entity names.
- `CORROBORATED_PATTERN` (Dandong anomalies / Kim Jong-un visit): Properly framed as `"possible"` with `"no confirmation"` and `"timing remains unconfirmed"`.
- **Quarantined rumors (`ALLEGED_NARRATIVE_OP` / downgraded single-source):** All 6 quarantined items (concealed California Nvidia GPU buyers, ROK–China Taiwan intel swap denial, Pyongyang-requested censorship, Borderless/Kalia cognitive ops, DWF dark fleet, LV China CEO replacement & DF-61 ICBM) are excluded from the brief, and cable-sabotage intent by *Tan Suo Er Hao* is explicitly marked `(sabotage unverified)`.

### V5 — Busy Executive Clarity & Jargon: **PASS (with 3 minor inline polishes)**
- Every bullet leads with a crisp plain-English `core_story`, pairs concrete names/numbers in `details_and_names`, and closes with clear winners/losers (`Impact`).
- No unexplained insider riddles or dangling 4-word clashes (Dandong train crossings, lithium ore vs. refining/batteries, green-power winners/losers, India 6-APA pharma squeeze, and Bessent vs. Capitol Hill chip-tracking bills are all clearly explained).
- **Minor polishes applied:**
  1. Point 10: Replaced `"premium coat brands"` (unintroduced in that bullet) with `"premium consumer brands"`.
  2. Added brief inline glosses for opaque acronyms/terms (`HBM memory`, `Huawei's CANN software`, `Chinese Academy of Sciences`, `SIIS think tank`, `Zangnan (South Tibet)`, `Border Roads (BRO)`, `ML-1 rail project`, `anti-graft CCDI`, `military CMC`).

### V6 — Edition Scope & Domain Coverage: **PASS**
- Strictly scoped to the daily 24–36h news window (Nov 27–29 core developments, with Nov 26 GFEX/State Grid/MND anchors tied to active Nov 28–29 follow-through).
- Unchanged watches (EU Dec 1 hybrid cap, Vanke Dec 8 vote, Shanghai/CMC vacancies, MOFCOM Jan cliffs, HK cyberattacks, Nepal, i-Space) are properly confined to `Watching next`.
- Strong India–China & Neighborhood Pulse (3 points), broad non-US theater coverage (Taiwan, Middle East, Philippines/Japan, Indonesia/Bangladesh, DPRK, Russia, India, Pakistan, Dominican Republic), and zero stock-picking advice.

