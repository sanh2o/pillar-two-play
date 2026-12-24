# PROJECT_SPEC — PillarTwoPlay (Tier 0)

> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.

## 1. Objective & Tier 0 Classification
`PillarTwoPlay` is a **Tier 0** original research project (one step ahead of `GlobalFloodBench`) delivering:
1. A citation-linked, 100% deterministic **OECD Pillar Two (GloBE 15% Global Minimum Tax)** statutory engine in exact `Decimal` reference mode and fast Numba vectorized mode.
2. **Formal SMT (`Z3`) + property fuzzing (`Hypothesis`)** discovering minimal statutory cliffs (`> 100%` EMTR), horizontal inequities (`> 5 pp` ETR delta for identical fundamentals), and zero-substance arbitrage moves.
3. **Multi-country Stackelberg-Nash self-play** across `N = 250,000` synthetic MNE groups and `50+` sovereign jurisdictions calibrated strictly to official aggregate OECD CbCR tables (`< 1.0%` L1 relative error), testing 3 equilibrium algorithms (`IBR/Smoothed Fictitious Play`, `Evolutionary Self-Play`, and optional `ZeroGPU H200 differentiable relaxation` re-verified on CPU).
4. **Automated treaty simplification Pareto frontier** comparing enacted GloBE against 5 simpler minimum-tax treaty mechanisms.

## 2. Statutory Scope (Gate G1)
OECD Pillar Two Model Rules (Articles 1–10) + Agreed Administrative Guidance (Feb 2023, Jul 2023, Dec 2023, Jun 2024, Jan 2025):
- **Scope & Entities:** `€750M` consolidated revenue threshold (`Art. 1.1`), UPE/IPE/POPE ownership graph, MOCEs, Joint Ventures (`Art. 6.4`), Excluded Entities.
- **GloBE Income/Loss (`Art. 3.2`):** Excluded Dividends, Excluded Equity Gains/Losses, Policy Disallowed Expenses, Asymmetric FX, Stock-Based Compensation election.
- **Adjusted Covered Taxes (`Art. 4.1–4.4`):** Current tax, deferred tax recast at 15%, 5-year DTL recapture cliff (`Art. 4.4.4`), GloBE Loss Election (`Art. 4.5`).
- **Jurisdictional ETR & Carve-Outs (`Art. 5.1–5.5`, `Art. 9.2`):** Blending, SBIE 2024–2033 schedule (`Payroll 9.8% → 5.0%`, `Tangible Assets 7.8% → 5.0%`), De Minimis (`€10M` rev / `€1M` profit), Transitional CbCR Safe Harbour (`15%/16%/17%` simplified ETR, Routine Profits, De Minimis, "once out, always out").
- **Credit Asymmetry:** QRTCs (`Art. 3.2.4`) & MTTCs (Jul 2023 AG) vs. Non-Refundable Tax Credits (`Art. 4.1.3`).
- **Charging Cascade (`Art. 2`, `Art. 5.2.3`):** QDMTT (with Safe Harbour toggle) → IIR (incl. split-ownership POPE) → UTPR (`50%` payroll + `50%` tangible assets, plus `>= 20%` statutory-rate UPE Safe Harbour).

## 3. Preregistered Hypotheses Preview (Locked at Gate G2 in `PREREG_V1.md`)
- **H1:** QRTC/MTTC arms-race equilibrium revenue erosion relative to static OECD baseline.
- **H2:** SBIE profit migration from zero-substance havens to mid-substance hubs vs. market jurisdictions.
- **H3:** Complexity deadweight — existence of a `<= 6`-parameter symmetric treaty retaining `>= 95%` of GloBE's Nash revenue with `0` hard cliffs.

Negative results, friction sensitivity (`low / central / high κ`), and model limitations are first-class deliverables.

## 4. Objectivity, Zero-PII & Publish-Guard Rules
- Strictly public aggregate statistics only; zero private tax returns; zero named real corporations accused of tax avoidance.
- `"Loophole"` is defined strictly mathematically as positive equilibrium revenue leakage under stated legal rules.
- Mandatory verbatim disclaimer on docs, UI, paper, and code modules.
- Enforced automatically via `main/src/publish_guard.py` (and `Meta/scripts/github_check.py` before Gate G5).

## 5. Execution Gates & Approvals
Approvals require explicit owner yes in chat (`method: chat`), recorded verbatim in `main/config/gate_approvals.yaml`. One approval unlocks one gate:
- **G0:** Scaffold, Priority-1 harness, ZeroGPU read-only meter, OECD source audit, Meta Tier 0 registration (local/private).
- **G1:** Exact GloBE statutory engine + 100% official OECD Illustrative Examples + Z3/Hypothesis cliff fuzzer.
- **G2:** OECD CbCR bulk ingestion, `N = 250k` synthetic population (`< 1.0%` L1 error), frozen `PREREG_V1.md` (`prereg-v1` tag).
- **G3:** Multi-agent Stackelberg-Nash self-play (`ε-Nash < 0.1%`, 3 solvers, friction & Sobol sensitivity sweeps).
- **G4:** Treaty simplification Pareto frontier, LaTeX/PDF monograph, 1-screen `EXECUTIVE_BRIEF.md` + `SHORT_60S.md`, CSP-strict Mineral Editorial observatory (owner-only `:8794 -> /pillar-two-play/`).
- **G5:** Public Tier 0 release (`sanh2o/pillar-two-play`, GitHub Pages, `tier-0` topic, profile README promotion).

## 6. Resource & Zero-LLM Policy
- Core engine, solver, and proofs are **100% deterministic / zero-LLM**.
- Priority-1 CPU envelope on `orch`: 10 worker threads, `nice -n 5`, `ionice -c 2 -n 4`, `<= 44 GB` RAM, `>= 12 GB` `MemAvailable`, `>= 100 GB` free NVMe, `05:00–06:00` local backup blackout.
- Optional HF ZeroGPU bursts strictly follow the shared `worker.lock` + read-only rolling 24h meter (`CAP = 2160` s, `RESERVE >= 240` s untouched), with exact local CPU re-verification of every discovered point.
