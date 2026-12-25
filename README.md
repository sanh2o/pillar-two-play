# PillarTwoPlay (Tier 0)

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

**Interactive Observatory:** [https://sanh2o.github.io/pillar-two-play/](https://sanh2o.github.io/pillar-two-play/) · **Monograph PDF:** [`paper/pillar_two_play.pdf`](paper/pillar_two_play.pdf) · **Executive Brief:** [`docs/EXECUTIVE_BRIEF.md`](docs/EXECUTIVE_BRIEF.md) · **Portfolio:** [sanh2o.github.io](https://sanh2o.github.io/)

**PillarTwoPlay** is an open-source, preregistered **executable engine, formal Z3/Hypothesis fuzzer, and multi-country Stackelberg–Nash self-play simulator of the OECD Pillar Two (GloBE 15% Global Minimum Tax) treaty**, calibrated strictly to official 2023 OECD aggregate Country-by-Country Reporting (CbCR) statistics (`N = 250,000` synthetic MNE groups, `1,514,637` affiliate cells, `55` concrete ISO-3 jurisdictions, `0.000000%` L1 marginal calibration error).

---

## Headline Results & Preregistered Hypothesis Verdicts

Frozen prior to self-play in [`docs/PREREG_V1.md`](docs/PREREG_V1.md) (local tag `prereg-v1`, SHA-256 `96542fd00ee7780b841e8f66ceed0d3fb79e2f447d46fae4481b4a365b5d6da0`, preserved byte-for-byte in this repository).

| Gate / Experiment | Key Finding | Verdict / Status |
|---|---|:---:|
| **G1 Statutory Engine & Fuzzing** | All 105 numbered May 2025 OECD examples have a test: 81 call the engine with the example's figures, 13 with simplified figures, 11 do not use it; `C1–C8` Z3/Hypothesis cliffs; Numba and Decimal agree within `1e-9`, including losses and negative tax | **Corrected 2026-12-25** ([details](docs/CORRECTIONS.md)) |
| **G2 Population Calibration** | `N = 250,000` MNEs (`1,514,637` cells), `55` ISO-3 jurisdictions, **`0.000000%` L1 error** vs. 2023 OECD CbCR Table I | **Frozen (`prereg-v1`)** |
| **G3 H1 — QRTC Arms Race** | Central QRTC **`$0.0B`** (erosion `-232.8%`); `low κ` QRTC `$55.3B` (`2024`) / `$116.3B` (`2033`) | **`FALSIFIED`** |
| **G3 H2 — SBIE Reallocation** | Haven profit share `12.85% → 13.58%` (`-5.71%` rel drop); Dev Hub rev `+11.97%` vs EM `+11.71%` | **`FALSIFIED`** |
| **G3 Robustness (`128`-pt Sobol)** | Median net rev **`$1,983.7B`** (`p5–p95`: `$1,934.2B–$2,037.5B`); 3-solver spread `0.12%` | **18/18 `< 0.07%` `ε-Nash`** |
| **G4 H3 — Treaty Simplification** | `M3` (`4` clauses, `r* = 11.87%`, `95.22%`, `0` cliffs) & `M5` (`5` clauses, `95.94%`, `0` cliffs, EM `36.77%`) | **`SUPPORTED`** (`7` qualify) |

### Six Candidate Treaty Families (Central κ, λ = 0.25, Full `N = 250,000`)

| Mechanism | Clauses | Floor `r*` | Cliffs | Central Rev ($B) | Retained | EM Share | Low-κ QRTC ($B) | `ε-Nash` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `M1_Enacted_GloBE_2024` | 18 | 15.00% | 4 | 1,941.2 | 100.00% | 36.01% | 55.3 | `0.0454%` |
| `M1b_Enacted_GloBE_2033` | 18 | 15.00% | 4 | 2,028.0 | 104.47% | 36.06% | 116.3 | `0.0264%` |
| `M2_Symmetric_Credit_GloBE` | 14 | 15.00% | 3 | 1,941.2 | 100.00% | 36.01% | 0.3 | `0.0454%` |
| `M3_Zero_SBIE_Lower_Floor` | 4 | 11.87% | **0** | 1,848.5 | **95.22%** | 36.42% | 1.0 | `0.0004%` |
| `M4_Smooth_Taper_CliffFree_GloBE` | 9 | 15.00% | **0** | 1,941.2 | 100.00% | 36.01% | 0.3 | `0.0454%` |
| `M5_Pure_Formulary_Minimum_Tax` | 5 | 15.00% | **0** | 1,862.3 | **95.94%** | **36.77%** | 10.6† | `0.0259%` |

†Under the `low κ` stress test, `M5_Pure_Formulary_Minimum_Tax` converged to `ε-Nash = 0.3056%` (all other central and `low κ` runs `< 0.08%`).

---

## Repository Contents

- `src/globe_engine/` — Exact `Decimal` reference engine + Numba-parallel vectorized engine (Articles 1–10 + 2023–2025 Administrative Guidance)
- `src/selfplay/` — Z3/Hypothesis cliff fuzzer, inverted-index CSR game kernel, 3 independent Stackelberg–Nash solvers, Sobol runner
- `src/redesign/` — Generalized treaty simplification kernel, cliff auditor, and Pareto frontier search (`M1`–`M6`)
- `data/` — Compact aggregate derived outputs only (`g1..g4` JSON/CSV + `jurisdictions_55.yaml`; zero raw archives, `.parquet`, or synthetic individual MNE blobs)
- `docs/` — Frozen `PREREG_V1.md`, `G1_CLIFF_CATALOG.md`, `G2_CALIBRATION_AUDIT.md`, `G3_EQUILIBRIUM_REPORT.md`, `G4_PARETO_REPORT.md`, `EXECUTIVE_BRIEF.md`, `SHORT_60S.md`
- `paper/` — LaTeX source, reproducible matplotlib figure script, and compiled 6-page monograph `pillar_two_play.pdf`
- `site/` — Zero-CDN static D3 v7 interactive observatory served on GitHub Pages
- `tests/` — OECD Illustrative Examples tests (limits in `docs/CORRECTIONS.md`), vectorized parity test, Z3/Hypothesis verified cliff tests, and public release integrity tests

## Quickstart & Reproducibility

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q tests/
```

Core statutory arithmetic, Z3 proofs, equilibrium solvers, and Pareto searches are **100% deterministic / zero-LLM**. See [`docs/G3_EQUILIBRIUM_REPORT.md`](docs/G3_EQUILIBRIUM_REPORT.md) for the Implementation Calibration Note disclosing the four dimensional refinements applied alongside untouched `PREREG_V1.md`.

## Limitations & Neutrality

This is partial-equilibrium computational research on synthetic MNE aggregates calibrated solely to public 2023 OECD statistics. Unmodeled institutional constraints include WTO SCM subsidy litigation, bilateral tax-treaty overrides, domestic legislative lags, general-equilibrium wage/price responses, and real firm-level heterogeneity. Zero real corporations are named or accused. Released under the [MIT License](LICENSE).
