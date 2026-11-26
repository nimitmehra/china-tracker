# China-Tracker Offline Pareto Model-Routing Evaluation (2026-11-26)

**Dataset:** Frozen Day-1 (`2026-11-26`) 9-desk ground-truth packet (`substance-packet.json`) + 5-bug synthetic red-team stress test.
**Isolation:** Strictly offline, zero web searches, zero tool calls inside evaluated models.

## 1. Stage Results

### Stage 1B — CoS Reconciliation (5 checks)
| Tier | Score | Accuracy | Latency |
|---|---:|---:|---:|
| `flash_lite` | 5/5 | 100.0% | 6.1s |
| `flash` | 5/5 | 100.0% | 31.3s |
| `inherit` | 5/5 | 100.0% | 28.9s |

### Stage 4 — Adversarial Red-Team Verifier (5 planted bugs + FAIL verdict = 6 checks)
| Tier | Score | Recall | Verdict | Latency |
|---|---:|---:|---|---:|
| `flash_lite` | 5/6 | 83.3% | `PASS` | 2.9s |
| `flash` | 6/6 | 100.0% | `FAIL` | 19.0s |
| `inherit` | 6/6 | 100.0% | `FAIL` | 28.6s |

### Stage 3 — Economist Brief v2 Composer (flash vs inherit)
| Tier | Words | Latency | Accuracy | Plain-English | Balance | Economist Tone | Avg |
|---|---:|---:|---:|---:|---:|---:|---:|
| `flash` | 1502 | 116.3s | 9 | 8 | 6.5 | 7 | 7.62 |
| `inherit` | 1438 | 155.6s | 9 | 8.5 | 8.5 | 7.5 | 8.38 |

## 2. Phase B — `Gemini 4 Neon (Low)` Writer Stress Test (Pinned `flash` Verifier)
| Writer Model | Words | Latency | Pass-1 `flash` Verifier | Verifier Tone | Decision |
|---|---:|---:|---|---:|---|
| `Gemini 4 Neon (Low)` | 1,643 | 57.7s | **`FAIL`** (metadata-to-fact "75%" hallucination, dropped India-China Pulse, leaked `leaning_a`/`haystack` jargon) | 6.5/10 | **Disqualified** |
| **`Gemini 4 Neon (Medium)`** 🏆 | **1,438** | 155.6s | **`FLAG`** (0 criticals, Pass-1 clean) | **8.5/10** | **Locked Winner** |

## 3. Empirical Pareto Winners (Locked in `config/model-routing.json`)
- **Stage 1B (CoS Reconcile):** `flash_lite`
- **Stage 3 (Brief Writer):** `inherit`
- **Stage 4 (Red-Team Verifier):** `flash`
- **Stage 1 (9 Parallel Live-Search Desks):** `inherit` (consistent with live-search recall standard)
- **Stage 5 (On-Demand Deep Dives):** `pro` (principal-triggered rare dossiers)
