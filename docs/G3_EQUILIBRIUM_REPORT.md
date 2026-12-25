# G3_EQUILIBRIUM_REPORT — Multi-Country Stackelberg-Nash Self-Play

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

> **Correction, 25 December 2026.** The game model behind these results created world profit from nothing (+61%). The revenue figure of $1,941bn is withdrawn, H1 is not settled, and H2 and H3 stand. The tables below are kept as published. See [CORRECTIONS.md](CORRECTIONS.md).

Generated: `2026-12-24T21:18:18Z` · Runtime: **`670.9 s`** (10 CPU threads, Priority-1, zero ZeroGPU burns, zero LLM calls).
Frozen preregistration: `PREREG_V1.md` (tag `prereg-v1`, SHA-256 `96542fd00ee7780b…`).
Population: **`N = 250,000`** synthetic MNEs (`1,514,637` active cells) across **`55`** jurisdictions (2023 OECD CbCR Table I).

## Implementation Calibration Note

Immutable `PREREG_V1.md` (tag `prereg-v1`) is untouched. Four dimensional/statutory refinements were applied inside `game_kernel.py` to keep the Stackelberg-Nash game economically well-posed and aligned with statutory GloBE mechanics:
- **Stock-to-flow conversion & 10-year adjustment-cost scaling (`DELTA_K = 0.10`, `PAYROLL_SUB_SHARE = 0.25`):** Annualized tangible-asset user-cost/depreciation flow replaces the raw balance-sheet asset stock in the cash-subsidy base (`0.25 * payroll + 0.10 * assets`), relocation incentives, and sovereign welfare (`U[j] = net_tax_rev[j] + λ * (Δpayroll[j] + 0.10 * Δassets[j])`). Payroll, asset, and blending friction parameters are capitalized consistently via `c = κ / DELTA_K` (`kappa_qrtc` remains in annual rate units).
- **Smooth bounded reallocation (`tanh`):** Hard clamps are replaced by smooth `M * tanh(raw / M)` with `M_profit = 0.45` and `M_subst = 0.35`, matching local quadratic KKT slopes near zero without discontinuous bang-bang clamp kinks.
- **Revealed-preference domestic CIT semi-elasticity (`eta_cit[j] = clip(1 / r0_mean[j], 3.0, 8.0)`):** Behavioral best response multiplies positive-profit baseline by `exp(-eta_cit[j] * (cit[j] - cit0[j]))` clipped to `[0.50, 1.50]`, placing each jurisdiction's baseline `cit0[j]` near its interior pre-GloBE Laffer optimum (`behavioral_br=False` leaves baseline unscaled for exact OECD/Decimal parity).
- **Exact Art. 3.2.4 QRTC net-EMTR & active-SBIE margin:** Effective tax rate with QRTC is `etr_q = loc_r / (1 + q_eff)`, `sbie_frac = min(1, sbie / max(p0 * (1 + q_eff), 1))`, `tu_rate = max(0, 0.15 - etr_q) * (1 + q_eff) * (1 - sbie_frac)`, and `emtr_net = loc_r + tu_rate - q_eff`. SBIE relocation incentives are multiplied by `sbie_margin = clip((gi_now - sb_now) / max(0.05 * gi_now, 1), 0, 1)` so affiliates already fully shielded by SBIE receive zero spurious relocation incentive.
- **Loss years (stated 2026-12-25):** every group is assumed to elect the Excess Negative Tax Expense carry-forward (Art. 4.1.5, February 2023 AG), so a loss year brings no top-up. The later tax from that carry-forward is outside this one-year model. `docs/CORRECTIONS.md` gives the results without this assumption.

## 1. Headline Equilibrium Comparison (2024 SBIE, Central `λ = 0.25`)

