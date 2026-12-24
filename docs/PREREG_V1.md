# PREREG_V1 — Preregistration of Hypotheses, Solvers, and Falsification Rules

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

**Frozen BEFORE running any Gate G3 corporate best-response or sovereign Stackelberg-Nash self-play.**
Locked via annotated local git tag **`prereg-v1`** (zero remotes).

---

## 1. Dataset, Population & Currency Scope
- **Canonical OECD CbCR year:** **`2023`** (`DSD_CBCR@DF_CBCRI` v1.1, 58 reporting UPEs; secondary diagnostics against `DF_CBCRIII` & `DF_CBCRV`, plus `DF_CIT` 2023–2026 and `DF_ETR_BASELINE`/`DF_ETR_XBRD` 2023–2025).
- **Jurisdiction panel (`J = 55` concrete ISO-3 codes, zero regional aggregates):**
  - `DEVELOPED_HUB` (`22`): USA, JPN, GBR, CAN, DEU, AUS, FRA, KOR, ITA, ESP, NOR, BEL, AUT, SWE, POL, PRI, PRT, FIN, CZE, GRC, ISR, NZL, DNK (exact mapping in `main/config/jurisdictions_55.yaml`).
  - `CONDUIT_HAVEN` (`13`): SGP, IRL, HKG, CHE, NLD, ARE, VGB, CYM, LUX, MUS, BMU, HUN (plus any mapped in `jurisdictions_55.yaml`).
  - `DEVELOPING_MARKET` (`20`): CHN, SAU, BRA, IDN, MEX, IND, TWN, THA, MYS, TUR, ZAF, COL, CHL, ARG, RUS, PER, VNM, EGY, PHL, ROU.
- **Note on Denmark (`DNK`) `PANELAII` reporting anomaly:** In the raw 2023 OECD CbCR Table I CSV, `DNK` reports a positive aggregate profit (`+$37.14B`) inside `PANELAII` (negative-profit subgroup). For `neg_profit_usd` loss calibration, `calibrate_population.py` clips loss-target magnitudes at `<= 0` (`min(0, neg_profit_usd)`) and logs this transparently in `G2_CALIBRATION_AUDIT.md`.
- **Synthetic MNE population:** `N = 250,000` groups (`1,514,637` active `(MNE, jurisdiction)` cells, mean `6.06` jurisdictions/MNE, super-population weight `w = 0.025880` matching `6,470` effective Table I reporting UPE groups; global & per-jurisdiction L1 error **`0.000000%`**, gate `< 1.0%`).
- **Currency & wage priors:** OECD CbCR values are in USD (`EUR/USD = 1.08` reference for statutory EUR thresholds where needed). Payroll estimates use `avg_wage_usd` per jurisdiction in `jurisdictions_55.yaml`, swept over **`wage_scale ∈ [0.75, 1.25]`**.

---

## 2. Primary Preregistered Hypotheses & Explicit Falsification Rules

### H1 — QRTC / MTTC Arms-Race Revenue Erosion
- **Claim:** When `55` sovereign jurisdictions endogenously choose `(statutory CIT, QDMTT on/off, QRTC/MTTC rate, cash subsidy)` anticipating corporate best-responses under central friction (`κ_central`), substitution from non-refundable credits / statutory CIT cuts into QRTCs/MTTCs erodes global net Pillar Two revenue gain (top-up + QDMTT + CIT delta minus incremental QRTC/subsidy outlay) by **`>= 10%`** relative to the static OECD baseline.
- **Falsification rule:** **H1 is falsified** if net equilibrium revenue erosion is **`< 5%`** across all 3 friction regimes (`low κ`, `central κ`, `high κ`).

### H2 — SBIE Profit & Substance Reallocation Across Country Groups
- **Claim:** Under central friction (`κ_central`), `CONDUIT_HAVEN` net profit share declines while `DEVELOPED_HUB` mid-substance economies capture a larger relative net revenue gain than `DEVELOPING_MARKET` economies (`Δs_DEVELOPED_HUB > Δs_DEVELOPING_MARKET`).
- **Falsification rule:** **H2 is falsified** if `DEVELOPING_MARKET` captures equal or greater relative revenue gain than `DEVELOPED_HUB`, **or** if `CONDUIT_HAVEN` net profit share declines by **`< 2%`**.

