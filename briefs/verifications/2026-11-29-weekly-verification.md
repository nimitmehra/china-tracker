# Red-Team Verification Report — 2026-11-29 Weekly Brief

**Verdict:** `FAIL`  
**Claims Checked:** 142 | **Critical Issues:** 5 (2 Python Lint Gate + 3 Factual/Provenance) | **Minor Issues:** 5 | **Tone Score:** 7.8/10

---

## Check-by-Check Audit (V1–V6)

### V1 — Python Linter Gate: **FAIL**
- **Point cap exceeded:** `22` story points rendered vs. `20` weekly hard cap (the Writer over-split 4 of Stage-1's 18 curated points).
- **Word cap exceeded:** `3,815` total words vs. `3,300` hard cap (`3,630` +10% overflow ceiling).
- **Passed sub-checks:** `max_point_words` = `84` (≤100w cap), `market_rows` = `14`, zero `core_story` >32w violations, zero glue-word warnings.
- **Required JSON action:** Merge 3 over-split pairs back to `19` story points (`Elite Purges` 2→1; `Indo-Pacific maritime/PLA` 2→1; `AI export controls/ASML` 2→1), tighten remaining points to ~58–66w, strip duplicated `Taken together, ` prefixes, and trim ~120 words across Sections III–VII to land at ~3,100–3,250 words.

### V2 — Factual & Numeric Provenance: **FAIL**
- **Verified Clean:** All 14 rows of Section V (`Markets, Bonds & Commodity Chokepoints`) match `market_data_compact` and Stage-1 verbatim (including ASHR `$30.75 / +4.24% 1W / -10.32% 3M`, CNXT `$35.40 / +10.45% 1W / -27.44% 3M`, 3033.HK `HK$3.564 / +3.66% 1W`, SMIC `HK$53.40 / +16.39% 1D / +18.77% 1M`, Vanke `HK$1.81 / -17.73% 1M`, ICBC `HK$7.625 / -2.74% 1D`, CATL `RMB 215.89 / -44.34% 3M`, Brent `$90.84 / -21.23% 1M`, Gold `$3,668.50 / +3.75% 1D`, REMX `$45.42 / -41.33% 3M`, NVDA `$150.49 / -30.13% 1M`, USD/CNY `6.6541`, 10Y CGB `1.6038%` vs US 10Y `4.936%` = `~333 bps`). All Taiwan seat tallies, nuclear vote counts (~7.4M / ~62%), China Telecom `285B / 8,192 Ascend 910C`, Tianwan `~9.1 GW`, GFEX `CNY 69,600 / -7.2% / CNY 5.33B`, India `₹11,000-crore / ₹7,280-crore / ₹16,690-crore`, CPEC `$6.717B`, and MV Star Line `405 tonnes` match Stage-1 verbatim.
- **Critical V2 Failures Caught:**
  1. **Ungrounded model version (`Qwen3.8`) in Section VII:** Does not appear in Stage-1 or `market_data_compact`. Replace with grounded Stage-1 model `China Telecom Xing4.1`.
  2. **Overstated outcome (`espionage execution`) in Section III:** Stage-1 reports an `espionage death sentence` for former central official `Ma`, not a confirmed execution. Also fix `China Resources Land's CEO exit` → `president exit` (Xu Rong was President).
  3. **Misattributed Africa exports in Section II:** `"BYD entered exclusive talks for INEOS's Hambach, France plant as 9-month Africa exports jumped ~24.5%"` reads as BYD's Africa exports rather than China's overall 9-month goods exports to Africa (`~$203B`).
- **Minor V2 Precision Fixes:** Distinguish State Grid's `6.2B kWh` total unified inter- and intra-provincial session from the `1.9B kWh` cross-provincial UHV transfer; avoid calling the Nov 26 Senkaku Coast Guard confrontation a `clash`; accurately describe US bills (`AI OVERWATCH, MATCH, Chip Security`) as covering both chip-tracking and allied export alignment.

### V3 — Causal & Economic Logic Sanity Check: **PASS**
- **Hormuz Crude-to-Stockpile Causality:** Correctly states *resumed Strait of Hormuz tanker transits* (restored seaborne supply) pulled Brent crude down `21.23%` to `$90.84/bbl`, letting China rebuild crude stockpiles while keeping diesel/gasoline exports tight. (Minor wording tweak: `"curbing its own fuel exports to Asia"` rather than `"curbing Asian fuel exports"`.)
- **Lithium Futures & Battery Glut:** Correctly links battery-chain oversupply to GFEX's `-7.2%` debut drop, lower Brazilian ore prices (`$1,105/t`), and weak CATL/BYD 3M returns.
- **Critical Minerals Pause:** Correctly explains why Beijing's pause on US-targeted mineral curbs pressured Western rival mineral stocks (`REMX`).
- **Equities vs. Bonds/Banks:** Correctly contrasts Premier Li's Central Huijin equity liquidity push against flat LPRs, pinned `1.6038%` 10Y yields, and falling state-bank shares (`ICBC -2.74%`).

### V4 — Epistemic Tag Discipline: **PASS (with 1 minor/V2 fix)**
- Zero `ALLEGED_NARRATIVE_OP` rumors leaked into the brief (California GPU buyers, South Korea NIS–China swap, Batanes/cable-sabotage intent, distant-water fishing military tasking, and Pyongyang censorship/Arunachal cognitive-op framing were all cleanly quarantined).
- `CORROBORATED_PATTERN` on Taiwan's `Borderless` AI disinformation network is properly tagged in Section IV.
- `REPORTED` qualifiers on Moonshot Kimi K4 / Zhipu GLM-5.5 delays and Xu Rong's Caixin-reported questioning are respected in Section II (add `reported` to Xu Rong in Section IV and to China's Africa export/deficit context in Section II).

### V5 — Busy Executive Clarity & Backstory: **FLAG (minor fixes required)**
- Evergreen glosses (`6-APA penicillin chemicals`, `halo-butyl rubber`) are accurate and properly retained.
- **Gaps to fix on retry:**
  - All 7 section takeaways suffer a duplicated `*Taken together:* Taken together, ...` prefix.
  - Lithium point omits China's `>65%` global refining share (needed to explain *why* Guangzhou futures hand Beijing pricing power over overseas ore miners).
  - Unexplained jargon/acronyms: `12345 hotline`, `1992 Consensus`, `IREL`, `REPM`, `Tiangong`.
  - Double-period typo in Taiwan Point 3 (`'1992 Consensus.'.`).

### V6 — Edition Scope, Weekly 7-Day Balance & Domain Coverage: **PASS**
- Well balanced across Nov 23–29 (early-week Megaspeed/Ma/Chen Jining; mid-week India localization/Colombo Security Conclave/GFEX/State Grid/Dutch ASML; late-week Premier Li rally/Tianwan/Fujian bridge; weekend Taiwan elections/nuclear vote/China Telecom 285B/Scarborough Shoal/MV Star Line).
- All 7 structural theses covered in Section III, India–China & South Asia Pulse thoroughly represented, non-US theaters covered (Europe, Russia, Middle East, Africa, Brazil, Japan, Philippines, Indonesia, South Asia), and zero stock-picking advice.

