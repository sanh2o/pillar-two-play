# EXECUTIVE_BRIEF — PillarTwoPlay (Tier 0)

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

**One-line finding:** Under central corporate adjustment friction calibrated to 2023 OECD CbCR Table I (`N = 250,000` synthetic MNEs, `55` jurisdictions), universal QDMTT adoption suppresses the feared QRTC arms race (**H1 `FALSIFIED`**) and lifts global equilibrium net tax revenue from **\$1,611.4B** to **\$1,941.2B** (3-solver spread `0.12%`, `ε-Nash ≤ 0.045%`). High corporate mobility (`low κ`) re-opens **\$55.3B–\$116.3B** of Art. 3.2.4 QRTC leakage — which a **4-clause Zero-SBIE Lower-Floor treaty (`r* = 11.87%`)** or a **5-clause Pure Formulary Minimum Tax** eliminates with **`0` >100% EMTR cliffs** and **≥95.2% Nash revenue retention** (**H3 `SUPPORTED`**).

| Gate / Experiment | Key Metric | Verdict / Status |
|---|---|:---:|
| **G1 Statutory Engine & Fuzzing** | All 105 numbered May 2025 OECD examples have a test: 81 call the engine with the example's figures, 13 with simplified figures, 11 do not use it; `C1–C8` Z3/Hypothesis cliffs; Numba and Decimal agree within `1e-9`, including losses and negative tax | **Corrected 2026-12-25** ([CORRECTIONS.md](CORRECTIONS.md)) |
| **G2 Population Calibration** | `N = 250,000` MNEs (`1,514,637` cells), `55` ISO-3 jurisdictions, **`0.000000%` L1 error** vs. 2023 OECD CbCR | **Frozen** (`prereg-v1`) |
| **G3 H1 — QRTC Arms Race** | Central QRTC **`$0.0B`** (erosion `-232.8%`); `low κ` QRTC `$55.3B` (`2024`) / `$116.3B` (`2033`) | **`FALSIFIED`** |
| **G3 H2 — SBIE Reallocation** | Haven profit share `12.85% → 13.58%` (`-5.71%` rel drop); Dev Hub rev `+11.97%` vs EM `+11.71%` | **`FALSIFIED`** |
| **G3 Robustness (`128`-pt Sobol)** | Median net rev **`$1,983.7B`** (`p5–p95`: `$1,934.2B–$2,037.5B`); 3-solver spread `0.12%` | **18/18 `< 0.07%` `ε-Nash`** |
| **G4 H3 — Treaty Simplification** | `M3` (`4` clauses, `r* = 11.87%`, `95.22%`, `0` cliffs) & `M5` (`5` clauses, `95.94%`, `0` cliffs, EM `36.77%`) | **`SUPPORTED`** (`7` qualify) |

### Policy & Research Implications
- **Where enacted GloBE succeeds:** QDMTT priority converts cross-border top-up tax into domestic collections (55/55 equilibrium adoption), holding QRTC outlays near zero when real capital relocation is moderately costly.
- **Where enacted GloBE remains fragile:** Under `low κ` mobility, Art. 3.2.4 QRTC denominator asymmetry leaks **\$55.3B** (`2024`) to **\$116.3B** (`2033`). Closing that single asymmetry (`M2_Symmetric_Credit_GloBE`) cuts `low κ` QRTC leakage from **\$55.3B → \$0.3B** (`99.5%` reduction).
- **Complexity deadweight:** Four structural clauses (`M3`) or five formulary clauses (`M5`) match `95.2%–95.9%` of enacted GloBE's 18-clause central Nash revenue with zero hard `>100%` EMTR cliffs.

### Key Caveats
Partial-equilibrium model (zero WTO SCM litigation, treaty overrides, legislative lags, or GE wage/price feedback); `PREREG_V1.md` untouched (SHA-256 `96542fd00ee7780b…`), with 4 dimensional refinements disclosed in [G3_EQUILIBRIUM_REPORT.md](../docs/G3_EQUILIBRIUM_REPORT.md). Under the `low κ` stress test, `M5_Pure_Formulary_Minimum_Tax` converged to `ε-Nash = 0.3056%` (central `M5`: `0.0259%`).

**Artifacts:** [pillar_two_play.pdf](../paper/pillar_two_play.pdf) · [G3_EQUILIBRIUM_REPORT.md](G3_EQUILIBRIUM_REPORT.md) · [G4_PARETO_REPORT.md](G4_PARETO_REPORT.md) · [SHORT_60S.md](SHORT_60S.md) · Owner Observatory: `/pillar-two-play/` (owner-only FrontDoor route)
