# G4_PARETO_REPORT — Treaty Simplification & Mechanism-Design Pareto Frontier

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

> **Correction, 25 December 2026.** The game model behind these results created world profit from nothing (+61%). The revenue figure of $1,941bn is withdrawn, H1 is not settled, and H2 and H3 stand. The tables below are kept as published. See [CORRECTIONS.md](CORRECTIONS.md).

Generated: `2026-12-24T21:35:02Z` · Runtime: **`409.3 s`** (10 CPU threads, Priority-1, zero ZeroGPU burns, zero LLM calls).
Frozen preregistration: `PREREG_V1.md` (tag `prereg-v1`, SHA-256 `96542fd00ee7780b…`).
Population: **`N = 250,000`** synthetic MNEs (`1,514,637` active cells) across **`55`** jurisdictions.

## 1. Preregistered Hypothesis H3 Verdict (`PREREG_V1.md`)

- **Verdict: `SUPPORTED`**
- **Criterion:** Supported if >= 1 mechanism with <= 6 clauses achieves >= 95% of Enacted GloBE 2024 Nash revenue AND 0 statutory > 100% EMTR cliffs; falsified otherwise.
- **Qualifying mechanisms (`<= 6` clauses, `>= 95%` Nash revenue retained, `0` cliffs `> 100%` EMTR):** `M3_Zero_SBIE_Lower_Floor`, `M5_Pure_Formulary_Minimum_Tax`, `P39_r160_s0_sym_f0`, `P27_r150_s0_sym_f0`, `P40_r160_s0_sym_f1`, `P15_r125_s0_sym_f0`, `P28_r150_s0_sym_f1`.

## 2. Six Candidate Treaty Families (`central κ`, `λ = 0.25`, Full `N = 250,000`)

| Mechanism | Clauses | Floor `r*` | SBIE | Sym Credit | Form | Taper | Cliffs | Net Rev ($B) | Retained vs M1 | EM Share | QRTC ($B) | `ε-Nash` |
|---|---:|---:|---:|:---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| `M1_Enacted_GloBE_2024` | 18 | 15.00% | 1.0 | No | 0.0 | No | **4** | 1,941.2 | **100.00%** | 36.01% | 0.0 | `0.0454%` |
| `M1b_Enacted_GloBE_2033` | 18 | 15.00% | 1.0 | No | 0.0 | No | **4** | 2,028.0 | **104.47%** | 36.06% | 0.0 | `0.0264%` |
| `M2_Symmetric_Credit_GloBE` | 14 | 15.00% | 1.0 | Yes | 0.0 | No | **3** | 1,941.2 | **100.00%** | 36.01% | 0.0 | `0.0454%` |
| `M3_Zero_SBIE_Lower_Floor` | 4 | 11.87% | 0.0 | Yes | 0.0 | Yes | **0** | 1,848.5 | **95.22%** | 36.42% | 0.0 | `0.0004%` |
| `M4_Smooth_Taper_CliffFree_GloBE` | 9 | 15.00% | 1.0 | Yes | 0.0 | Yes | **0** | 1,941.2 | **100.00%** | 36.01% | 0.0 | `0.0454%` |
| `M5_Pure_Formulary_Minimum_Tax` | 5 | 15.00% | 0.0 | Yes | 1.0 | Yes | **0** | 1,862.3 | **95.94%** | 36.77% | 0.0 | `0.0259%` |

## 3. Stress-Test Under High Corporate Mobility (`low κ`, `λ = 0.25`, Full `N = 250,000`)

