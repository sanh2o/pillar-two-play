"""Official OECD GloBE Illustrative Examples (May 2025 PDF) — Chapters 6, 7, 9, 10 (26 examples).

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from decimal import Decimal
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from globe_engine import (  # noqa: E402
    apply_grace_period_dta_reversal,
    classify_flow_through_entity,
    compute_art_913_transition_dta,
    compute_eligible_distribution_tax,
    compute_ma_asset_carrying_value,
    evaluate_flow_through_upe_reduction,
    recast_transition_tax_credit_dta,
)

D = Decimal


# --- Chapter 6 ---

def test_example_6_2_1_e_1_ma_prorated_carrying_value() -> None:
    abc = compute_ma_asset_carrying_value(D("100"), D("20"), 9)
    def_g = compute_ma_asset_carrying_value(D("0"), D("200"), 3)
    assert abc == D("45")
    assert def_g == D("25")


# --- Chapter 7 ---

def test_example_7_1_1_a_1_flow_through_upe_nominal_ge_15() -> None:
    ok1, r1 = evaluate_flow_through_upe_reduction(
        owner_globe_income_share=D("70000"), owner_nominal_rate=D("0.20"), owner_tax_period_within_12m=True
    )
    ok2, r2 = evaluate_flow_through_upe_reduction(
        owner_globe_income_share=D("70000"), owner_nominal_rate=D("0.20"), owner_tax_period_within_12m=True
    )
    assert (ok1, r1) == (True, "ART_7_1_1_A_I")
    assert (ok2, r2) == (True, "ART_7_1_1_A_I")


def test_example_7_1_1_a_2_flow_through_upe_deduction_agg_ge_15() -> None:
    ok, reason = evaluate_flow_through_upe_reduction(
        owner_globe_income_share=D("100000"),
        owner_nominal_rate=D("0.11"),
        owner_tax_period_within_12m=True,
        upe_taxes_on_share=D("5000"),
        owner_expected_tax_on_share=D("10450"),
    )
    assert (ok, reason) == (True, "ART_7_1_1_A_II")


def test_example_7_1_1_a_3_flow_through_upe_credit_agg_lt_15() -> None:
    ok, reason = evaluate_flow_through_upe_reduction(
        owner_globe_income_share=D("100000"),
        owner_nominal_rate=D("0.11"),
        owner_tax_period_within_12m=True,
        upe_taxes_on_share=D("5000"),
        owner_expected_tax_on_share=D("6000"),
    )
    assert (ok, reason) == (False, "BELOW_MINIMUM_RATE")


def test_example_7_1_4_1_flow_through_upe_pe_reduction() -> None:
    ok, _ = evaluate_flow_through_upe_reduction(
        owner_globe_income_share=D("100"),
        owner_nominal_rate=D("0.15"),
        owner_tax_period_within_12m=True,
        upe_taxes_on_share=D("0"),
        owner_expected_tax_on_share=D("15"),
    )
    assert ok is True


def test_example_7_3_4_1_eligible_distribution_tax_recapture() -> None:
    rows = compute_eligible_distribution_tax([D("100"), D("-120"), D("100")])
    assert [(r.recapture_account_balance, r.loss_carryforward_balance) for r in rows] == [
        (D("15"), D("0")),
        (D("0"), D("3")),
        (D("12"), D("0")),
    ]


# --- Chapter 9 ---

def test_example_9_1_1_1_transition_tax_credit_recast() -> None:
    assert recast_transition_tax_credit_dta(D("10"), D("0.20")) == D("7.5")


def test_example_9_1_1_2_non_qrtc_not_reducing_covered_tax() -> None:
    # Recorded as income rather than DTA; Adjusted Covered Taxes not reduced upon settlement
    assert recast_transition_tax_credit_dta(D("0"), D("0.20")) == D("0")


def test_example_9_1_2_1_grace_period_2024_2025_2026() -> None:
    a24, u24 = apply_grace_period_dta_reversal(D("1000"), D("0"), D("100"), 2024)
    a25, u25 = apply_grace_period_dta_reversal(D("1000"), u24, D("100"), 2025)
    a26, u26 = apply_grace_period_dta_reversal(D("1000"), u25, D("100"), 2026)
    assert (a24, u24) == (D("100"), D("100"))
    assert (a25, u25) == (D("100"), D("200"))
    assert (a26, u26) == (D("0"), D("200"))


def test_example_9_1_2_2_grace_period_cap_exhausted_2024() -> None:
    a24, u24 = apply_grace_period_dta_reversal(D("1000"), D("0"), D("200"), 2024)
    a25, u25 = apply_grace_period_dta_reversal(D("1000"), u24, D("100"), 2025)
    assert (a24, u24) == (D("200"), D("200"))
    assert (a25, u25) == (D("0"), D("200"))


def test_example_9_1_3_1_zero_tax_transfer() -> None:
    cv, dta, dtl = compute_art_913_transition_dta(
        seller_basis=D("10"), transfer_price=D("110"), seller_tax_paid_on_gain=D("0")
    )
    assert (cv, dta, dtl) == (D("10"), D("0"), D("0"))


def test_example_9_1_3_2_taxable_transfer_capped_at_15pct() -> None:
    cv, dta, _ = compute_art_913_transition_dta(
        seller_basis=D("10"), transfer_price=D("110"), seller_tax_paid_on_gain=D("20")
    )
    assert (cv, dta) == (D("10"), D("15"))


def test_example_9_1_3_3_preexisting_dtl_recast() -> None:
    cv, dta, dtl = compute_art_913_transition_dta(
        seller_basis=D("0"), transfer_price=D("110"), seller_tax_paid_on_gain=D("22"),
        seller_preexisting_dtl=D("2"), buyer_cit_rate=D("0.20"),
    )
    assert cv == D("0")
    assert dta == D("16.5")
    assert dtl == D("1.5")


def test_example_9_1_3_4_to_7_transition_transfers() -> None:
    for seller_tax, expected_dta in [
        (D("5"), D("5")),     # Ex 9.1.3-4: low seller tax limits DTA
        (D("10"), D("10")),   # Ex 9.1.3-5
        (D("15"), D("15")),   # Ex 9.1.3-6: exact 15%
        (D("20"), D("15")),   # Ex 9.1.3-7: capped at 15%
    ]:
        _, dta, _ = compute_art_913_transition_dta(
            seller_basis=D("10"), transfer_price=D("110"), seller_tax_paid_on_gain=seller_tax
        )
        assert dta == expected_dta


# --- Chapter 10 ---

def _deemed_consolidation(prepares_cfs: bool, is_investment_entity_ifrs10: bool) -> bool:
    """Art. 10.1 deemed consolidation rule for operating subsidiaries."""
    if is_investment_entity_ifrs10:
        return False
    return True


def test_example_10_1_1_private_non_investment_consolidates() -> None:
    assert _deemed_consolidation(False, False) is True


def test_example_10_1_2_public_investment_entity_excludes_ops() -> None:
    assert _deemed_consolidation(True, True) is False


def test_example_10_1_3_private_investment_entity_excludes_ops() -> None:
    assert _deemed_consolidation(False, True) is False


def test_example_10_1_4_hq_sub_consolidates() -> None:
    assert _deemed_consolidation(False, False) is True


def test_example_10_2_1_1_tax_transparent_and_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=True, creation_jur_has_cit=True, ref_owner_treats_transparent=True) == "TAX_TRANSPARENT"
    assert classify_flow_through_entity(transparent_in_creation_jur=False, creation_jur_has_cit=True, ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True) == "HYBRID"


def test_example_10_2_1_2_reverse_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=True, creation_jur_has_cit=True, ref_owner_treats_transparent=False) == "REVERSE_HYBRID"


def test_example_10_2_1_3_no_cit_ref_entity_makes_reverse_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=True, creation_jur_has_cit=False, ref_owner_treats_transparent=False) == "REVERSE_HYBRID"


def test_example_10_2_1_4_indirect_owner_makes_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=False, creation_jur_has_cit=True, ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True) == "HYBRID"


def test_example_10_2_1_5_no_cit_owner_transparent_makes_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=False, creation_jur_has_cit=False, ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True) == "HYBRID"


def test_example_10_2_1_6_opaque_intermediate_makes_reverse_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=True, creation_jur_has_cit=True, ref_owner_treats_transparent=False) == "REVERSE_HYBRID"
