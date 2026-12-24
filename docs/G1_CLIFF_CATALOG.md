# G1_CLIFF_CATALOG — Formal Z3 & Hypothesis Statutory Cliff Audit

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

Generated: `2026-12-24T20:34:04Z` via `main/src/selfplay/cliff_fuzzer.py` (Priority-1, 10 threads).
Every Z3 SMT proof was independently re-evaluated and verified in exact `Decimal` statutory arithmetic (`globe_engine.evaluate_group`).

## Verified Statutory Cliffs & Inequities (C1–C8)

| ID | Finding | OECD Citation | Category | Key Metric | Decimal Verified |
|---|---|---|---|---|:---:|
| `C1` | De Minimis Profit Threshold Cliff (€1M) | GloBE Model Rules Art. 5.5.1 | `EMTR_CLIFF` | **`15,000,000.00%`** | ✅ |
| `C2` | De Minimis Revenue Threshold Cliff (€10M) | GloBE Model Rules Art. 5.5.1 | `EMTR_CLIFF` | **`13,500,000.00%`** | ✅ |
| `C3` | Transitional CbCR Safe Harbour ETR Cliff & Once-Out-Always-Out Lock-out | Dec 2022 Safe Harbours AG (FY 2025 16% threshold) | `EMTR_CLIFF_HYSTERESIS` | **`50,000,015.00%`** | ✅ |
| `C4` | 5-Year DTL Recapture Retroactive Cliff (Art. 4.4.4) | GloBE Model Rules Art. 4.4.4 & Jun 2024 AG | `TIMING_CLIFF` | **`recapture=100`** | ✅ |
| `C5` | Negative-ETR Additional Current Top-up Tax Discontinuity | GloBE Model Rules Art. 4.1.5 & Feb 2023 AG | `LOSS_YEAR_DISCONTINUITY` | **`topup=30.00`** | ✅ |
| `C6` | Horizontal Inequity: QRTC/MTTC vs Non-Refundable Tax Credit (10.00 pp gap) | GloBE Model Rules Art. 3.2.4 vs Art. 4.1.3(b) & Jul 2023 AG | `HORIZONTAL_INEQUITY` | **`10.00 pp`** | ✅ |
| `C7` | Horizontal Inequity: Jurisdictional Blending vs Separate Entity Topology (7.50 pp gap) | GloBE Model Rules Art. 5.1.1 & Art. 5.6 (MOCE subgrouping) | `HORIZONTAL_INEQUITY` | **`7.50 pp`** | ✅ |
| `C8` | Zero-Substance Arbitrage: Non-Refundable Credit -> QRTC/MTTC Redesign | GloBE Model Rules Art. 3.2.4 & Jul 2023 AG | `ZERO_SUBSTANCE_ARBITRAGE` | **`saved=5000000.00000`** | ✅ |

## Hypothesis Property Fuzzer & Parity Audit

- Random examples tested: **`200`**
- `EMTR > 100%` hits discovered: **`51`**
- Max observed EMTR (100 EUR step): **`150,012.00%`**
- Max Numba vs. Decimal relative error: **`1.940e-16`** (gate `< 1e-9`)

## Numba Vectorized Throughput Benchmark (`50,000 × 50` = 2.5M cells)

- Elapsed time (warm JIT, 10 threads): **`0.0406 s`**
- Throughput: **`1,230,103.8` MNEs/s** (`61,505,191` cells/s)

## Neutrality Note

All findings are purely mathematical properties of enacted statutory rules evaluated on synthetic inputs. Zero real corporations are named or accused.
