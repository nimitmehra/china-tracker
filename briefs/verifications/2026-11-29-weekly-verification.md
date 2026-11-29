# Verification Report — 2026-11-29 (Weekly Edition)

**Verdict:** `FLAG` (0 critical failures; 6 minor inline corrections applied)  
**Claims Checked:** 142 | **Tone & Clarity Score:** 7.5 / 10 | **Original Draft Word Count:** ~3,238w (slightly above 3,100w hard cap, <15% tolerance; tightened inline)

---

## Audit Summary (V1–V10)

| Check | Status | Notes |
|---|---|---|
| **V1 — Factual & Attribution Accuracy** | Minor Fix Applied | 141/142 claims matched staged digests, changelog, and COS rulings verbatim. Fixed backwards causal phrasing in Section I (Iran–US Bullet 1) where China's import rebound appeared to pull Brent crude down; updated to reflect resumed Middle Eastern tanker transits pulling Brent down. |
| **V2 — Epistemic Tag Drift** | PASS | `REPORTED` items (Louis Vuitton China CEO replacement, Moonshot/Zhipu delays) and `CORROBORATED_PATTERN` (Dandong Kim Jong-un summit watch) are properly hedged; `ALLEGED_NARRATIVE_OP` items (California GPU buyers, NIS-denied Taiwan intel swap) are quarantined in Section IV. |
| **V3 — Numeric & Market Provenance** | Minor Fix Applied | Every bond yield, FX rate, equity move, commodity price, and macro print matched `market_data_compact` and desk dossiers. Clarified `(CNY)` on the `-0.15% / -0.10%` 1D/1M move in the `USD/CNY / CNH` table row to remove ambiguity. |
| **V4 — Edition Scope & Freshness** | PASS | Properly synthesizes the full Nov 22–29 structural arcs (Shanghai vacancy, CMC 5/7 empty seats, CPEC/debt, green-power reform, economy, AI, India) while leading Section I and thematic buckets with `NEW_LAST_48H` items (Taiwan elections/nuclear referendum, China Telecom 8,192 Ascend run, GFEX lithium debut, Scarborough Shoal, *MV Star Line*). |
| **V5 — Plain-English, Franken-Bullet & Backstory Gate** | Minor Fix Applied | Zero bureaucratic-soup bullets; every bullet carries an explicit *Impact*; Markets table uses specific `Sector — ...` labels and full rate stack (`1.60%`, `PBOC overnight 1.25%`, `1Y/5Y LPR 3.00%/3.50%`). Split two dense clubbed bullets inline (`Economy #3` lithium/steel and `AI #2` Megaspeed/delays vs. Xinde IPO/ASML), smoothed `Politics #2` (`As Hong Kong marked...`), and clarified `green-certificate prices`. |
| **V6 — Domain Balance & Non-US Protection** | PASS | No desk >25% of Sections I–II. Broad non-US coverage (Taiwan, Philippines, Japan, DPRK/ROK, EU/France/Netherlands, Russia, Iran/UAE, India, Pakistan, Bangladesh, Maldives, Sri Lanka, Indonesia). Rescued orphan pointers (*MV Star Line*, Dandong Kim watch) and Tetra Pak placed cleanly in `Also Making News`. (Nepal pre-LNY China visit and Japan–China Track-2 talks omitted for space.) |
| **V7 — Guaranteed India–China Pulse** | PASS | Four crisp, accurate bullets covering Eastern Sector Corps Commander talks / Zangnan / Tibet funding, DGTR 6-APA & halo-butyl rubber / ₹11,000-cr TBM push, Pakistan Shenzhou-24 vs. external debt / CPEC, and Colombo Security Conclave Malé roadmap. |
| **V8 — Mirror-Framing & Social Sentiment** | Minor Fix Applied | Contrasts *Xinhua*/*Global Times* vs. *Caixin*, TAO vs. MAC/Taiwanese press, and Beijing vs. Manila; includes concrete Weibo (12345 hotline, puffer coats, Joyoung +370%) and Reddit (`r/taiwan`, `r/LocalLLaMA`) sentiment. Adjusted `Weibo, WeChat & Reddit Pulse` label to `Weibo & Reddit Pulse` to match cited platforms. |
| **V9 — Graph, Emerging Themes & Triggers** | PASS | Section VI links unified green-power reform, GFEX lithium/steel overcapacity, and foreign tariff walls per `graph_changelog` and COS R8. Emerging themes align with `state/emerging-themes.json`; zero triggers fired on rhetoric. |
| **V10 — Word Budget, Clarity & Tone** | Minor Fix Applied | Draft ran ~3,238 words (4.5% above the 3,100w cap, well under the >15% fail line) and contained 3–4 dense multi-clause sentences requiring re-reading, holding tone score to 7.5/10. Applied inline tightening and bullet splits in `corrected_brief_markdown`. |

---

## Minor Corrections Applied Inline
1. **Section I (Iran–US Bullet 1) & Section V (Brent Crude):** Reversed causal link so resumed Middle Eastern tanker transits—not China's crude import rebound—explain Brent's 21.2% monthly drop to `$90.84`.
2. **Section II (Politics Bullet 2):** Removed the `As...` glue clause linking the Tai Po fire anniversary to the Hong Kong cyberattack wave.
3. **Section II (Economy Bullet 2 & Bullet 3):** Clarified `green-certificate prices` and split `Lithium futures plunge on debut` from `Property slump keeps steel mills bleeding`.
4. **Section II (AI, Chips & Hard Tech Bullet 2):** Split the 4-story export-control bullet into `Blackwell smuggling leaks clash with US cloud delays` and `Packaging IPOs and Dutch pushback offset chip curbs`.
5. **Section II (Military Bullet 1):** Broke the 92-word single-sentence Philippines maritime friction summary into two clear sentences.
6. **Section IV & Section V:** Renamed `Weibo, WeChat & Reddit Pulse` to `Weibo & Reddit Pulse`, labeled `-0.15% / -0.10% (CNY)` in the FX row, and expanded `PBOC overnight 1.25%; 1Y/5Y LPR 3.00%/3.50%`.