### H3 — Treaty Complexity Deadweight (Pareto Simplification)
- **Claim:** Among the 5 simplified candidate treaty mechanisms (`Symmetric-Credit GloBE`, `Zero-SBIE Lower-Floor`, `Smooth-Taper Cliff-Free GloBE`, `Pure Formulary Minimum Tax`, and `Evolutionary Pareto Search`), at least one mechanism with **`<= 6` structural parameters/clauses** retains **`>= 95%`** of enacted GloBE's equilibrium Nash net global revenue with **`0` statutory `> 100%` EMTR cliffs**.
- **Falsification rule:** **H3 is falsified** if no `<= 6`-parameter mechanism achieves both `>= 95%` Nash revenue retention and `0` cliffs.

---

## 3. Locked Equilibrium Solvers & Convergence Gates

Gate G3 must run **3 independent equilibrium algorithms** (never trust a single solver):
1. **Solver 1 — Damped Iterated Best Response (IBR) + Smoothed Fictitious Play** (CPU, 10 threads, Numba kernel).
2. **Solver 2 — Evolutionary / Population-Based Self-Play** (CPU, 10 threads, optional HF ZeroGPU H200 batch rollout).
3. **Solver 3 — Differentiable Relaxation / Projected Gradient Ascent** (CPU or optional HF ZeroGPU H200; **every candidate equilibrium re-verified locally on `orch` CPU in exact float64 + Decimal spot checks**).

- **Convergence gate:** **`ε-Nash < 0.1%`** maximum unilateral sovereign objective deviation across all 55 jurisdictions.
- **Cross-solver reporting:** If solvers disagree by `> 1.0%` on global revenue retention or any hypothesis outcome, report the disagreement verbatim alongside equilibrium residuals (never suppress solver divergence).

---

## 4. Locked Corporate Friction Regimes, Sovereign Welfare & Sobol Grid

### Corporate Best-Response Friction Regimes (Convex Quadratic Adjustment Cost)
| Regime | Payroll Relocation `κ_pay` | Tangible Asset Relocation `κ_ast` | QRTC Uptake Friction `κ_qrtc` | Blending/Routing Cost `κ_blend` |
|---|---:|---:|---:|---:|
| **`low κ`** | `0.02` | `0.04` | `0.005` | `0.01` |
| **`central κ`** | `0.08` | `0.15` | `0.015` | `0.03` |
| **`high κ`** | `0.25` | `0.45` | `0.040` | `0.08` |

### Sovereign Objective & Action Space (All 55 Jurisdictions)
$$U_j = \text{NetTaxRev}_j - \text{QRTCOutlay}_j - \text{CashSubsidy}_j + \lambda_j \cdot (\Delta \text{Payroll}_j + \Delta \text{TangibleAssets}_j)$$
- Action bounds: `CIT ∈ [0%, 35%]`, `QRTC_rate ∈ [0%, 15%]`, `QDMTT ∈ {0, 1}`, `cash_subsidy_rate ∈ [0%, 5%]`.
- Primary welfare weight sweep: **`λ ∈ {0.0, 0.25, 0.50}`** (central: `λ = 0.25`).
- SBIE horizon sweep: **`fiscal_year ∈ {2024, 2033}`** (transitional 9.8%/7.8% vs. steady-state 5.0%/5.0%).

### Global Sensitivity Sweep
- **`128`-point Sobol / Latin-Hypercube grid** over `(κ_pay, κ_ast, κ_qrtc, λ, wage_scale ∈ [0.75, 1.25], sbie_year ∈ {2024, 2033})`.

---

## 5. Negative Results & Structural Limitations Commitment
We commit upfront to reporting:
1. Regimes where Pillar Two **successfully eliminates** profit shifting or suppresses QRTC dissipation.
2. Wide uncertainty bands across friction regimes and wage-scale assumptions.
3. Unmodeled institutional constraints: WTO Agreement on Subsidies and Countervailing Measures (SCM) litigation, bilateral tax-treaty overrides, domestic legislative lag, and general-equilibrium wage/price feedback.
4. Synthetic MNEs represent calibrated aggregates — zero inference or accusation is made about any real company.
