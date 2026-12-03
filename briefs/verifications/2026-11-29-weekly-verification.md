# Red-Team Verification Report — 2026-11-29 (Weekly)

**Verdict:** `FAIL` (V1 Python Linter Gate triggered on total word count: **3,871 words** vs. 3,300 hard cap / 3,630 +10% overflow ceiling).
**Claims Checked:** 96 | **Corrections Applied Inline:** 0 (blocked on `FAIL`; surgical JSON trim blueprint returned for Stage-2 rewrite) | **Tone Score:** 8.8/10

---

## Check-by-Check Audit (V1–V6)

### V1 — Python Linter Gate: **FAIL**
- `critical_lint_errors` is non-empty:
  - `Total rendered brief is 3871 words (hard cap 3300, +10% overflow ceiling 3630) — trim lower-priority points.`
- Per-point word cap passed (`max_point_words: 84` ≤ 100), 0 warnings, 0 glue-word violations.
- **Action Required:** Cut ~580–650 words in Stage-2 JSON per the surgical blueprint in `critical_issues` so the brief lands at ~3,150–3,280 words.

### V2 — Factual & Numeric Provenance: **PASS**
- All 96 checked claims—including all 15 market rows (`USD/CNY 6.6541`, `10Y CGB 1.6038%`, `ASHR $30.75 +4.24%`, `CNXT $35.40 +11.43%`, `3033.HK HK$3.564 +6.26%`, `SMIC HK$53.40 +16.39%`, `Alibaba HK$88.30 +7.03%`, `BYD HK$59.00 +3.69%/-5.37% 1W`, `Vanke HK$1.81 -17.73% 1M`, `ICBC HK$7.625 -2.74%`, `Brent $90.84 -21.23% 1M`, `Gold $3,668.50 +3.75%`, `REMX $45.42 -41.33% 3M`, `LIT $55.27 -11.84% 1M`, `NVDA $150.49 -30.13% 1M`), macro figures (`+20.1%` Oct industrial profits, `-24.4%` housing starts, `<12%` profitable steel mills, `6.2B kWh` / `1,615` participants, `CNY 69,600/t` `-7.2%` GFEX debut, `$1,105/t` spodumene, `405 tonnes` sodium perchlorate), political/electoral tallies (`DPP 10/22`, `KMT 14->11`, `~7.4M` / `62%` nuclear vote, `4th Politburo member`, `5 of 7 CMC seats`), and India–South Asia numbers (`Rs 11,000-cr`, `Rs 7,280-cr`, `$6.717B` Q1 deficit, `57,040` UK BN(O), `>1.8M` HK cyber breach)—match Stage-1 and `market_data_compact` verbatim.

### V3 — Causal & Economic Logic Sanity Check: **PASS**
- **Hormuz / Oil:** Correctly attributes Brent's `-21.23%` 1M drop to resumed Middle East tanker supply, which enabled China's crude import rebound (`7.12M -> 9.88M bpd`) for stockpiling while domestic refined-fuel export curbs tightened regional Asian diesel/gasoline supply.
- **Stocks vs. Bonds / Banks:** Correctly distinguishes policy-driven equity rebound (Li Qiang / Central Huijin + AI-electronics profits) from deflationary bond signals (`1.6038%` 10Y CGB) and bank net-interest-margin squeeze (`ICBC -2.74%`).
- **Lithium & Green Power:** Correctly links overcapacity to falling GFEX lithium prices (`-7.2%`) and overseas miner margin compression, and links cross-regional UHV green-power trading + end of fixed tariffs to cheaper eastern industrial power vs. spot-market pressure on subsidy-dependent generators.
- **Mineral Pause & Taiwan Nuclear:** Both causal chains (Beijing's US mineral pause pressuring rival miners; Taiwan's nuclear repeal blunting imported-fuel blockade leverage) are economically sound.

### V4 — Epistemic Tag Discipline: **PASS**
- All 6 quarantined `ALLEGED_NARRATIVE_OP` items (Newser California GPU buyers, TV Chosun NIS swap, NK News censorship, Batanes commentary / Luzon cable-sabotage allegation, 57,000-vessel distant-water fleet tasking, GoLaxy clips) are strictly excluded.
- `REPORTED` items included in secondary/context slots (Moonshot/Zhipu cloud delays; CR Land President Xu Rong official questioning) are explicitly hedged with `reportedly` / `reported`.
- `CORROBORATED_PATTERN` item (BBC Verify / Borderless 500+ deepfakes) is properly attributed.

### V5 — Busy Executive Clarity & Backstory: **PASS (with minor polish)**
- Strong `core_story` headlines, clear winners/losers, and effective glosses for `United Front`, `1992 Consensus`, `6-APA`, `Kyaukphyu`, `sodium perchlorate`, `URBTIX`, and `BN(O)`.
- Minor items to clean up during the Stage-2 rewrite:
  1. Fix `The Week in 4 Lines` having 5 bullets.
  2. Avoid conflating PLA Scarborough Shoal patrols with the CAS `Tan Suo Er Hao` survey near Luzon in Top Line 4.
  3. Remove dangling `foreign luxury brands` reference in Vanke/steel Impact (or add retail/luxury trade-down to the bullet body).
  4. Decouple Nov 25 deepfake report chronology from Nov 29 MAC rebuttal in Taiwan Point 3.
  5. Briefly gloss `'Zangnan'`, `ML-1 rail`, `CIMCE 27`, and `Track-2 talks`.

### V6 — Edition Scope, Weekly 7-Day Balance & Domain Coverage: **PASS**
- **7-Day Balance:** 30% early week (Nov 23–25: 6/20 points), 35% mid-week (Nov 26–27: 7/20), 35% late week (Nov 28–29: 7/20). No single day dominates >45%.
- **Coverage:** All 7 competing theses included with matching leans and falsifiers; India–China & South Asia covered cleanly; strong non-US theater spread (Taiwan, Iran/Hormuz/UAE, EU/France/Netherlands, Russia, Brazil, Philippines/Japan, South Asia, Indonesia); zero stock-picking advice.
