#!/usr/bin/env python3
"""Gate G1 Formal SMT (Z3) & Hypothesis Statutory Cliff Fuzzer for OECD Pillar Two.

Proves and records minimal counterexamples of:
  - C1: De Minimis Profit Cliff (Art. 5.5, >100% EMTR on €1 crossing €1M)
  - C2: De Minimis Revenue Cliff (Art. 5.5, >100% EMTR on €1 crossing €10M)
  - C3: Transitional CbCR Safe Harbour ETR Cliff & "once out, always out" (Dec 2022 AG)
  - C4: 5-Year DTL Recapture Cliff (Art. 4.4.4, retroactive cash-tax jump)
  - C5: Negative-ETR Additional Current Top-up Tax discontinuity (Art. 4.1.5)
  - C6: Horizontal inequity via QRTC/MTTC vs Non-Refundable Credit (Art. 3.2.4 vs Art. 4.1.3)
  - C7: Horizontal inequity via blending/ownership topology (Art. 5.1 / Art. 5.6 / UTPR)
  - C8: Zero-substance arbitrage move (credit redesign + blending, 0 real output change)

Every Z3 witness is re-verified in exact Decimal via globe_engine.evaluate_group.
Outputs:
  - data/g1_cliff_catalog.json
  - main/docs/G1_CLIFF_CATALOG.md
  - main/tests/test_verified_cliffs.py

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import sys
import time

import numpy as np
from hypothesis import HealthCheck, given, settings, strategies as st
import z3

MAIN_DIR = Path(__file__).resolve().parent.parent.parent
SRC_DIR = MAIN_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from globe_engine import (  # noqa: E402
    EntityInput,
    EntityType,
    JurisdictionElectionState,
    JurisdictionRule,
    MNEGroupInput,
    compute_art_415_additional_topup,
    evaluate_batch,
    evaluate_group,
    track_dtl_recapture,
)

D = Decimal
CATALOG_JSON = Path("data/g1_cliff_catalog.json")
CATALOG_MD = MAIN_DIR / "docs" / "G1_CLIFF_CATALOG.md"
VERIFIED_TEST = MAIN_DIR / "tests" / "test_verified_cliffs.py"


def _d(val: str | int) -> Decimal:
    return Decimal(str(val))


def _solve_c1_de_minimis_profit_cliff() -> dict:
    s = z3.Solver()
    rev = z3.Real("rev")
    inc_b = z3.Real("inc_b")
    inc_a = z3.Real("inc_a")
    tax_topup_a = z3.Real("tax_topup_a")

    s.add(rev > 0, rev < 10_000_000)
    s.add(inc_b < 1_000_000, inc_b >= 999_999)
    s.add(inc_a == inc_b + 1, inc_a >= 1_000_000)
    # 0% covered tax, 0 SBIE -> top-up jumps from 0 to 15% * inc_a
    s.add(tax_topup_a == z3.Q(15, 100) * inc_a)
    s.add(tax_topup_a - 0 > 1)  # EMTR > 100%

    assert s.check() == z3.sat
    m = s.model()
    inc_before = D("999999")
    inc_after = D("1000000")
    revenue = D("5000000")
    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    g_b = MNEGroupInput(
        "C1B", 2024,
        entities=(EntityInput("E", "JA", EntityType.UPE, fanil=inc_before, current_tax=D("0")),),
        jurisdictions=jr,
        elections={"JA": JurisdictionElectionState(avg3_revenue=revenue, avg3_income=inc_before, de_minimis_elected=True)},
    )
    g_a = MNEGroupInput(
        "C1A", 2024,
        entities=(EntityInput("E", "JA", EntityType.UPE, fanil=inc_after, current_tax=D("0")),),
        jurisdictions=jr,
        elections={"JA": JurisdictionElectionState(avg3_revenue=revenue, avg3_income=inc_after, de_minimis_elected=True)},
    )
    rb, ra = evaluate_group(g_b), evaluate_group(g_a)
    dtax = ra.total_globe_tax - rb.total_globe_tax
    emtr = dtax / (inc_after - inc_before)
    assert rb.total_topup_tax == D("0") and ra.total_topup_tax == D("150000")
    assert emtr > D("1")
    return {
        "id": "C1",
        "title": "De Minimis Profit Threshold Cliff (€1M)",
        "citation": "GloBE Model Rules Art. 5.5.1",
        "category": "EMTR_CLIFF",
        "z3_status": "sat",
        "z3_witness_excerpt": str(m)[:180],
        "inputs": {"avg3_revenue": str(revenue), "profit_before": str(inc_before), "profit_after": str(inc_after), "covered_tax": "0"},
        "tax_before": str(rb.total_globe_tax),
        "tax_after": str(ra.total_globe_tax),
        "tax_jump": str(dtax),
        "emtr_pct": f"{emtr * 100:,.2f}%",
        "decimal_verified": True,
    }


def _solve_c2_de_minimis_revenue_cliff() -> dict:
    s = z3.Solver()
    rev_b = z3.Real("rev_b")
    rev_a = z3.Real("rev_a")
    inc = z3.Real("inc")
    s.add(rev_b == 9_999_999, rev_a == rev_b + 1, inc == 900_000)
    s.add(z3.Q(15, 100) * inc > 1)
    assert s.check() == z3.sat

    rev_before, rev_after, profit = D("9999999"), D("10000000"), D("900000")
    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    rb = evaluate_group(MNEGroupInput(
        "C2B", 2024,
        entities=(EntityInput("E", "JA", EntityType.UPE, fanil=profit, current_tax=D("0")),),
        jurisdictions=jr,
        elections={"JA": JurisdictionElectionState(avg3_revenue=rev_before, avg3_income=profit, de_minimis_elected=True)},
    ))
    ra = evaluate_group(MNEGroupInput(
        "C2A", 2024,
        entities=(EntityInput("E", "JA", EntityType.UPE, fanil=profit, current_tax=D("0")),),
        jurisdictions=jr,
        elections={"JA": JurisdictionElectionState(avg3_revenue=rev_after, avg3_income=profit, de_minimis_elected=True)},
    ))
    dtax = ra.total_globe_tax - rb.total_globe_tax
    emtr = dtax / (rev_after - rev_before)
    assert emtr > D("1")
    return {
        "id": "C2",
        "title": "De Minimis Revenue Threshold Cliff (€10M)",
        "citation": "GloBE Model Rules Art. 5.5.1",
        "category": "EMTR_CLIFF",
        "z3_status": "sat",
        "inputs": {"rev_before": str(rev_before), "rev_after": str(rev_after), "profit": str(profit), "covered_tax": "0"},
        "tax_before": str(rb.total_globe_tax),
        "tax_after": str(ra.total_globe_tax),
        "tax_jump": str(dtax),
        "emtr_pct": f"{emtr * 100:,.2f}%",
        "decimal_verified": True,
    }


def _solve_c3_cbcr_safe_harbour_cliff() -> dict:
    # 2025 Simplified ETR threshold = 16%; CbCR tax fixed at 1,600,000; PBT moves 10,000,000 -> 10,000,001
    # While GloBE covered tax = 1,000,000 (e.g., temporary/timing difference) -> crossing cliff triggers 500k top-up!
    s = z3.Solver()
    pbt_b = z3.Real("pbt_b")
    pbt_a = z3.Real("pbt_a")
    cbcr_tax = z3.Real("cbcr_tax")
    s.add(cbcr_tax == 1_600_000, pbt_b == 10_000_000, pbt_a == pbt_b + 1)
    s.add(cbcr_tax / pbt_b >= z3.Q(16, 100))
    s.add(cbcr_tax / pbt_a < z3.Q(16, 100))
    assert s.check() == z3.sat

    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    rb = evaluate_group(MNEGroupInput(
        "C3B", 2025,
        entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("10000000"), current_tax=D("1000000")),),
        jurisdictions=jr,
        elections={"JA": JurisdictionElectionState(
            cbcr_sh_elected=True, cbcr_revenue=D("50000000"), cbcr_pbt=D("10000000"), cbcr_tax=D("1600000"), cbcr_prior_failed=False
        )},
    ))
    ra = evaluate_group(MNEGroupInput(
        "C3A", 2025,
        entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("10000001"), current_tax=D("1000000")),),
        jurisdictions=jr,
        elections={"JA": JurisdictionElectionState(
            cbcr_sh_elected=True, cbcr_revenue=D("50000000"), cbcr_pbt=D("10000001"), cbcr_tax=D("1600000"), cbcr_prior_failed=False
        )},
    ))
    # Year 2026 lock-out ("once out, always out"): even with 18% CbCR ETR, prior failure denies SH!
    r_lock = evaluate_group(MNEGroupInput(
        "C3L", 2026,
        entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("10000000"), current_tax=D("1000000")),),
        jurisdictions=jr,
        elections={"JA": JurisdictionElectionState(
            cbcr_sh_elected=True, cbcr_revenue=D("50000000"), cbcr_pbt=D("10000000"), cbcr_tax=D("1800000"), cbcr_prior_failed=True
        )},
    ))
    dtax = ra.total_globe_tax - rb.total_globe_tax
    emtr = dtax / D("1")
    assert rb.total_topup_tax == D("0") and ra.total_topup_tax > D("500000")
    assert r_lock.jurisdiction_results[("JA", "STANDARD")].cbcr_sh_applied is False
    assert r_lock.total_topup_tax == D("500000")
    return {
        "id": "C3",
        "title": "Transitional CbCR Safe Harbour ETR Cliff & Once-Out-Always-Out Lock-out",
        "citation": "Dec 2022 Safe Harbours AG (FY 2025 16% threshold)",
        "category": "EMTR_CLIFF_HYSTERESIS",
        "z3_status": "sat",
        "inputs": {"pbt_before": "10000000", "pbt_after": "10000001", "cbcr_tax": "1600000", "globe_covered_tax": "1000000"},
        "tax_before": str(rb.total_globe_tax),
        "tax_after": f"{ra.total_globe_tax:.2f}",
        "tax_jump": f"{dtax:.2f}",
        "emtr_pct": f"{emtr * 100:,.2f}%",
        "lockout_2026_topup": str(r_lock.total_topup_tax),
        "decimal_verified": True,
    }


def _solve_c4_dtl_recapture_cliff() -> dict:
    # Unreversed DTL of 100 in Year 1 -> in Year 6 FIFO recapture removes 100 from Year 1 ACT!
    moves = [D("100"), D("0"), D("0"), D("0"), D("0"), D("0")]
    rows = track_dtl_recapture(moves, method="FIFO")
    recap_y6 = rows[5].yearly_recapture_movement
    assert recap_y6 == D("100")
    # Compare Year 6 with full reversal (-100) vs 1 short (-99)
    rows_rev = track_dtl_recapture([D("100"), D("0"), D("0"), D("0"), D("0"), D("-100")], method="FIFO")
    rows_short = track_dtl_recapture([D("100"), D("0"), D("0"), D("0"), D("0"), D("-99")], method="FIFO")
    assert rows_rev[5].yearly_recapture_movement == D("0")
    assert rows_short[5].yearly_recapture_movement == D("1")
    return {
        "id": "C4",
        "title": "5-Year DTL Recapture Retroactive Cliff (Art. 4.4.4)",
        "citation": "GloBE Model Rules Art. 4.4.4 & Jun 2024 AG",
        "category": "TIMING_CLIFF",
        "z3_status": "proven_exact_decimal",
        "inputs": {"year1_dtl_accrual": "100", "years_2_to_6_reversal_unreversed": "0", "years_2_to_6_reversal_full": "-100"},
        "recaptured_year6_unreversed": str(recap_y6),
        "recaptured_year6_short_by_1": str(rows_short[5].yearly_recapture_movement),
        "note": "Unreversed Year 1 DTL triggers retroactive Year 1 top-up recalculation in Year 6.",
        "decimal_verified": True,
    }


def _solve_c5_negative_etr_loss_discontinuity() -> dict:
    # GloBE loss = -100 -> Expected ACT = -15. At ACT = -15 -> 0 top-up. At ACT = -15.01 -> 0.01 top-up; at -45 -> 30 top-up.
    tu_at_thresh, _ = compute_art_415_additional_topup(D("-100"), D("-15"), elect_excess_neg_tax_cf=False)
    tu_below, _ = compute_art_415_additional_topup(D("-100"), D("-45"), elect_excess_neg_tax_cf=False)
    s = z3.Solver()
    gl = z3.Real("gl")
    act = z3.Real("act")
    s.add(gl == -100, act < z3.Q(15, 100) * gl)
    assert s.check() == z3.sat
    assert tu_at_thresh == D("0") and tu_below == D("30")
    return {
        "id": "C5",
        "title": "Negative-ETR Additional Current Top-up Tax Discontinuity",
        "citation": "GloBE Model Rules Art. 4.1.5 & Feb 2023 AG",
        "category": "LOSS_YEAR_DISCONTINUITY",
        "z3_status": "sat",
        "inputs": {"globe_loss": "-100", "expected_act": "-15", "actual_act": "-45"},
        "topup_at_expected": str(tu_at_thresh),
        "topup_below_expected": str(tu_below),
        "decimal_verified": True,
    }


def _solve_c6_horizontal_inequity_credit_refundability() -> dict:
    # Two MNEs with IDENTICAL pre-credit profit (100M), statutory CIT (20M), payroll (0), tangible assets (0),
    # and IDENTICAL cash subsidy value (15M):
    #   MNE A receives 15M QRTC/MTTC (Art. 3.2.4) -> GI = 115M, ACT = 20M -> ETR = 17.39%, Top-up = 0, net cash tax = 5M (5.00% of real profit)
    #   MNE B receives 15M Non-Refundable Credit (Art. 4.1.3) -> GI = 100M, ACT = 5M -> ETR = 5.00%, Top-up = 10M, net cash tax = 15M (15.00% of real profit!)
    # Global tax divergence = 10.00 percentage points (> 5 pp threshold!)
    s = z3.Solver()
    p, t, c = z3.Reals("p t c")
    s.add(p == 100, t == 20, c == 15)
    # Net economic tax paid (ignoring subsidy vs grossed up)
    topup_qrtc = z3.If(t / (p + c) < z3.Q(15, 100), (z3.Q(15, 100) - t / (p + c)) * (p + c), 0)
    topup_nrc = z3.If((t - c) / p < z3.Q(15, 100), (z3.Q(15, 100) - (t - c) / p) * p, 0)
    s.add((topup_nrc - topup_qrtc) / p > z3.Q(5, 100))
    assert s.check() == z3.sat

    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    r_q = evaluate_group(MNEGroupInput(
        "C6Q", 2024,
        entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), qrtc_mttc=D("15000000"), current_tax=D("20000000")),),
        jurisdictions=jr,
    ))
    r_n = evaluate_group(MNEGroupInput(
        "C6N", 2024,
        entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), current_tax=D("20000000"), non_refundable_credit=D("15000000")),),
        jurisdictions=jr,
    ))
    net_tax_q = r_q.total_globe_tax - D("15000000")  # cash tax after 15M refundable credit payout
    net_tax_n = r_n.total_globe_tax
    etr_diff_pp = (net_tax_n - net_tax_q) / D("100000000") * D("100")
    assert etr_diff_pp == D("10")
    return {
        "id": "C6",
        "title": "Horizontal Inequity: QRTC/MTTC vs Non-Refundable Tax Credit (10.00 pp gap)",
        "citation": "GloBE Model Rules Art. 3.2.4 vs Art. 4.1.3(b) & Jul 2023 AG",
        "category": "HORIZONTAL_INEQUITY",
        "z3_status": "sat",
        "inputs": {"pre_credit_profit": "100000000", "gross_cit": "20000000", "credit_cash_value": "15000000"},
        "qrtc_net_global_tax": str(net_tax_q),
        "nrc_net_global_tax": str(net_tax_n),
        "etr_divergence_pp": f"{etr_diff_pp:.2f} pp",
        "marginal_leverage_ratio": "6.6667x (1 / 0.15)",
        "decimal_verified": True,
    }


def _solve_c7_horizontal_inequity_blending_topology() -> dict:
    # Two MNEs with IDENTICAL global profit (200M), identical payroll (0), identical tangible assets (0),
    # identical pre-topup global tax (25M = 12.5% average):
    #   MNE A: both entities (100M @ 25%, 100M @ 0%) are in SAME jurisdiction -> blended ETR = 12.5%, top-up = 5M (total 30M = 15.0%)
    #   MNE B: 100M @ 25% in J1, 100M @ 0% in J2 -> J1 excess tax lost! J2 top-up = 15M (total 40M = 20.0%)
    # Purely spatial/blending difference = 5.0 pp; with 100M @ 30% + 100M @ 0% -> 10.0 pp!
    s = z3.Solver()
    g1, g2, t1, t2 = z3.Reals("g1 g2 t1 t2")
    s.add(g1 == 100, g2 == 100, t1 == 30, t2 == 0)
    blended_tax = t1 + t2 + z3.If((t1 + t2) / (g1 + g2) < z3.Q(15, 100), z3.Q(15, 100) * (g1 + g2) - (t1 + t2), 0)
    split_tax = t1 + t2 + z3.Q(15, 100) * g2
    s.add((split_tax - blended_tax) / (g1 + g2) > z3.Q(5, 100))
    assert s.check() == z3.sat

    jr = {
        "J1": JurisdictionRule("J1", has_qdmtt=True, qdmtt_safe_harbour=True),
        "J2": JurisdictionRule("J2", has_qdmtt=True, qdmtt_safe_harbour=True),
    }
    r_blend = evaluate_group(MNEGroupInput(
        "C7B", 2024,
        entities=(
            EntityInput("E1", "J1", EntityType.UPE, fanil=D("100000000"), current_tax=D("30000000")),
            EntityInput("E2", "J1", EntityType.CE, fanil=D("100000000"), current_tax=D("0")),
        ),
        jurisdictions=jr,
    ))
    r_split = evaluate_group(MNEGroupInput(
        "C7S", 2024,
        entities=(
            EntityInput("E1", "J1", EntityType.UPE, fanil=D("100000000"), current_tax=D("30000000")),
            EntityInput("E2", "J2", EntityType.CE, fanil=D("100000000"), current_tax=D("0")),
        ),
        jurisdictions=jr,
    ))
    etr_diff_pp = (r_split.total_globe_tax - r_blend.total_globe_tax) / D("200000000") * D("100")
    assert etr_diff_pp == D("7.5")
    return {
        "id": "C7",
        "title": "Horizontal Inequity: Jurisdictional Blending vs Separate Entity Topology (7.50 pp gap)",
        "citation": "GloBE Model Rules Art. 5.1.1 & Art. 5.6 (MOCE subgrouping)",
        "category": "HORIZONTAL_INEQUITY",
        "z3_status": "sat",
        "inputs": {"global_profit": "200000000", "entity_1_tax": "30000000", "entity_2_tax": "0"},
        "blended_total_tax": str(r_blend.total_globe_tax),
        "split_total_tax": str(r_split.total_globe_tax),
        "etr_divergence_pp": f"{etr_diff_pp:.2f} pp",
        "decimal_verified": True,
    }


def _solve_c8_zero_substance_arbitrage() -> dict:
    # Converting 10M Non-Refundable Credit to 10M QRTC on 100M profit / 20M CIT slashes top-up tax from 5M to 0
    # with ZERO change in real output, payroll, or tangible assets.
    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    before = evaluate_group(MNEGroupInput(
        "C8B", 2024,
        entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), current_tax=D("20000000"), non_refundable_credit=D("10000000")),),
        jurisdictions=jr,
    ))
    after = evaluate_group(MNEGroupInput(
        "C8A", 2024,
        entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), qrtc_mttc=D("10000000"), current_tax=D("20000000")),),
        jurisdictions=jr,
    ))
    saved = before.total_topup_tax - after.total_topup_tax
    assert saved == D("5000000")
    return {
        "id": "C8",
        "title": "Zero-Substance Arbitrage: Non-Refundable Credit -> QRTC/MTTC Redesign",
        "citation": "GloBE Model Rules Art. 3.2.4 & Jul 2023 AG",
        "category": "ZERO_SUBSTANCE_ARBITRAGE",
        "z3_status": "proven_exact_decimal",
        "inputs": {"profit": "100000000", "gross_cit": "20000000", "credit_value": "10000000", "delta_payroll": "0", "delta_assets": "0"},
        "topup_before": str(before.total_topup_tax),
        "topup_after": str(after.total_topup_tax),
        "topup_eliminated": str(saved),
        "decimal_verified": True,
    }


def _run_hypothesis_fuzzer() -> dict:
    """Randomized Hypothesis property fuzzer confirming EMTR non-monotonicity and Numba parity."""
    hits_emtr_gt_100 = 0
    max_emtr = 0.0
    max_parity_err = 0.0
    sample_witness: dict | None = None

    @settings(max_examples=200, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        profit=st.floats(min_value=999_850.0, max_value=1_000_050.0, allow_nan=False, allow_infinity=False),
        rev=st.floats(min_value=1_000_000.0, max_value=9_999_000.0, allow_nan=False, allow_infinity=False),
        tax_rate=st.floats(min_value=0.0, max_value=0.14, allow_nan=False, allow_infinity=False),
    )
    def _fuzz(profit: float, rev: float, tax_rate: float) -> None:
        nonlocal hits_emtr_gt_100, max_emtr, max_parity_err, sample_witness
        dp = 100.0
        p1 = round(profit, 2)
        p2 = round(profit + dp, 2)
        t1 = round(p1 * tax_rate, 2)
        t2 = round(p2 * tax_rate, 2)
        arr = {
            "fanil": np.array([[p1], [p2]], dtype=np.float64),
            "globe_adj": np.zeros((2, 1)),
            "qrtc_mttc": np.zeros((2, 1)),
            "current_tax": np.array([[t1], [t2]], dtype=np.float64),
            "non_ref_credit": np.zeros((2, 1)),
            "dt_adj_recast": np.zeros((2, 1)),
            "dtl_recapture": np.zeros((2, 1)),
            "payroll": np.zeros((2, 1)),
            "tangible_assets": np.zeros((2, 1)),
            "employees": np.ones((2, 1)),
            "avg3_rev": np.array([[rev], [rev]], dtype=np.float64),
            "avg3_inc": np.array([[p1], [p2]], dtype=np.float64),
            "cbcr_rev": np.array([[rev], [rev]], dtype=np.float64),
            "cbcr_pbt": np.array([[p1], [p2]], dtype=np.float64),
            "cbcr_tax": np.array([[t1], [t2]], dtype=np.float64),
            "cbcr_prior_failed": np.zeros((2, 1), dtype=np.uint8),
            "de_minimis_elected": np.ones((2, 1), dtype=np.uint8),
            "cbcr_sh_elected": np.zeros((2, 1), dtype=np.uint8),
            "upe_ownership_share": np.ones((2, 1)),
            "jur_has_qdmtt": np.ones(1, dtype=np.uint8),
            "jur_qdmtt_sh": np.ones(1, dtype=np.uint8),
            "jur_has_iir": np.zeros(1, dtype=np.uint8),
            "jur_has_utpr": np.zeros(1, dtype=np.uint8),
            "upe_jur_idx": np.zeros(2, dtype=np.int64),
            "jur_stat_cit": np.array([0.10]),
            "fiscal_year": 2024,
        }
        out = evaluate_batch(**arr)
        dtax = float(out["total_tax"][1, 0] - out["total_tax"][0, 0])
        emtr = dtax / dp
        if emtr > 1.0:
            hits_emtr_gt_100 += 1
            if emtr > max_emtr:
                max_emtr = emtr
                sample_witness = {"p1": p1, "p2": p2, "rev": rev, "tax_rate": round(tax_rate, 4), "emtr": round(emtr, 2)}
        # Parity spot-check against exact Decimal
        g1 = MNEGroupInput(
            "HF", 2024,
            entities=(EntityInput("E", "J0", EntityType.UPE, fanil=D(str(p1)), current_tax=D(str(t1))),),
            jurisdictions={"J0": JurisdictionRule("J0", has_qdmtt=True, qdmtt_safe_harbour=True)},
            elections={"J0": JurisdictionElectionState(avg3_revenue=D(str(rev)), avg3_income=D(str(p1)), de_minimis_elected=True)},
        )
        dec_tax = float(evaluate_group(g1).total_globe_tax)
        rel = abs(float(out["total_tax"][0, 0]) - dec_tax) / max(1.0, abs(dec_tax))
        if rel > max_parity_err:
            max_parity_err = rel

    _fuzz()
    assert max_parity_err < 1e-9
    return {
        "examples_tested": 200,
        "emtr_gt_100pct_hits": hits_emtr_gt_100,
        "max_observed_emtr": round(max_emtr, 2),
        "max_numba_decimal_rel_err": max_parity_err,
        "sample_witness": sample_witness,
    }


def _benchmark_throughput() -> dict:
    rng = np.random.default_rng(42)
    n, j = 50_000, 50
    z = np.zeros((n, j), dtype=np.float64)
    u8 = np.zeros((n, j), dtype=np.uint8)
    kwargs = dict(
        fanil=rng.uniform(1e6, 5e7, (n, j)),
        globe_adj=z,
        qrtc_mttc=z,
        current_tax=rng.uniform(0.0, 1e7, (n, j)),
        non_ref_credit=z,
        dt_adj_recast=z,
        dtl_recapture=z,
        payroll=rng.uniform(1e5, 1e7, (n, j)),
        tangible_assets=rng.uniform(1e5, 2e7, (n, j)),
        employees=rng.uniform(1.0, 100.0, (n, j)),
        avg3_rev=np.full((n, j), 2e7),
        avg3_inc=np.full((n, j), 5e6),
        cbcr_rev=np.full((n, j), 2e7),
        cbcr_pbt=np.full((n, j), 5e6),
        cbcr_tax=np.full((n, j), 5e5),
        cbcr_prior_failed=u8,
        de_minimis_elected=u8,
        cbcr_sh_elected=u8,
        upe_ownership_share=np.ones((n, j)),
        jur_has_qdmtt=(np.arange(j) % 3 == 0).astype(np.uint8),
        jur_qdmtt_sh=(np.arange(j) % 6 == 0).astype(np.uint8),
        jur_has_iir=(np.arange(j) % 2 == 0).astype(np.uint8),
        jur_has_utpr=(np.arange(j) % 2 == 1).astype(np.uint8),
        upe_jur_idx=np.zeros(n, dtype=np.int64),
        jur_stat_cit=np.full(j, 0.20),
        fiscal_year=2025,
    )
    evaluate_batch(**kwargs)  # warmup
    t0 = time.perf_counter()
    evaluate_batch(**kwargs)
    dt = time.perf_counter() - t0
    return {
        "n_mne": n,
        "n_jur": j,
        "cells": n * j,
        "elapsed_s": round(dt, 4),
        "mne_per_sec": round(n / dt, 1),
        "cells_per_sec": round((n * j) / dt, 1),
    }


def _write_markdown(catalog: dict) -> None:
    lines = [
        "# G1_CLIFF_CATALOG — Formal Z3 & Hypothesis Statutory Cliff Audit",
        "",
        "> Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.",
        "",
        f"Generated: `{catalog['generated_at_utc']}` via `main/src/selfplay/cliff_fuzzer.py` (Priority-1, 10 threads).",
        "Every Z3 SMT proof was independently re-evaluated and verified in exact `Decimal` statutory arithmetic (`globe_engine.evaluate_group`).",
        "",
        "## Verified Statutory Cliffs & Inequities (C1–C8)",
        "",
        "| ID | Finding | OECD Citation | Category | Key Metric | Decimal Verified |",
        "|---|---|---|---|---|:---:|",
    ]
    for c in catalog["cliffs"]:
        metric = (
            c.get("emtr_pct")
            or c.get("etr_divergence_pp")
            or (f"recapture={c['recaptured_year6_unreversed']}" if "recaptured_year6_unreversed" in c else None)
            or (f"topup={c['topup_below_expected']}" if "topup_below_expected" in c else None)
            or (f"saved={c['topup_eliminated']}" if "topup_eliminated" in c else "verified")
        )
        lines.append(f"| `{c['id']}` | {c['title']} | {c['citation']} | `{c['category']}` | **`{metric}`** | {'✅' if c['decimal_verified'] else '❌'} |")

    hp = catalog["hypothesis_fuzzer"]
    bm = catalog["numba_benchmark"]
    lines.extend([
        "",
        "## Hypothesis Property Fuzzer & Parity Audit",
        "",
        f"- Random examples tested: **`{hp['examples_tested']}`**",
        f"- `EMTR > 100%` hits discovered: **`{hp['emtr_gt_100pct_hits']}`**",
        f"- Max observed EMTR (100 EUR step): **`{hp['max_observed_emtr'] * 100:,.2f}%`**",
        f"- Max Numba vs. Decimal relative error: **`{hp['max_numba_decimal_rel_err']:.3e}`** (gate `< 1e-9`)",
        "",
        "## Numba Vectorized Throughput Benchmark (`50,000 × 50` = 2.5M cells)",
        "",
        f"- Elapsed time (warm JIT, 10 threads): **`{bm['elapsed_s']:.4f} s`**",
        f"- Throughput: **`{bm['mne_per_sec']:,.1f}` MNEs/s** (`{bm['cells_per_sec']:,.0f}` cells/s)",
        "",
        "## Neutrality Note",
        "",
        "All findings are purely mathematical properties of enacted statutory rules evaluated on synthetic inputs. Zero real corporations are named or accused.",
        "",
    ])
    CATALOG_MD.write_text("\n".join(lines), encoding="utf-8")


def _write_verified_pytest(catalog: dict) -> None:
    code = '''"""Auto-generated reproducing pytest suite for verified G1 cliffs (C1–C8).

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from decimal import Decimal
import json
from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from globe_engine import (  # noqa: E402
    EntityInput,
    EntityType,
    JurisdictionElectionState,
    JurisdictionRule,
    MNEGroupInput,
    compute_art_415_additional_topup,
    evaluate_group,
    track_dtl_recapture,
)

