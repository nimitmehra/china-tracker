# Verification Report — 2026-11-28 (Daily Edition)

- **Verdict:** `FLAG` (0 critical failures; 5 minor polish items / 6 inline corrections applied)
- **Claims Checked:** 46
- **Economist Tone & Craft Score:** 8.5 / 10

---

## 1. Check-by-Check Audit Summary (V1–V10)

| Check | Result | Notes |
|---|---|---|
| **V1 — Factual & Attribution Accuracy** | Minor issues | All core claims trace cleanly to `cos-reconciliation.md`, `graph_changelog`, and Desks 01–08. Minor attribution slips fixed inline: `CNXT` is an ETF (`ChiNext ETF`, not index); Dacheng Bay used eight civilian vessels including barges (four barges, two semi-submersibles, two powered craft); DeepSeek commissioned Concordia AI's audit; `*China Daily*` framed Yaogan-49 while `*Xinhua*` / `*Global Times*` framed Senkaku patrols. |
| **V2 — Epistemic Tag Drift** | PASS | Zero `REPORTED` claims elevated to confirmed fact. Moonshot Kimi K4 / Zhipu GLM-5.5 delays, 9M-2026 Africa export surge (+24.5% / ~$203B), five vacant CMC seats, and *Zhejiang Xuanchuan* WeChat pushback all retain explicit `reportedly` hedging. |
| **V3 — Numeric & Market Provenance** | Minor polish | Every figure in Section III and the prose matches `market_data_compact` or dated desk/changelog records (`1.60%–1.61%`, `3.0%/3.5%`, `1.25%`, `~333 bps`, `6.6541`, `6.6480`, `6.7075`, `$30.75`, `$35.40`, `+4.24%`, `+11.43%`, `HK$53.40`, `+16.39%`, `HK$1.81`, `-17.73%`, `+20.1%`, `+100%`, `40% unguarded`, `~350` DUV scanners, `RMB 347.10`, `-48%`, `$27B+`, `₹11,000-crore`). Standardized rounded values (`HK$7.63` -> `HK$7.625`, `4.94%` -> `4.936%`, `$5.52` -> `$5.517`, and 1M deltas) to match `market_data_compact` verbatim. |
| **V4 — Date & Year-Stale Check** | Minor polish | Window (`2026-11-26 14:38` to `2026-11-28 16:57 IST`) matches `pulled_ist`. Fixed Bottom Line tense on Nathu La ("closed for winter" -> "closing November 30"). |
| **V5 — Plain-English & "So What?" Audit** | Minor polish | Central Huijin, PBOC, LPR, MOFCOM, Military-Civil Fusion, CMC, CCDI, *Zhejiang Xuanchuan*, NDRC, and STAR Market are all cleanly explained. Spelled out `gallium, germanium, antimony, and graphite` (replacing `Ga/Ge/Sb`), `Main Line-1 (ML-1)`, `Yaogan-49 satellite`, and added a brief MATCH Act parenthetical. All Section III `Sector` labels specify their sector. |
| **V6 — Domain Balance & Non-US Protection** | PASS | No desk exceeds 50% of Section I (Desks 02/09 ~22%, Desk 03/06 ~20%, Desk 06/04 ~20%, Desk 05 ~19%, Desk 01 ~16%). Strong non-US coverage across the Netherlands, EU/France, Africa, Japan/ROK/ASEAN, Taiwan Strait, and Senkaku/Diaoyu. |
| **V7 — Guaranteed India–China Pulse** | PASS | Section II faithfully summarizes Desks 07 & 08 (TBMs / *Global Times* ₹11,000-crore pushback, Jan 10 rare-earth pause & magnet licensing, Nathu La Nov 30 winter closure, LAC stability, Pakistan Tiangong call vs. Gwadar/ML-1 NDRC stall, Myanmar ICJ/Rakhine/Bangladesh CMBEC, Sri Lanka visas). |
| **V8 — Mirror-Framing & Both-Sides** | PASS | Domestic state optimism (*Xinhua*, *China Daily*, *Zhejiang Xuanchuan*) balanced against bond yields, Vanke, *Caixin*, and WeChat commenters; wider-world and India state vs. counterparty views cleanly paired. |
| **V9 — Graph & Trigger Discipline** | PASS | *The Signal You Might Miss* directly reflects R8's cross-domain cascade (`peoples-bank-of-china` / `china-cgb-lgfv-debt-complex` -> `anti-involution-campaign` -> `ustr-section-301-excess-capacity-2026` & `eu-hybrid-safeguard-2026-2614`). No trigger falsely marked `active`/`fired`. |
| **V10 — Word Budget, Dedup & Tone** | Minor polish | Original prose (~1,792w) slightly exceeded the 1,700w Daily ceiling; trimmed redundant phrasing inline to bring total under 1,700w with zero stock-picking advice and zero internal pipeline jargon. |