| Mechanism | Clauses | Net Rev ($B) | Retained vs M1 (`low κ`) | QRTC Outlay ($B) | Subsidy ($B) | EM Share | `ε-Nash` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `M1_Enacted_GloBE_2024` | 18 | 1,743.8 | **100.00%** | 55.3 | 0.0 | 36.17% | `0.0226%` |
| `M1b_Enacted_GloBE_2033` | 18 | 1,816.1 | **104.15%** | 116.3 | 0.0 | 36.18% | `0.0154%` |
| `M2_Symmetric_Credit_GloBE` | 14 | 1,798.8 | **103.16%** | 0.3 | 0.0 | 36.19% | `0.0120%` |
| `M3_Zero_SBIE_Lower_Floor` | 4 | 1,812.5 | **103.95%** | 1.0 | 0.0 | 36.14% | `0.0767%` |
| `M4_Smooth_Taper_CliffFree_GloBE` | 9 | 1,798.8 | **103.16%** | 0.3 | 0.0 | 36.19% | `0.0120%` |
| `M5_Pure_Formulary_Minimum_Tax` | 5 | 1,925.9 | **110.44%** | 10.6 | 0.0 | 36.36% | `0.3056%` |

## 4. Non-Dominated Pareto Frontier (`M6` Sweep, Verified on Full `N = 250,000`)

| Candidate | Clauses | Floor `r*` | SBIE | Sym | Form | Taper | Cliffs | Net Rev ($B) | Retained | EM Share | `ε-Nash` |
|---|---:|---:|---:|:---:|---:|:---:|---:|---:|---:|---:|---:|
| `P39_r160_s0_sym_f0` | 4 | 16.00% | 0.0 | Yes | 0.0 | Yes | 0 | 2,286.7 | **117.80%** | 36.16% | `0.0006%` |
| `P27_r150_s0_sym_f0` | 4 | 15.00% | 0.0 | Yes | 0.0 | Yes | 0 | 2,173.4 | **111.96%** | 36.20% | `0.0000%` |
| `P40_r160_s0_sym_f1` | 5 | 16.00% | 0.0 | Yes | 1.0 | Yes | 0 | 1,953.6 | **100.64%** | 36.54% | `0.0278%` |
| `P15_r125_s0_sym_f0` | 4 | 12.50% | 0.0 | Yes | 0.0 | Yes | 0 | 1,909.4 | **98.36%** | 36.36% | `0.0133%` |
| `P44_r160_s5_sym_f1` | 9 | 16.00% | 0.5 | Yes | 1.0 | Yes | 0 | 1,882.3 | **96.97%** | 36.68% | `0.0519%` |
| `P28_r150_s0_sym_f1` | 5 | 15.00% | 0.0 | Yes | 1.0 | Yes | 0 | 1,862.3 | **95.94%** | 36.77% | `0.0259%` |
| `P48_r160_s10_sym_f1` | 9 | 16.00% | 1.0 | Yes | 1.0 | Yes | 0 | 1,809.5 | **93.22%** | 36.82% | `0.0322%` |
| `P32_r150_s5_sym_f1` | 9 | 15.00% | 0.5 | Yes | 1.0 | Yes | 0 | 1,804.4 | **92.95%** | 36.89% | `0.0008%` |

## 5. Key Findings, Trade-offs & Caveats

- **Symmetric-credit closure under `low κ`:** Under high mobility (`low κ`), enacted GloBE leaks **`$55.3B`** in QRTC outlays; `M2_Symmetric_Credit_GloBE` eliminates the Art. 3.2.4 denominator asymmetry directly.
- **Zero-SBIE lower floor (`M3`):** Removing the substance carve-out and tapering De Minimis allows a lower statutory floor (`r* = 11.87%`) to match `>= 95%` of enacted GloBE's Nash revenue with **`0` cliffs > 100% EMTR** and **`4` clauses**.
- **Formulary distributional effect (`M5`):** Pure Formulary Minimum Tax (`1/3` revenue + `1/3` payroll + `1/3` assets, `5` clauses) shifts top-up allocation toward high-sales/headcount `DEVELOPING_MARKET` economies relative to UPE-heavy IIR chains.
- **Limitations:** Clause counts are stylized structural counts of primary rules rather than statutory page lengths. Transition costs, bilateral treaty renegotiation frictions, WTO SCM challenges, and general-equilibrium wage/price feedback are outside this partial-equilibrium model.