| Scenario | Local CIT ($B) | Top-Up ($B) | QRTC Outlay ($B) | Subsidy ($B) | Net Tax Rev ($B) | Gain vs Pre-GloBE ($B) | Retained vs Static |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pre-GloBE Baseline (2023 OECD) | 1,611.4 | 0.0 | 0.0 | 0.0 | 1,611.4 | +0.0 | **0.0%** |
| Static GloBE (2024 SBIE, no BR) | 1,611.4 | 99.1 | 0.0 | 0.0 | 1,710.5 | +99.1 | **100.0%** |
| Corporate BR Only (`central κ`) | 1,538.6 | 114.3 | 0.0 | 0.0 | 1,652.9 | +41.5 | **41.8%** |
| 55-Country Nash (`low κ`, `λ=0.25`) | 845.7 | 953.4 | 55.3 | 0.0 | 1,743.8 | +132.3 | **133.5%** |
| 55-Country Nash (`central κ`, `λ=0.25`) | 1,357.3 | 583.9 | 0.0 | 0.0 | 1,941.2 | +329.8 | **332.8%** |
| 55-Country Nash (`high κ`, `λ=0.25`) | 1,403.2 | 555.6 | 0.0 | 0.0 | 1,958.9 | +347.4 | **350.6%** |
| Static GloBE (2033 steady SBIE) | 1,611.4 | 121.5 | 0.0 | 0.0 | 1,733.0 | +121.5 | **100.0%** |
| 55-Country Nash (`central κ`, 2033) | 1,358.9 | 669.1 | 0.0 | 0.0 | 2,028.0 | +416.6 | **342.7%** |

## 2. Preregistered Hypothesis Verdicts (`PREREG_V1.md` Diff)

| Hypothesis | Verdict | Key Empirical Evidence | Preregistered Criterion |
|---|:---:|---|---|
| **H1** (QRTC Arms Race) | **`FALSIFIED`** | Central erosion **`-232.8%`** (`low`: `-33.5%`, `high`: `-250.6%`), QRTC outlay **`$0.0B`** | Supported if central erosion >= 10%; falsified if max across low/central/high < 5%. |
| **H2** (SBIE Reallocation) | **`FALSIFIED`** | Haven share `12.85% → 13.58%` (`-5.71%` rel drop); Dev Hub rev `+11.97%` vs EM `+11.71%` | Supported if haven share drops >= 2% rel AND DEVELOPED_HUB rel gain > DEVELOPING_MARKET; falsified otherwise. |
| **H3** (Treaty Simplification) | `DEFERRED_TO_G4` | Scheduled for Gate G4 (`redesign/`) | Evaluated in Gate G4 treaty simplification Pareto frontier. |

## 3. Three-Solver Cross-Check (`central κ`, `λ = 0.25`, `2024` SBIE)

| Solver | `ε-Nash` Residual | Worst Jur | Converged (`<0.1%`) | Net Tax Rev ($B) | QRTC Outlay ($B) | Retention |
|---|---:|:---:|:---:|---:|---:|---:|
| `IBR_FictitiousPlay` | `0.04541%` | `MUS` | ✅ | 1,941.2 | 0.0 | 332.75% |
| `Evolutionary_SelfPlay` | `0.00000%` | `USA` | ✅ | 1,941.1 | 0.0 | 332.66% |
| `Differentiable_Relaxation` | `0.00000%` | `USA` | ✅ | 1,938.9 | 0.0 | 330.37% |

- Exact `Decimal` spot-check (`50` MNEs vs. Numba CSR): max relative error **`2.262e-16`** (gate `< 1e-9`).

## 4. Country-Group Distributional Shift (`central κ`, `λ = 0.25`, `2024` SBIE)

| Group | Pre-GloBE Rev ($B) | Nash Net Rev ($B) | Rev Δ (%) | Profit Share Pre→Eq | Δ Payroll ($B) | Δ Assets ($B) |
|---|---:|---:|---:|---|---:|---:|
| `DEVELOPED_HUB` | 859.4 | 962.3 | +11.97% | 46.97% → 47.43% | -3.1 | -6.9 |
| `CONDUIT_HAVEN` | 126.3 | 279.9 | +121.66% | 12.85% → 13.58% | +3.2 | +7.7 |
| `DEVELOPING_MARKET` | 625.7 | 699.0 | +11.71% | 40.18% → 38.99% | -0.1 | -0.8 |

## 5. 128-Point Sobol Global Sensitivity Sweep