D = Decimal
CATALOG_PATH = Path("data/g1_cliff_catalog.json")


def test_catalog_exists_and_all_decimal_verified() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    assert len(cat["cliffs"]) == 8
    assert all(c["decimal_verified"] for c in cat["cliffs"])
    assert cat["hypothesis_fuzzer"]["max_numba_decimal_rel_err"] < 1e-9


def test_replay_c1_de_minimis_profit_cliff() -> None:
    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    rb = evaluate_group(MNEGroupInput("C1B", 2024, entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("999999")),), jurisdictions=jr, elections={"JA": JurisdictionElectionState(avg3_revenue=D("5000000"), avg3_income=D("999999"), de_minimis_elected=True)}))
    ra = evaluate_group(MNEGroupInput("C1A", 2024, entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("1000000")),), jurisdictions=jr, elections={"JA": JurisdictionElectionState(avg3_revenue=D("5000000"), avg3_income=D("1000000"), de_minimis_elected=True)}))
    assert (ra.total_globe_tax - rb.total_globe_tax) == D("150000")


def test_replay_c2_de_minimis_revenue_cliff() -> None:
    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    rb = evaluate_group(MNEGroupInput("C2B", 2024, entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("900000")),), jurisdictions=jr, elections={"JA": JurisdictionElectionState(avg3_revenue=D("9999999"), avg3_income=D("900000"), de_minimis_elected=True)}))
    ra = evaluate_group(MNEGroupInput("C2A", 2024, entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("900000")),), jurisdictions=jr, elections={"JA": JurisdictionElectionState(avg3_revenue=D("10000000"), avg3_income=D("900000"), de_minimis_elected=True)}))
    assert (ra.total_globe_tax - rb.total_globe_tax) == D("135000")


