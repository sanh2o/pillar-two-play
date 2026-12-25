"""Official OECD GloBE Illustrative Examples (May 2025 PDF) — Chapters 6, 7, 9, 10 (27 examples).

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
    EntityInput,
    MNEGroupInput,
    apply_grace_period_dta_reversal,
    classify_flow_through_entity,
    compute_adjusted_covered_taxes,
    compute_art_913_transition_dta,
    compute_eligible_distribution_tax,
    compute_ma_asset_carrying_value,
    covered_tax_reduction_on_credit_settlement,
    deemed_consolidation,
    evaluate_cbcr_safe_harbour,
    evaluate_flow_through_upe_reduction,
    evaluate_group,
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
    # Person 1 and Person 2 have the same figures. Person 1's loss of 50,000 from another business does not matter:
    # the test looks at the nominal rate, not at the tax of 4,000 that is left.
    reduction = D("0")
    for tax_paid in (D("4000"), D("14000")):
        ok, reason = evaluate_flow_through_upe_reduction(
            owner_globe_income_share=D("70000"), owner_nominal_rate=D("0.20"), owner_tax_period_within_12m=True,
            owner_expected_tax_on_share=tax_paid,
        )
        assert (ok, reason) == (True, "ART_7_1_1_A_I")
        reduction += D("70000")
    assert reduction == D("140000")


def test_example_7_1_1_a_2_flow_through_upe_deduction_agg_ge_15() -> None:
    ok, reason = evaluate_flow_through_upe_reduction(
        owner_globe_income_share=D("100000"),
        owner_nominal_rate=D("0.11"),
        owner_tax_period_within_12m=True,
        upe_taxes_on_share=D("5000"),
        owner_expected_tax_on_share=D("0.11") * (D("200000") - D("10000")) / 2,  # 10,450
    )
    assert (ok, reason) == (True, "ART_7_1_1_A_II")


def test_example_7_1_1_a_3_flow_through_upe_credit_agg_lt_15() -> None:
    ok, reason = evaluate_flow_through_upe_reduction(
        owner_globe_income_share=D("100000"),
        owner_nominal_rate=D("0.11"),
        owner_tax_period_within_12m=True,
        upe_taxes_on_share=D("5000"),
        owner_expected_tax_on_share=D("0.11") * D("100000") - D("5000"),  # 6,000 after the credit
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

def _simplified_etr_ok(year: int, tax: Decimal) -> bool:
    ok, _ = evaluate_cbcr_safe_harbour(
        elected=True, prior_failed=False, fiscal_year=year,
        cbcr_revenue=D("20000000"), cbcr_pbt=D("2000"), cbcr_tax=tax, sbie_amount=D("0"),
    )
    return ok


def test_example_9_1_1_1_transition_tax_credit_recast() -> None:
    assert recast_transition_tax_credit_dta(D("10"), D("0.20")) == D("7.5")


def test_example_9_1_1_2_non_qrtc_not_reducing_covered_tax() -> None:
    # The credit of 10 was booked as income in 2022; using it in 2027 does not lower Adjusted Covered Taxes.
    # The OECD gives no tax for 2027; 20 is ours.
    red = covered_tax_reduction_on_credit_settlement(D("10"), arose_before_transition_year=True)
    assert red == D("0")
    assert compute_adjusted_covered_taxes(EntityInput("A", "CA", current_tax=D("20"), non_refundable_credit=red)) == D("20")
    assert covered_tax_reduction_on_credit_settlement(D("10"), arose_before_transition_year=False) == D("10")


def test_example_9_1_2_1_grace_period_2024_2025_2026() -> None:
    a24, u24 = apply_grace_period_dta_reversal(D("1000"), D("0"), D("100"), 2024)
    a25, u25 = apply_grace_period_dta_reversal(D("1000"), u24, D("100"), 2025)
    a26, u26 = apply_grace_period_dta_reversal(D("1000"), u25, D("100"), 2026)
    assert (a24, u24) == (D("100"), D("100"))
    assert (a25, u25) == (D("100"), D("200"))
    assert (a26, u26) == (D("0"), D("200"))
    # Simplified ETR test with current tax of 200, 220 and 240 on a profit of 2,000: 15%, 16%, then 12%
    assert [_simplified_etr_ok(y, c + a) for y, c, a in ((2024, D("200"), a24), (2025, D("220"), a25), (2026, D("240"), a26))] == [True, True, False]


def test_example_9_1_2_2_grace_period_cap_exhausted_2024() -> None:
    a24, u24 = apply_grace_period_dta_reversal(D("1000"), D("0"), D("200"), 2024)
    a25, u25 = apply_grace_period_dta_reversal(D("1000"), u24, D("100"), 2025)
    assert (a24, u24) == (D("200"), D("200"))
    assert (a25, u25) == (D("0"), D("200"))
    # Current tax of 100 in both years: 15% in 2024, 5% in 2025
    assert [_simplified_etr_ok(y, D("100") + a) for y, a in ((2024, a24), (2025, a25))] == [True, False]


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
    # B Co carries the asset at 10 with a tax basis of nil (its DTL of 2 at 20%); the taxable gain is 110, the tax 22
    kw = dict(seller_basis=D("10"), seller_tax_basis=D("0"), transfer_price=D("110"), buyer_cit_rate=D("0.15"))
    cv, dta, dtl = compute_art_913_transition_dta(seller_tax_paid_on_gain=D("22"), **kw)
    assert (cv, dta, dtl, dta - dtl) == (D("10"), D("16.5"), D("1.5"), D("15"))
    # Para. 14: without tax on the transfer only the old DTL remains
    assert compute_art_913_transition_dta(seller_tax_paid_on_gain=D("0"), **kw) == (D("10"), D("0"), D("1.5"))


def test_example_9_1_3_4_gain_taxed_at_10_percent() -> None:
    cv, dta, _ = compute_art_913_transition_dta(
        seller_basis=D("10"), transfer_price=D("110"), seller_tax_paid_on_gain=D("100") * D("0.10")
    )
    assert (cv, dta) == (D("10"), D("10"))


def test_example_9_1_3_5_gain_partly_covered_by_a_loss() -> None:
    # Tax paid is 8 (10% of 100 - 20). Without the gain, B Co's loss of 20 would have created an asset of 2
    cv, dta, _ = compute_art_913_transition_dta(
        seller_basis=D("10"), transfer_price=D("110"),
        seller_tax_paid_on_gain=(D("100") - D("20")) * D("0.10"), seller_other_tax_effects=D("20") * D("0.10"),
    )
    assert (cv, dta) == (D("10"), D("10"))
    # C Co sells for 110: no current tax, the asset of 10 reverses
    res = evaluate_group(MNEGroupInput("G", 2024, entities=(EntityInput("C", "CC", fanil=D("110") - cv, dt_adj_recast=dta),)))
    assert res.jurisdiction_results[("CC", "STANDARD")].etr == D("0.10")


def test_example_9_1_3_6_gain_covered_by_loss_carried_forward() -> None:
    # No tax was paid, but the gain used up an asset of 20 (losses of 100 at 20%); the limit is 15% of the gain
    cv, dta, _ = compute_art_913_transition_dta(
        seller_basis=D("10"), transfer_price=D("110"),
        seller_tax_paid_on_gain=D("0"), seller_other_tax_effects=D("100") * D("0.20"),
    )
    assert (cv, dta) == (D("10"), D("15"))


def test_example_9_1_3_7_buyer_books_the_asset_at_fair_value() -> None:
    cv, dta, _ = compute_art_913_transition_dta(
        seller_basis=D("10"), transfer_price=D("110"), seller_tax_paid_on_gain=D("20")
    )
    assert (cv, dta) == (D("10"), D("15"))
    # Ten years, straight line: 10 a year of extra amortisation is left out, and 1.5 of the asset reverses
    extra_income = (D("110") - cv) / 10
    assert (extra_income, dta / 10) == (D("10"), D("1.5"))
    assert dta / 10 / extra_income == D("0.15")
    # Sale after two years for 100: GloBE gain 92 against 12 in the accounts; the remaining asset of 12 reverses
    globe_gain, book_gain = D("100") - cv * D("0.8"), D("100") - D("110") * D("0.8")
    assert (globe_gain, book_gain, dta * D("0.8")) == (D("92"), D("12"), D("12"))
    assert (dta * D("0.8")) / (globe_gain - book_gain) == D("0.15")


# --- Chapter 10 ---

_HQ = {"HQ": ("Op1", "Op2")}


def test_example_10_1_1_private_non_investment_consolidates() -> None:
    tree = {"Invest": ("HQ", "Op1", "Op2", "MNE1", "MNE2"), "MNE1": ("Sub1",), "MNE2": ("Sub2",)}
    assert deemed_consolidation("Invest", tree) == {"Invest", "HQ", "Op1", "Op2", "MNE1", "Sub1", "MNE2", "Sub2"}


def test_example_10_1_2_public_investment_entity_excludes_ops() -> None:
    # Invest Co is an IFRS 10 investment entity; Service Co serves it, Headquarters Co runs the operating business
    tree = {"Invest": ("Service", "HQ"), **_HQ}
    kw = dict(investment_entities=frozenset({"Invest"}), service_entities=frozenset({"Service"}))
    assert deemed_consolidation("Invest", tree, **kw) == {"Invest", "Service"}
    assert deemed_consolidation("HQ", tree, **kw) == {"HQ", "Op1", "Op2"}


def test_example_10_1_3_private_investment_entity_excludes_ops() -> None:
    # As 10.1-2, but Invest Co prepares no accounts. The rule deems it to, with the same result.
    tree = {"Invest": ("Service", "HQ"), **_HQ}
    kw = dict(investment_entities=frozenset({"Invest"}), service_entities=frozenset({"Service"}))
    assert deemed_consolidation("Invest", tree, **kw) == {"Invest", "Service"}


def test_example_10_1_4_hq_sub_consolidates() -> None:
    # As 10.1-2, but Headquarters Co prepares no accounts. It is not an investment entity, so it is deemed to consolidate.
    assert deemed_consolidation("HQ", _HQ, investment_entities=frozenset({"Invest"})) == {"HQ", "Op1", "Op2"}


def test_example_10_2_1_1_tax_transparent_and_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=True, creation_jur_has_cit=True, ref_owner_treats_transparent=True) == "TAX_TRANSPARENT"
    assert classify_flow_through_entity(transparent_in_creation_jur=False, creation_jur_has_cit=True, ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True) == "HYBRID"


def test_example_10_2_1_2_reverse_hybrid() -> None:
    # A Co sees C Co as opaque and B Co as transparent; both are transparent where they were created
    assert classify_flow_through_entity(transparent_in_creation_jur=True, creation_jur_has_cit=True, ref_owner_treats_transparent=False) == "REVERSE_HYBRID"
    assert classify_flow_through_entity(transparent_in_creation_jur=True, creation_jur_has_cit=True, ref_owner_treats_transparent=True) == "TAX_TRANSPARENT"


def test_example_10_2_1_3_no_cit_ref_entity_makes_reverse_hybrid() -> None:
    # It is B Co's jurisdiction that has no corporate income tax, so B Co does not treat C Co as transparent
    assert classify_flow_through_entity(
        transparent_in_creation_jur=True, creation_jur_has_cit=True,
        ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True,
    ) == "REVERSE_HYBRID"


def test_example_10_2_1_4_indirect_owner_makes_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=False, creation_jur_has_cit=True, ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True) == "HYBRID"


def test_example_10_2_1_5_no_cit_owner_transparent_makes_hybrid() -> None:
    assert classify_flow_through_entity(transparent_in_creation_jur=False, creation_jur_has_cit=False, ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True) == "HYBRID"


def test_example_10_2_1_6_opaque_intermediate_makes_reverse_hybrid() -> None:
    # B Co is the Reference Entity and sees C Co as opaque, although A Co higher up sees it as transparent
    assert classify_flow_through_entity(
        transparent_in_creation_jur=True, creation_jur_has_cit=True,
        ref_owner_treats_transparent=False, any_indirect_owner_treats_transparent=True,
    ) == "REVERSE_HYBRID"
