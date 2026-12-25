"""Official OECD GloBE Illustrative Examples (May 2025 PDF) — Chapter 3 (24 examples).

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
    compute_arms_length_adjustment,
    compute_asset_gain_5yr_spread,
    compute_asymmetric_fx_adjustment,
    compute_excluded_dividend_short_term,
    compute_globe_income,
    compute_intragroup_financing_exclusion,
    compute_pension_adjustment,
    compute_shipping_exclusion,
    fx_translation_accepted,
)

D = Decimal


# Examples 3.1.2-1 to 3.1.2-5 contain no figures: they only say whether a translation method is respected.


def test_example_3_1_2_1_contemporaneous_translation() -> None:
    assert fx_translation_accepted(follows_accounting_standard=True) is True


def test_example_3_1_2_2_monthly_consolidation_yearly_avg() -> None:
    assert fx_translation_accepted(follows_accounting_standard=True, uses_yearly_average=True) is True


def test_example_3_1_2_3_new_acquisition_yearly_avg() -> None:
    assert fx_translation_accepted(follows_accounting_standard=True, uses_yearly_average=True) is True


def test_example_3_1_2_4_parallel_translation_logic_3yr() -> None:
    assert fx_translation_accepted(follows_accounting_standard=True, uses_yearly_average=True) is True
    assert fx_translation_accepted(follows_accounting_standard=True) is True


def test_example_3_1_2_5_hyperinflation_rejects_yearly_avg() -> None:
    assert fx_translation_accepted(
        follows_accounting_standard=True, hyperinflationary=True, uses_yearly_average=True
    ) is False
    # The B Co Group in the same example is not in a hyperinflationary economy, so its yearly averages are fine
    assert fx_translation_accepted(follows_accounting_standard=True, uses_yearly_average=True) is True


def test_example_3_2_1_b_1_short_term_portfolio() -> None:
    excl, incl = compute_excluded_dividend_short_term(
        tranches=[(0, D("200")), (273, D("100"))],
        sales=[],
        dividend_date_days=548,
        dividend_per_share=D("0.10"),
        ownership_pct=D("0.03"),
    )
    assert excl == D("20.00")
    assert incl == D("10.00")


def test_example_3_2_1_b_2_lifo_sale_40_year2() -> None:
    excl, incl = compute_excluded_dividend_short_term(
        tranches=[(0, D("200")), (273, D("100"))],
        sales=[(456, D("40"))],
        dividend_date_days=548,
        dividend_per_share=D("0.10"),
        ownership_pct=D("0.026"),
    )
    assert excl == D("20.00")
    assert incl == D("6.00")


def test_example_3_2_1_b_3_lifo_sale_50_year1() -> None:
    excl, incl = compute_excluded_dividend_short_term(
        tranches=[(0, D("200")), (273, D("100"))],
        sales=[(183, D("50"))],
        dividend_date_days=548,
        dividend_per_share=D("0.10"),
        ownership_pct=D("0.025"),
    )
    assert excl == D("15.00")
    assert incl == D("10.00")


def test_example_3_2_1_c_1_hedging_excluded_equity_gl() -> None:
    # The currency loss of 100 on the loan is excluded at Subgroup B Hold Co, which holds the hedged investment
    tc = compute_globe_income(EntityInput("TC", "CA", fanil=D("1000")))
    sub_b = compute_globe_income(EntityInput("B", "CB", fanil=D("900"), excluded_equity_gl=D("-100")))
    assert (tc, sub_b) == (D("1000"), D("1000"))
    assert D("250") / tc == D("250") / sub_b == D("0.25")


def test_example_3_2_1_f_1_asymmetric_fx_para_a() -> None:
    adj = compute_asymmetric_fx_adjustment(tax_fx_loss_not_in_acct=D("250"))
    assert adj == D("-250")
    ent = EntityInput("A", "CA", fanil=D("625"), asymmetric_fx_adj=adj)
    assert compute_globe_income(ent) == D("375")
    assert D("75") / compute_globe_income(ent) == D("0.20")


def test_example_3_2_1_f_2_asymmetric_fx_para_b() -> None:
    adj = compute_asymmetric_fx_adjustment(acct_fx_loss_not_in_tax=D("125"))
    assert adj == D("125")
    ent = EntityInput("A", "CA", fanil=D("1125"), asymmetric_fx_adj=adj)
    assert compute_globe_income(ent) == D("1250")
    assert D("250") / compute_globe_income(ent) == D("0.20")


def test_example_3_2_1_f_3_asymmetric_fx_para_c_and_d() -> None:
    adj = compute_asymmetric_fx_adjustment(third_curr_acct_gain=D("18"), third_curr_tax_gain=D("18"))
    assert adj == D("0")
    ent = EntityInput("A", "CA", fanil=D("346"), asymmetric_fx_adj=adj)
    assert compute_globe_income(ent) == D("346")
    assert round(D("49") / compute_globe_income(ent), 2) == D("0.14")


def test_example_3_2_1_i_1_accrued_pension_years_1_and_2() -> None:
    adj_y1 = compute_pension_adjustment(D("-20"), D("0"))
    assert adj_y1 == D("20")
    assert compute_globe_income(EntityInput("A", "CA", fanil=D("68"), net_taxes_expense=D("12"), pension_adj=adj_y1)) == D("100")

    adj_y2 = compute_pension_adjustment(D("0"), D("15"))
    assert adj_y2 == D("-15")
    assert compute_globe_income(EntityInput("A", "CA", fanil=D("85"), net_taxes_expense=D("15"), pension_adj=adj_y2)) == D("85")


def test_example_3_2_1_i_2_pension_surplus_year_3() -> None:
    adj_y3 = compute_pension_adjustment(D("30"), D("0"))
    assert adj_y3 == D("-30")
    assert compute_globe_income(EntityInput("A", "CA", fanil=D("114.25"), net_taxes_expense=D("15.75"), pension_adj=adj_y3)) == D("100.00")


def test_example_3_2_3_1_arms_length_excess_deduction() -> None:
    adj_a, adj_b = compute_arms_length_adjustment(
        acct_amount_a=D("100"), tax_amount_a=D("150"),
        acct_amount_b=D("100"), tax_amount_b=D("100"),
        tax_rate_a=D("0.25"), tax_rate_b=D("0.00"),
    )
    assert (adj_a, adj_b) == (D("-50"), D("50"))


def test_example_3_2_3_2_arms_length_unilateral_apa_lower_deduction() -> None:
    adj_a, adj_b = compute_arms_length_adjustment(
        acct_amount_a=D("100"), tax_amount_a=D("80"),
        acct_amount_b=D("100"), tax_amount_b=D("100"),
        tax_rate_a=D("0.25"), tax_rate_b=D("0.00"),
    )
    assert (adj_a, adj_b) == (D("20"), D("-20"))


def test_example_3_2_3_3_arms_length_no_adjustment_low_tax() -> None:
    adj_a, adj_b = compute_arms_length_adjustment(
        acct_amount_a=D("100"), tax_amount_a=D("100"),
        acct_amount_b=D("100"), tax_amount_b=D("50"),
        tax_rate_a=D("0.25"), tax_rate_b=D("0.075"),
    )
    assert (adj_a, adj_b) == (D("0"), D("0"))


def test_example_3_2_6_1_aggregate_asset_gain_5yr_spread() -> None:
    alloc = compute_asset_gain_5yr_spread(D("200"), [D("0"), D("0"), D("25"), D("0")])
    assert alloc == [D("35"), D("35"), D("60"), D("35"), D("35")]


# Examples 3.2.7-1 and 3.2.7-2 give the tax rates but no interest amount; 50 and 40 are ours.
def test_example_3_2_7_1_intragroup_financing_hybrid_debt() -> None:
    addback = compute_intragroup_financing_exclusion(
        interest_expense=D("50"),
        counterparty_etr=D("0.30"),
        borrower_etr=D("0.10"),
        commensurate_taxable_income_increase=False,
    )
    assert addback == D("50")


def test_example_3_2_7_2_intragroup_financing_excess_interest_cf() -> None:
    addback = compute_intragroup_financing_exclusion(
        interest_expense=D("40"),
        counterparty_etr=D("0.30"),
        borrower_etr=D("0.10"),
        commensurate_taxable_income_increase=False,
    )
    assert addback == D("40")


def test_example_3_3_1_1_shipping_exclusion_uncapped() -> None:
    excl = compute_shipping_exclusion(D("100"), D("40"))
    assert excl == D("140")
    assert compute_globe_income(EntityInput("S", "CS", fanil=D("200"), shipping_income_excluded=excl)) == D("60")


def test_example_3_3_1_2_shipping_ancillary_50pct_cap() -> None:
    excl = compute_shipping_exclusion(D("100"), D("60"))
    assert excl == D("150")
    assert compute_globe_income(EntityInput("S", "CS", fanil=D("200"), shipping_income_excluded=excl)) == D("50")


def test_example_3_3_1_3_shipping_loss_excluded() -> None:
    excl = compute_shipping_exclusion(D("-100"), D("-60"))
    assert excl == D("-160")
    assert compute_globe_income(EntityInput("S", "CS", fanil=D("200"), shipping_income_excluded=excl)) == D("360")


def test_example_3_5_4_1_flow_through_third_party_reduction() -> None:
    ent = EntityInput("B", "CB", fanil=D("100"), third_party_share=D("0.20"))
    assert compute_globe_income(ent) == D("80")
