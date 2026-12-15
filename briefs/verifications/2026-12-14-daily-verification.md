# Verification Report — 2026-12-14 (Daily)

- **Verdict:** `FAIL` (Automatic V1 Python linter word-cap failure; all factual, causal, epistemic, and plain-English checks passed with only 3 minor polish items).
- **Claims Checked:** 64
- **Plain-English Clarity Score:** 9.0 / 10
- **Unexplained China Jargon:** 0 items

## Check-by-Check Audit

1. **V1 — Python Linter Gate (`FAIL`):**
   - Python reported 1 critical lint error: `Total rendered brief is 3591 words (hard cap 3200, +10% ceiling 3520).`
   - Python also flagged 5 card-length warnings on 4 cards (SMIC/MATCH Act at 211 words with 98-word `what_happened`; Sindlhauser/G20 at 194 words; Baidu logs at 193 words; Copper/Aluminum/Fitch at 193 words).
   - **Action Required:** Trim ~400–450 words across the JSON cards, Markets explanations, and Inside China bullets so the rendered brief lands cleanly at <= 3,200 words.

2. **V2 — Factual & Numeric Provenance (`PASS` with 2 minor fixes):**
   - All 14 story cards, 4 takeaways, 8 Markets rows, 4 Inside China bullets, and 5 Watch Next items match Stage-1 and `market_data_compact` verbatim (including exact prices and 1D/1M moves for `ALI=F`, `HG=F`, `1211.HK`, `9888.HK`, `300750.SZ`, `NVDA`, and `CNH=F`).
   - *Minor fix 1:* CATL Indonesia card `What happened today` writes `"scaling to 15 gigawatts in 2027"` instead of `"scaling to 15 gigawatt-hours in 2027"` (Stage-1: `15 GWh`).
   - *Minor fix 2:* Offshore Yuan (`USD/CNH Futures`) row omits the 1M move (`-0.20%`) despite the `Move (1D / 1M)` column header.

3. **V3 — Causal & Economic Logic (`PASS`):**
   - Copper overcapacity → negative ore-processing fees → >=10% smelter output cut proposal: sound.
   - Aluminum Middle East restarts + rising Indonesian exports + weak Chinese winter demand → -4.52% price drop: sound.
   - China 10-year bond yield explanation ("when nervous investors rush into safe government debt, yields fall"): accurate and clear.
   - Offshore yuan strengthening ("fewer yuan per dollar" on `-0.57%`): accurate and clear.
   - India solar-cell cutoff tradeoff (protects integrated cell makers vs. higher costs/delays for standalone panel assemblers): sound.

4. **V4 — Epistemic Tag Discipline (`PASS`):**
   - Both `REPORTED` items (Baidu's scrubbed GitHub logs and Apiiro's Philippine Coast Guard cyberespionage report) are properly attributed and hedged (`"reportedly"` / caveats on physical custody vs. overseas cloud).
   - All quarantined `ALLEGED_NARRATIVE_OP` and unconfirmed rumors (Taipei Times TAO disinfo, CGTN Taipei drone shot, COPHC Gwadar-to-Karachi relocation) were properly excluded.

5. **V5 — Plain-English Readability & Zero Jargon (`PASS` with 1 minor polish):**
   - Zero unexplained specialist China acronyms; PBOC, MOFCOM, CMC, CGB, TC/RCs, DUV/EUV, EDA, NDAA, CBDC, CCG/PCG, HVGP, MAC/TAO, KMT/DPP, ALMM/MNRE, CPEC, MoUs, and NBS were all translated into crisp plain English.
   - Every card has an orienting `The backstory` for a cold reader and a concrete `What happens next`.
   - *Minor polish:* Replace `~335 bps below US 10Y` in the Markets table with `~3.35 percentage points below US 10Y`.

6. **V6 — Edition Scope & Domain Coverage (`PASS`):**
   - Daily 24–36h scope respected; unchanged watches kept in `What to Watch Next`; zero stock-picking advice; no weekly-only sections included.
