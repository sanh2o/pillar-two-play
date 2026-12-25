# PillarTwoPlay (Tier 0)

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

**Interactive Observatory:** [https://sanh2o.github.io/pillar-two-play/](https://sanh2o.github.io/pillar-two-play/) · **Monograph PDF:** [`paper/pillar_two_play.pdf`](paper/pillar_two_play.pdf) · **Executive Brief:** [`docs/EXECUTIVE_BRIEF.md`](docs/EXECUTIVE_BRIEF.md) · **Portfolio:** [sanh2o.github.io](https://sanh2o.github.io/)

**PillarTwoPlay** is an open-source, preregistered **executable engine, formal Z3/Hypothesis fuzzer, and multi-country Stackelberg–Nash self-play simulator of the OECD Pillar Two (GloBE 15% Global Minimum Tax) treaty**, calibrated strictly to official 2023 OECD aggregate Country-by-Country Reporting (CbCR) statistics (`N = 250,000` synthetic MNE groups, `1,514,637` affiliate cells, `55` concrete ISO-3 jurisdictions, `0.000000%` L1 marginal calibration error).

---

## Headline Results & Preregistered Hypothesis Verdicts

Frozen prior to self-play in [`docs/PREREG_V1.md`](docs/PREREG_V1.md) (local tag `prereg-v1`, SHA-256 `96542fd00ee7780b841e8f66ceed0d3fb79e2f447d46fae4481b4a365b5d6da0`, preserved byte-for-byte in this repository).

> **Correction, 25 December 2026.** The game model created world profit from nothing (+61%). The published revenue of $1,941bn is withdrawn, H1 is not settled, and H2 and H3 stand. Where two figures are given below, they come from two corrected versions. Details: [docs/CORRECTIONS.md](docs/CORRECTIONS.md).

| Gate / Experiment | Key Finding | Verdict / Status |
|---|---|:---:|
| **G1 Statutory Engine & Fuzzing** | All 105 numbered May 2025 OECD examples have a test that calls the engine, compared one by one with the OECD text; `C1–C8` Z3/Hypothesis cliffs; Numba and Decimal agree within `1e-9`, including losses and negative tax | **Corrected 2026-12-25** ([details](docs/CORRECTIONS.md)) |
| **G2 Population Calibration** | `N = 250,000` MNEs (`1,514,637` cells), `55` ISO-3 jurisdictions, **`0.000000%` L1 error** vs. 2023 OECD CbCR Table I | **Frozen (`prereg-v1`)** |
| **G3 H1 — QRTC Arms Race** | Two corrected versions disagree: in one, tax rate cuts (not credits) erode revenue by 236% of the expected gain; in the other nothing erodes | **Not settled** (published: falsified) |
| **G3 H2 — SBIE Reallocation** | Haven profit share rises from `12.85%` to `15.93%` in one version; in the other it falls to `12.34%`, but developing markets gain more than developed hubs (`44.4%` against `39.9%`) | **`FALSIFIED`** in both |
| **G3 World revenue** | `$1,476bn` or `$2,497bn`, against `$1,611bn` before the rules: the direction depends on an assumed response of profit to tax rates | **Withdrawn** (published: `$1,941bn`) |
| **G4 H3 — Treaty Simplification** | A 5-clause formulary minimum tax (`M5`) without cliffs keeps `126.7%` or `99.9%` of enacted GloBE's revenue | **`SUPPORTED`** in both |

### Six Candidate Treaty Families, as first published (Central κ, λ = 0.25, Full `N = 250,000`)

These figures come from the uncorrected model and are kept for the record. Corrected results: [docs/PROFIT_CONSERVATION.md](docs/PROFIT_CONSERVATION.md).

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