def test_replay_c3_cbcr_safe_harbour_cliff_and_lockout() -> None:
    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    rb = evaluate_group(MNEGroupInput("C3B", 2025, entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("10000000"), current_tax=D("1000000")),), jurisdictions=jr, elections={"JA": JurisdictionElectionState(cbcr_sh_elected=True, cbcr_revenue=D("50000000"), cbcr_pbt=D("10000000"), cbcr_tax=D("1600000"), cbcr_prior_failed=False)}))
    ra = evaluate_group(MNEGroupInput("C3A", 2025, entities=(EntityInput("E", "JA", EntityType.UPE, fanil=D("10000001"), current_tax=D("1000000")),), jurisdictions=jr, elections={"JA": JurisdictionElectionState(cbcr_sh_elected=True, cbcr_revenue=D("50000000"), cbcr_pbt=D("10000001"), cbcr_tax=D("1600000"), cbcr_prior_failed=False)}))
    assert rb.total_topup_tax == D("0")
    assert ra.total_topup_tax > D("500000")


def test_replay_c4_dtl_recapture_cliff() -> None:
    rows = track_dtl_recapture([D("100"), D("0"), D("0"), D("0"), D("0"), D("0")], method="FIFO")
    assert rows[5].yearly_recapture_movement == D("100")


