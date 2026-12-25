# EXECUTIVE_BRIEF — PillarTwoPlay (Tier 0)

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

**One-line finding:** All 55 simulated countries adopt a domestic minimum tax, and a treaty of five clauses without cliffs keeps at least `99.9%` of the revenue of the enacted 18 (**H3 `SUPPORTED`**). Whether world revenue rises or falls is not settled: a correction on 25 December 2026 withdrew the published figure of \$1,941bn ([CORRECTIONS.md](CORRECTIONS.md)). Where two figures are given below, they come from two corrected versions.

| Gate / Experiment | Key Metric | Verdict / Status |
|---|---|:---:|
| **G1 Statutory Engine & Fuzzing** | All 105 numbered May 2025 OECD examples have a test that calls the engine, compared one by one with the OECD text; `C1–C8` Z3/Hypothesis cliffs; Numba and Decimal agree within `1e-9`, including losses and negative tax | **Corrected 2026-12-25** ([CORRECTIONS.md](CORRECTIONS.md)) |
| **G2 Population Calibration** | `N = 250,000` MNEs (`1,514,637` cells), `55` ISO-3 jurisdictions, **`0.000000%` L1 error** vs. 2023 OECD CbCR | **Frozen** (`prereg-v1`) |
| **G3 H1 — QRTC Arms Race** | Two corrected versions disagree: in one, tax rate cuts (not credits) erode revenue by 236% of the expected gain; in the other nothing erodes | **Not settled** (published: falsified) |
| **G3 H2 — SBIE Reallocation** | Haven profit share rises from `12.85%` to `15.93%` in one version; in the other it falls to `12.34%`, but developing markets gain more than developed hubs (`44.4%` against `39.9%`) | **`FALSIFIED`** in both |
| **G3 World revenue** | `$1,476bn` or `$2,497bn`, against `$1,611bn` before the rules: the direction depends on an assumed response of profit to tax rates | **Withdrawn** (published: `$1,941bn`) |
| **G4 H3 — Treaty Simplification** | A 5-clause formulary minimum tax (`M5`) without cliffs keeps `126.7%` or `99.9%` of enacted GloBE's revenue | **`SUPPORTED`** in both |

### Policy & Research Implications
- **Domestic minimum taxes spread:** 55 of 55 countries adopt one in every version, and refundable credits stay at zero when moving real activity is moderately costly.
- **Tax rate cuts can matter more than credits:** if profit follows tax rates between countries of the same group, rate cuts cost more than the minimum tax brings in.
- **Fewer clauses are enough:** `M5` (five clauses, no cliffs) keeps the revenue of the enacted 18 clauses in both corrected versions.
- **Withdrawn:** the \$55.3bn to \$116.3bn credit leak under high mobility, the claim that 99.5% of it can be closed, and the 11.87% floor of `M3`.

### Key Caveats
Partial-equilibrium model (zero WTO SCM litigation, treaty overrides, legislative lags, or GE wage/price feedback); `PREREG_V1.md` untouched (SHA-256 `96542fd00ee7780b…`), with 4 dimensional refinements disclosed in [G3_EQUILIBRIUM_REPORT.md](../docs/G3_EQUILIBRIUM_REPORT.md). Cases that missed the accuracy limit are listed in [PROFIT_CONSERVATION.md](PROFIT_CONSERVATION.md).

**Artifacts:** [pillar_two_play.pdf](../paper/pillar_two_play.pdf) · [G3_EQUILIBRIUM_REPORT.md](G3_EQUILIBRIUM_REPORT.md) · [G4_PARETO_REPORT.md](G4_PARETO_REPORT.md) · [SHORT_60S.md](SHORT_60S.md) · Owner Observatory: `/pillar-two-play/` (owner-only FrontDoor route)