| Metric | p5 | p25 | Median | p75 | p95 |
|---|---:|---:|---:|---:|---:|
| Net Tax Revenue ($B) | 1,934.17 | 1,943.85 | **1,983.68** | 2,030.37 | 2,037.51 |
| Retention vs Static (%) | 325.30 | 334.34 | **341.63** | 346.05 | 351.00 |
| QRTC Outlay ($B) | 0.00 | 0.00 | **0.00** | 0.00 | 0.00 |
| Subsidy Outlay ($B) | 0.00 | 0.00 | **0.00** | 0.00 | 0.00 |
| Conduit Haven Profit Share (%) | 13.22 | 13.69 | **13.72** | 13.79 | 13.87 |

## 6. Full Core Equilibrium Grid (`low / central / high κ` × `λ` × `sbie_year`)

| Scenario | `ε-Nash` | Converged | Net Tax Rev ($B) | QRTC ($B) | Subsidy ($B) | Retention (%) |
|---|---:|:---:|---:|---:|---:|---:|
| `central_lam0.0_fy2024` | `0.05568%` | ✅ | 1,941.3 | 0.0 | 0.0 | 332.89% |
| `central_lam0.0_fy2033` | `0.03161%` | ✅ | 2,028.0 | 0.0 | 0.0 | 342.77% |
| `central_lam0.25_fy2024` | `0.04541%` | ✅ | 1,941.2 | 0.0 | 0.0 | 332.75% |
| `central_lam0.25_fy2033` | `0.02638%` | ✅ | 2,028.0 | 0.0 | 0.0 | 342.73% |
| `central_lam0.5_fy2024` | `0.03517%` | ✅ | 1,941.1 | 0.0 | 0.0 | 332.62% |
| `central_lam0.5_fy2033` | `0.02116%` | ✅ | 2,027.8 | 0.0 | 0.0 | 342.55% |
| `high_lam0.0_fy2024` | `0.06809%` | ✅ | 1,958.9 | 0.0 | 0.0 | 350.58% |
| `high_lam0.0_fy2033` | `0.03939%` | ✅ | 2,044.0 | 0.0 | 0.0 | 355.90% |
| `high_lam0.25_fy2024` | `0.06483%` | ✅ | 1,958.9 | 0.0 | 0.0 | 350.57% |
| `high_lam0.25_fy2033` | `0.03772%` | ✅ | 2,044.0 | 0.0 | 0.0 | 355.90% |
| `high_lam0.5_fy2024` | `0.06157%` | ✅ | 1,958.9 | 0.0 | 0.0 | 350.57% |
| `high_lam0.5_fy2033` | `0.03605%` | ✅ | 2,043.9 | 0.0 | 0.0 | 355.84% |
| `low_lam0.0_fy2024` | `0.01971%` | ✅ | 1,879.2 | 42.3 | 0.0 | 270.15% |
| `low_lam0.0_fy2033` | `0.05858%` | ✅ | 1,899.3 | 99.7 | 0.0 | 236.81% |
| `low_lam0.25_fy2024` | `0.02265%` | ✅ | 1,743.8 | 55.3 | 0.0 | 133.51% |
| `low_lam0.25_fy2033` | `0.01537%` | ✅ | 1,816.1 | 116.3 | 0.0 | 168.37% |
| `low_lam0.5_fy2024` | `0.03993%` | ✅ | 1,702.0 | 53.3 | 3.2 | 91.43% |
| `low_lam0.5_fy2033` | `0.01679%` | ✅ | 1,772.3 | 130.2 | 5.6 | 132.32% |

## 7. Negative Results, Caveats & Structural Limitations

- **Where GloBE works as intended:** Top-up mechanisms (QDMTT/IIR/UTPR) place a hard floor on zero-tax statutory arbitrage when credits are non-refundable, inducing QDMTT adoption among sovereigns that prefer retaining domestic top-up tax over ceding it to foreign IIR/UTPR jurisdictions.
- **Solver/relaxation caveat:** All three solvers converge independently to `< 0.1%` `ε-Nash` on the full `N = 250,000` population; any minor differences in continuous `CIT`/`QRTC` corner choices reflect flat payoff plateaus near box constraints or discrete QDMTT tie-breaks.
- **Unmodeled institutional constraints:** WTO SCM subsidy challenges, bilateral tax-treaty overrides, domestic legislative lags, general-equilibrium wage/price responses, and real-world corporate heterogeneity beyond aggregate 2023 OECD CbCR Table I.
- **Neutrality statement:** All results describe mathematical properties of enacted statutory rules on synthetic MNE aggregates. Zero real companies are named or accused.