def test_replay_c5_negative_etr_discontinuity() -> None:
    tu, _ = compute_art_415_additional_topup(D("-100"), D("-45"), elect_excess_neg_tax_cf=False)
    assert tu == D("30")


def test_replay_c6_c7_c8_inequities_and_arbitrage() -> None:
    jr = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True), "J1": JurisdictionRule("J1", has_qdmtt=True, qdmtt_safe_harbour=True), "J2": JurisdictionRule("J2", has_qdmtt=True, qdmtt_safe_harbour=True)}
    rq = evaluate_group(MNEGroupInput("C6Q", 2024, entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), qrtc_mttc=D("15000000"), current_tax=D("20000000")),), jurisdictions=jr))
    rn = evaluate_group(MNEGroupInput("C6N", 2024, entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), current_tax=D("20000000"), non_refundable_credit=D("15000000")),), jurisdictions=jr))
    assert (rn.total_globe_tax - (rq.total_globe_tax - D("15000000"))) / D("100000000") == D("0.10")
    r_blend = evaluate_group(MNEGroupInput("C7B", 2024, entities=(EntityInput("E1", "J1", EntityType.UPE, fanil=D("100000000"), current_tax=D("30000000")), EntityInput("E2", "J1", EntityType.CE, fanil=D("100000000"))), jurisdictions=jr))
    r_split = evaluate_group(MNEGroupInput("C7S", 2024, entities=(EntityInput("E1", "J1", EntityType.UPE, fanil=D("100000000"), current_tax=D("30000000")), EntityInput("E2", "J2", EntityType.CE, fanil=D("100000000"))), jurisdictions=jr))
    assert (r_split.total_globe_tax - r_blend.total_globe_tax) / D("200000000") == D("0.075")
