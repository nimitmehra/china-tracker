# Adversarial Red-Team Verification Report — 2026-11-29 (Sunday Edition)

**Verdict:** `FLAG` (0 critical failures; 6 minor inline polish corrections applied)  
**Claims Checked:** 78  
**Tone / Craft Score:** 9 / 10  
**Output Brief Word Count:** ~2,940 words (≤3,100-word Sunday cap)

---

## Audit Summary (V1–V10)

| Check | Status | Findings |
|---|---|---|
| **V1 — Factual & Attribution Accuracy** | **PASS (with 1 minor tense fix)** | Every event, date, and attribution traces cleanly to `cos-reconciliation.md`, `graph-changelog.md`, and desk dossiers 01–05. *Caixin* questioning on CR Land, *Gold Wall Press* death-sentence reporting, and Epoch AI/SemiAnalysis yield caveats are accurately attributed. Minor fix: *The Week in China* bullet 3 stated winter "closed" Nathu La border trade, whereas Section I.7 and `graph-changelog.md` confirm it closes on November 30; aligned inline. |
| **V2 — Epistemic Tag Drift (Zero Tolerance)** | **PASS** | Zero epistemic drift. `ALLEGED_NARRATIVE_OP` items (*TV Chosun* NIS leak and PCG's deliberate subsea-cable-targeting claim on *Tan Suo Er Hao*) are explicitly quarantined or distinguished from confirmed survey/challenge facts. `REPORTED` items (DeepSeek Ascend 950DT cost-parity claims, CR Land official questioning, Yarlung Tsangpo Mainling site clearing) retain explicit hedging and third-party verification caveats. Stale Long March-7A / ChinaSat-4B (Aug 10, 2026) wire amplification is quarantined in Section III. |
| **V3 — Numeric & Market Provenance** | **PASS** | All bond yields (10Y CGB 1.59%–1.61%, 30Y 2.07%–2.10%, US 10Y 4.936%, ~333 bps spread), policy rates (1.25% O/N, 3.00%/3.50% LPR), FX rates (USD/CNY 6.6541 spot, 6.7075 fix, ~534 pips, CNH 6.6480), equity prices/deltas (`CNXT` +11.43%, `2202.HK` HK$1.81 +4.02%/-17.73%, `1398.HK` HK$7.63 -2.74%/-1.99%, `0981.HK` HK$53.40 +16.39%/+18.77%, `9988.HK` HK$88.30, `1211.HK` HK$59.00 +3.69%/-14.06%, `300750.SZ` CNY 215.89, `NVDA` $150.49 +0.80%/-30.13%), and commodity/ETF levels (`HG=F` $5.60 +5.03%/-15.67%, `BZ=F` $90.84 -21.23%, `ALI=F` $2,786 -15.01%, `REMX` $45.42 +3.70%/-16.43%, `LIT` +4.56%/-11.84%, lithium CNY 84k–87k/mt, polysilicon CNY 38k–43k/mt, iron ore $90–$94/mt) match `market_data_compact` and `graph_changelog` verbatim. *(Note: Desk 06/07/08 full digests and the tail of `cpec-2-0` were truncated in the staged packet payload; items such as ~350 ASML DUV scanners could not be cross-checked directly against the truncated portion, though core Desk 06/07/08 items matched `cos-reconciliation.md` and `graph_changelog`.)* |
| **V4 — Date & Year-Stale Check** | **PASS** | Window `2026-11-22 to 2026-11-29 IST` is accurate; prior-week triggers (Nov 18 TBM curbs, Nov 19 US overseas-cloud rule) are explicitly dated; Aug 10, 2026 Long March-7A mishap is explicitly flagged as stale amplification. |
| **V5 — Plain-English & "So What?" Audit** | **FLAG (5 minor fixes applied)** | Core institutions (`CCDI`, `NBS`, `Central Huijin`, `ChiNext`, `PBOC`, `LPR`, `CASC`, `CMC`, `MOFCOM`, `DGTR`) are well explained, Section I uses clear `###` subheads, and all `Sector` labels in Section IV specify their sectors. Fixed 5 minor shorthand/acronym gaps inline: expanded `CF40` → `China Finance 40 Forum (CF40)`, `10Y CGB` → `10Y Chinese government bond (CGB)`, `TCO` → `total-cost-of-ownership (TCO)`, introduced `(EDA)` and `(CIE)` on first use in Section I, expanded `Ga/Ge/Sb` → `gallium, germanium, antimony`, and clarified `Siang river-buffer dam project`. |
| **V6 — Domain Balance & Non-US Protection** | **PASS** | Section I spans 7 balanced subsections (~12%–16% each; no desk >50%). Wider-world coverage includes EU Reg 2026/2614, BYD Hambach (France), Brazil, Netherlands/ASML, Russia yuan friction, and Africa trade imbalances. |
| **V7 — Guaranteed India–China Pulse** | **PASS** | Covers Desks 7 & 8 cleanly without manufacturing frontier drama: ₹11,000-crore TBM/CIE scheme, DGTR aluminium probes, Jan 10 rare-earth cliff vs Nov 28 MOFCOM No. 59 pause, Nathu La winter closing, MND "generally stable" / "Zangnan" / MFA visa facilitation, Yarlung Tsangpo Mainling clearing & Siang protests, and stalled CPEC talks. |
| **V8 — Mirror-Framing & Both-Sides Check** | **PASS** | Four Mirror Press splits (Huawei trial, space dual-use, SCS/ECS, India TBM scheme), domestic *Qiushi*/*Zhejiang Xuanchuan* vs *Caixin*/WeChat contrast, and 7/7 two-sided Scorecard theses are all represented. |
| **V9 — Graph & Trigger Discipline** | **PASS** | Correctly reflects 7/7 audited theses (no lean flips), 2 promoted Haystack clusters, 3 deep-dive queue slugs, cross-domain overcapacity-to-tariff cascade, and 0 trigger status transitions. |
| **V10 — Word Budget, Deduplication & Tone** | **PASS** | ~2,940 words (under 3,100-word Sunday cap); zero stock-picking advice (Goldman Unitree Sell initiation is reported as market news); zero pipeline jargon; Economist-grade clarity and synthesis (9/10). |

---

## Inline Corrections Applied
1. **Week in China (Bullet 3):** `while winter closed Nathu La border trade` → `while winter is closing Nathu La border trade on November 30`.
2. **Section I.3:** `Tau chip-design software` → `Tau electronic design automation (EDA) chip-design software`.
3. **Section I.7:** `critical industrial equipment` → `critical industrial equipment (CIE)`; `Siang buffer project` → `Siang river-buffer dam project`.
4. **Section II (Row 1 & Row 3):** `CF40` → `China Finance 40 Forum (CF40)`; `10Y CGB` → `10Y Chinese government bond (CGB)`; `TCO audit` → `total-cost-of-ownership (TCO) audit`.
5. **Section IV (Row 8):** `Ga/Ge/Sb/graphite` → `gallium, germanium, antimony, and graphite`.
6. **Footer:** Appended compact verification footer `*Verified (FLAG): 78 claims checked, 6 correction(s) applied, tone 9/10 — report: briefs/verifications/2026-11-29-sunday-verification.md*`.