---

## 2. Key Claims Verified (Sample of 46 Checked)
1. **State Council "national team" & Central Huijin readout (Nov 27):** Verified via Desk 02 B1 & `china-cgb-lgfv-debt-complex` (`CONFIRMED_ACTION`).
2. **Equity moves (ASHR $30.75, +4.24%; CNXT $35.40, +11.43%; SMIC HK$53.40, +16.39% 1D / +18.77% 1M):** Verified verbatim via `market_data_compact`.
3. **10Y CGB yield (1.60%–1.61%), 1Y/5Y LPR (3.0%/3.5%, 18th month flat), o/n reverse repo (1.25%), US 10Y (4.936%, ~333 bps spread):** Verified via `graph_changelog` & `key_barometers`.
4. **China Vanke (HK$1.81, +4.02% 1D / -17.73% 1M; 5% upfront, 95% deferred 3 years, Dec 8 vote):** Verified via `china-vanke` (`CONFIRMED_ACTION`, trigger `active`) & `market_data_compact`.
5. **Oct industrial profits (+20.1% YoY; AI electronics +100%) & CFLP import logistics (-0.6% YoY; crude -15.1%):** Verified via `national-bureau-of-statistics` (`CONFIRMED_ACTION`).
6. **USD/CNY 6.6541 (-0.15% 1D / -0.10% 1M), USD/CNH 6.6480, PBOC fixing 6.7075 (~534 pips weaker):** Verified via `pboc-cfets-fx-regime` & `key_barometers`.
7. **US BIS Nov 19 cloud rule & Moonshot Kimi K4 / Zhipu GLM-5.5 delays:** Verified as `REPORTED` via Desk 03 B1 & `cos-reconciliation.md` R2.
8. **DeepSeek V4 Pro Concordia AI audit (40% unguarded shutdown bypass):** Verified via Desk 03 A1 (`CONFIRMED_ACTION`).
9. **Dutch Minister Sjoerd Sjoerdsma MATCH Act pushback ("not the boss of Veldhoven", ~350 ASML DUV scanners):** Verified via Desk 06 B1 & `nvidia-china-corridor` (`CONFIRMED_ACTION`).
10. **EU Dec 1 hybrid cap, MOFCOM WTO reservation, BYD–INEOS Hambach (900-worker) talks:** Verified via Desk 06 A1 & Desk 04 A1 (`CONFIRMED_ACTION`).
11. **China–Africa 9M-2026 exports (+24.5% to ~$203B), Kyoto ASEAN+3 payments group, IAEA ROK objection:** Verified via `ustr-section-301-excess-capacity-2026` (`REPORTED`), `sanae-takaichi` (`CONFIRMED_ACTION`), `china-rok-fta-phase-2` (`CONFIRMED_ACTION`).
12. **Dacheng Bay 800m floating bridge (8 civilian vessels, ~280 km from Taiwan), 33 sorties / 8 PLAN ships (Nov 28), CMC 5/7 vacancies:** Verified via Desk 05 B1 (`CONFIRMED_ACTION`) & `central-military-commission` (`REPORTED`).
13. **Chen Jining vacancy (4 days post-Nov 24 CCDI probe), Zhu Zhongming meeting, *Zhejiang Xuanchuan* pushback:** Verified via Desk 01 A1 (`CONFIRMED_ACTION`) & B1 (`REPORTED`).
14. **India TBM Nov 18 controls, *Global Times* ₹11,000-cr pushback, Jan 10 rare-earth pause, Nathu La Nov 30 closure:** Verified via Desk 07 (`CONFIRMED_ACTION`).
15. **Pakistan Tiangong call (Nov 28), NDRC Gwadar/ML-1 talks (Nov 27), Myanmar ICJ/CMBEC, Sri Lanka visas:** Verified via Desk 08 (`CONFIRMED_ACTION`).
16. **Goldman Sachs Unitree Sell (RMB 347.10, -48%), CATL Robin Zeng (TRL 4/9, 2027/2030), Huawei Ren Zhengfei ($27B+ R&D):** Verified via Desk 04 & `graph_changelog` (`CONFIRMED_ACTION`).
17. **ICBC (HK$7.625, -2.74% 1D / -1.99% 1M), BYD (HK$59.00), CATL (RMB 215.89), Copper ($5.517/lb), Brent ($95.44/bbl), REMX ($45.42), LIT ($55.27), lithium carbonate (RMB 84k–88k/mt):** Verified via `market_data_compact` & `anti-involution-campaign`.