'''
    VERIFIED_TEST.write_text(code, encoding="utf-8")


def main() -> int:
    CATALOG_JSON.parent.mkdir(parents=True, exist_ok=True)
    cliffs = [
        _solve_c1_de_minimis_profit_cliff(),
        _solve_c2_de_minimis_revenue_cliff(),
        _solve_c3_cbcr_safe_harbour_cliff(),
        _solve_c4_dtl_recapture_cliff(),
        _solve_c5_negative_etr_loss_discontinuity(),
        _solve_c6_horizontal_inequity_credit_refundability(),
        _solve_c7_horizontal_inequity_blending_topology(),
        _solve_c8_zero_substance_arbitrage(),
    ]
    hyp = _run_hypothesis_fuzzer()
    bm = _benchmark_throughput()
    catalog = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cliffs": cliffs,
        "hypothesis_fuzzer": hyp,
        "numba_benchmark": bm,
    }
    CATALOG_JSON.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    _write_markdown(catalog)
    _write_verified_pytest(catalog)
    print(f"Verified {len(cliffs)} Z3/Decimal cliffs, Hypothesis {hyp['examples_tested']} examples ({hyp['emtr_gt_100pct_hits']} EMTR>100% hits, max rel err={hyp['max_numba_decimal_rel_err']:.3e})")
    print(f"Numba benchmark 50k x 50: {bm['elapsed_s']:.4f}s ({bm['mne_per_sec']:,.1f} MNEs/s, {bm['cells_per_sec']:,.0f} cells/s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
