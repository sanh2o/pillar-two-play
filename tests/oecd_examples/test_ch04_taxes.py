"""Official OECD GloBE Illustrative Examples (May 2025 PDF) — Chapter 4 (35 examples).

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
    CreditBasket,
    EntityInput,
    EntityType,
    JurisdictionElectionState,
    JurisdictionRule,
    MNEGroupInput,
    OwnershipEdge,
    allocate_blended_cfc_tax,
    allocate_cfc_tax_in_order,
    allocate_cross_crediting_tax,
    allocate_topup_to_entities,
    allocate_transparent_cfc_tax,
    apply_credit_under_minimum_tax,
    cap_passive_cfc_pushdown,
    compute_adjusted_covered_taxes,
    compute_art_415_additional_topup,
    compute_excluded_income_tax_reduction,
    compute_globe_income,
    compute_home_tax_with_credits,
    evaluate_group,
    recast_deferred_tax,
    substitute_loss_carryforward_dta,
    track_dtl_recapture,
)

D = Decimal


def _country(year: int, rows: list[tuple[str, str, str, str]]):
    """One country without substance; rows are (entity, GloBE Income, current tax, deferred tax)."""
    ents = tuple(EntityInput(i, "JX", fanil=D(gi), current_tax=D(ct), dt_adj_recast=D(dt)) for i, gi, ct, dt in rows)
    return evaluate_group(MNEGroupInput("G", year, entities=ents)).jurisdiction_results[("JX", "STANDARD")]


def _r2(x: Decimal) -> Decimal:
    return round(x, 2)


def test_example_4_1_3_1_net_basis_tax_reduction() -> None:
    red = compute_excluded_income_tax_reduction(D("100"), D("200"), D("40"))
    assert red == D("20")
    a = EntityInput("A", "CA", fanil=D("200"), excluded_dividends=D("100"), current_tax=D("40"), tax_reductions=red)
    assert (compute_globe_income(a), compute_adjusted_covered_taxes(a)) == (D("100"), D("20"))


def test_example_4_1_5_1_loss_year_additional_topup() -> None:
    # GloBE Loss 100, tax loss 120 at 15%: tax of -18 against -15 expected
    y1 = _country(2024, [("A", "-100", "0", "-18")])
    assert y1.additional_current_topup == D("3")
    # Year 2: income 120, the deferred tax asset of 18 reverses
    y2 = _country(2025, [("A", "120", "0", "18")])
    assert (y2.etr, y2.jurisdictional_topup_tax) == (D("0.15"), D("0"))


def test_example_4_1_5_2_loss_year_two_entities() -> None:
    # A Co 1: loss 100, tax -18. A Co 2: income 50, tax 7.5. Together: loss 50, tax -10.5 against -7.5 expected
    jr = _country(2024, [("A1", "-100", "0", "-18"), ("A2", "50", "7.5", "0")])
    assert (jr.net_globe_income, jr.adj_covered_tax, jr.additional_current_topup) == (D("-50"), D("-10.5"), D("3"))
    # Art. 5.4.3 gives all of it to A Co 1, not to the profitable A Co 2
    shares = allocate_topup_to_entities(
        [("A1", D("-100"), D("-18")), ("A2", D("50"), D("7.5"))], D("3"), net_globe_income=D("-50")
    )
    assert shares == {"A1": D("3")}


def test_example_4_1_5_2_topup_reaches_the_parent_of_the_loss_entity() -> None:
    """The figures of Example 4.1.5-2 inside a full group: the IIR follows A Co 1, which its parent owns to 80%."""
    ents = (
        EntityInput("P", "JP", EntityType.UPE),
        EntityInput("A1", "JA", fanil=D("-100"), dt_adj_recast=D("-18")),
        EntityInput("A2", "JA", fanil=D("50"), current_tax=D("7.5")),
    )
    grp = MNEGroupInput(
        "G", 2024, entities=ents,
        ownership_edges=(OwnershipEdge("P", "A1", D("0.8"), controlling=True), OwnershipEdge("P", "A2", D("1"), controlling=True)),
        jurisdictions={
            "JP": JurisdictionRule("JP", has_iir=True, has_utpr=True),
            "JA": JurisdictionRule("JA"),
        },
    )
    res = evaluate_group(grp)
    assert (res.total_iir, res.total_utpr) == (D("2.4"), D("0"))


def test_example_4_1_5_3_loss_year_sheltered_by_other_entity() -> None:
    # As 4.1.5-2 with a 25% rate: A Co 2 pays 12.5, together -5.5, which is not below the expected -7.5
    jr = _country(2024, [("A1", "-100", "0", "-18"), ("A2", "50", "12.5", "0")])
    assert (jr.adj_covered_tax, jr.additional_current_topup) == (D("-5.5"), D("0"))


def test_example_4_1_5_4_excluded_dividend_related_loss_no_topup() -> None:
    tu, cf = compute_art_415_additional_topup(D("-150"), D("-22.5"), elect_excess_neg_tax_cf=False)
    assert tu == D("0")
    assert cf == D("0")


def test_example_4_1_5_5_excess_negative_tax_expense_cf() -> None:
    tu, cf = compute_art_415_additional_topup(D("-100"), D("-45"), elect_excess_neg_tax_cf=True)
    assert tu == D("0")
    assert cf == D("30")
    # Year 2: GI 300, reversing DTA 45, minus CF 30 -> ACT 15, ETR 5%, topup 30
    grp_y2 = MNEGroupInput(
        "G", 2024,
        entities=(EntityInput("X", "JX", fanil=D("300"), current_tax=D("45")),),
        elections={"JX": JurisdictionElectionState(excess_neg_tax_cf_in=cf)},
    )
    res_y2 = evaluate_group(grp_y2)
    jr = res_y2.jurisdiction_results[("JX", "STANDARD")]
    assert jr.adj_covered_tax == D("15")
    assert jr.etr == D("0.05")
    assert jr.jurisdictional_topup_tax == D("30")


def test_example_4_3_2_1_blended_cfc_allocation() -> None:
    alloc, excl = allocate_blended_cfc_tax(
        D("20"), D("0.13125"),
        [("A", D("100"), D("0.10"), True), ("B", D("50"), D("0.20"), True), ("C", D("25"), D("0.05"), True)],
    )
    assert round(alloc["A"], 2) == D("12.12")
    assert alloc["B"] == D("0")
    assert round(alloc["C"], 2) == D("7.88")
    assert excl == D("0")


def test_example_4_3_2_2_blended_cfc_with_non_ce() -> None:
    alloc, excl = allocate_blended_cfc_tax(
        D("20"), D("0.13125"),
        [
            ("A1", D("25"), D("0.10"), False),
            ("A2", D("75"), D("0.10"), True),
            ("B", D("50"), D("0.20"), True),
            ("C", D("25"), D("0.05"), True),
        ],
    )
    assert round(alloc["A2"], 2) == D("9.09")
    assert round(alloc["C"], 2) == D("7.88")
    assert round(excl, 2) == D("3.03")


def test_example_4_3_2_3_cross_crediting_worldwide() -> None:
    items = [
        ("PE1", D("100"), D("5"), True),
        ("PE2", D("250"), D("25"), True),
        ("PE3", D("-50"), D("0"), True),
        ("ACo", D("200"), D("19.5"), True),
        ("CCo", D("200"), D("20"), False),
        ("Main", D("100"), D("20"), True),
    ]
    home = _home(D("400"), D("0.20"), {"all": items})
    assert (home.taxable_income, home.pre_credit_tax, home.credit_limit["all"]) == (D("1200"), D("240"), D("160"))
    assert (home.tax_payable, home.allocable_covered_tax["all"]) == (D("150.5"), D("70.5"))
    alloc, excl = allocate_cross_crediting_tax(home.allocable_covered_tax["all"], D("0.20"), items)
    assert {k: _r2(v) for k, v in alloc.items()} == {
        "PE1": D("13.14"), "PE2": D("21.89"), "PE3": D("0"), "ACo": D("17.95"), "Main": D("0"),
    }
    assert _r2(excl) == D("17.52")


def test_example_4_3_2_4_cross_crediting_exempt_dividends() -> None:
    items = [
        ("PE1", D("100"), D("5"), True),
        ("PE2", D("250"), D("25"), True),
        ("PE3", D("-50"), D("0"), True),
        ("Main", D("100"), D("20"), True),
    ]
    home = _home(D("400"), D("0.20"), {"all": items})
    assert (home.pre_credit_tax, home.credit_limit["all"], home.tax_payable) == (D("160"), D("80"), D("110"))
    alloc, excl = allocate_cross_crediting_tax(home.allocable_covered_tax["all"], D("0.20"), items)
    assert alloc == {"PE1": D("11.25"), "PE2": D("18.75"), "PE3": D("0"), "Main": D("0")}
    assert excl == D("0")


def test_example_4_3_2_5_cross_crediting_passive_basket() -> None:
    branch = [("PE1", D("100"), D("25"), True), ("PE2", D("200"), D("60"), True)]
    passive = [("CCo", D("200"), D("19.5"), True), ("DCo", D("200"), D("19.5"), False), ("UPE", D("100"), D("20"), True)]
    home = _home(D("400"), D("0.20"), {"branch": branch, "passive": passive})
    assert (home.credit_limit, home.allowed_credit) == (
        {"branch": D("60"), "passive": D("100")}, {"branch": D("60"), "passive": D("59")},
    )
    assert home.tax_payable == D("121")
    assert home.allocable_covered_tax == {"branch": D("0"), "passive": D("41")}
    alloc, excl = allocate_cross_crediting_tax(home.allocable_covered_tax["passive"], D("0.20"), passive)
    assert alloc == {"CCo": D("20.5"), "UPE": D("0")}
    assert excl == D("20.5")


def test_example_4_3_2_6_cross_crediting_three_baskets() -> None:
    baskets = {
        "branch": [("PE1", D("50"), D("10"), True)],
        "low": [("CCo", D("200"), D("10"), True)],
        "other": [("ACo", D("150"), D("30"), True), ("B1Co", D("200"), D("50"), True), ("B2Co", D("100"), D("25"), False)],
    }
    home = _home(D("300"), D("0.30"), baskets)
    assert (home.taxable_income, home.tax_payable) == (D("1000"), D("175"))
    assert home.credit_limit == {"branch": D("15"), "low": D("60"), "other": D("135")}
    assert home.allocable_covered_tax == {"branch": D("5"), "low": D("50"), "other": D("30")}
    alloc, excl = allocate_cross_crediting_tax(home.allocable_covered_tax["other"], D("0.30"), baskets["other"])
    assert alloc == {"ACo": D("15"), "B1Co": D("10")}
    assert excl == D("5")
    assert allocate_cross_crediting_tax(D("5"), D("0.30"), baskets["branch"]) == ({"PE1": D("5")}, D("0"))
    assert allocate_cross_crediting_tax(D("50"), D("0.30"), baskets["low"]) == ({"CCo": D("50")}, D("0"))


def _home(domestic: Decimal, rate: Decimal, baskets: dict[str, list[tuple[str, Decimal, Decimal, bool]]]):
    """Home tax of the Main Entity from the same rows that the allocation uses."""
    return compute_home_tax_with_credits(domestic, rate, [
        CreditBasket(name, sum((i[1] for i in items), D("0")), sum((i[2] for i in items), D("0")))
        for name, items in baskets.items()
    ])


def test_example_4_3_2_7_expenses_allocated_to_pe_leave_nothing() -> None:
    # Domestic income 300 is after 100 of expenses that count against the PE's 200 for the credit limit
    home = compute_home_tax_with_credits(
        D("300"), D("0.20"), [CreditBasket("branch", D("200"), D("30"), allocated_expense=D("100"))]
    )
    assert (home.taxable_income, home.pre_credit_tax) == (D("500"), D("100"))
    assert (home.credit_limit["branch"], home.allowed_credit["branch"]) == (D("20"), D("20"))
    assert (home.tax_payable, home.domestic_tax, home.allocable_covered_tax["branch"]) == (D("80"), D("80"), D("0"))


def test_example_4_3_2_8_expenses_allocated_to_basket() -> None:
    home = compute_home_tax_with_credits(
        D("300"), D("0.20"), [CreditBasket("branch", D("300"), D("15"), allocated_expense=D("200"))]
    )
    assert (home.taxable_income, home.pre_credit_tax, home.credit_limit["branch"]) == (D("600"), D("120"), D("20"))
    assert (home.tax_payable, home.domestic_tax, home.allocable_covered_tax["branch"]) == (D("105"), D("100"), D("5"))
    alloc, _ = allocate_cross_crediting_tax(
        home.allocable_covered_tax["branch"], D("0.20"),
        [("PE1", D("100"), D("5"), True), ("PE2", D("200"), D("10"), True)],
    )
    assert {k: _r2(v) for k, v in alloc.items()} == {"PE1": D("1.67"), "PE2": D("3.33")}


def test_example_4_3_2_9_grossed_up_distribution() -> None:
    # Foreign income is the distribution of 90 plus the gross-up of 10, not 90. The example gives no home tax rate or
    # result; at 20% the key is 100 x 20% - 10 = 10, which is what the Parent still pays on the distribution.
    grossed_up = D("90") + D("10")
    home = compute_home_tax_with_credits(D("0"), D("0.20"), [CreditBasket("all", grossed_up, D("10"))])
    assert (home.taxable_income, home.allowed_credit["all"], home.allocable_covered_tax["all"]) == (D("100"), D("10"), D("10"))
    assert allocate_cross_crediting_tax(D("10"), D("0.20"), [("Sub1", grossed_up, D("10"), True)]) == ({"Sub1": D("10")}, D("0"))


def test_example_4_3_2_10_netted_limit_and_credit_carry_forward() -> None:
    # Year 1: PE1 -40 and PE2 +40 (tax 4) cancel out in the limit, so the credit of 4 is carried forward
    y1 = compute_home_tax_with_credits(D("100"), D("0.20"), [CreditBasket("branch", D("0"), D("4"))])
    assert (y1.tax_payable, y1.allowed_credit["branch"], y1.unused_credit["branch"]) == (D("20"), D("0"), D("4"))
    assert y1.allocable_covered_tax["branch"] == D("0")
    # Year 2: both PEs earn 40
    y2 = compute_home_tax_with_credits(
        D("100"), D("0.20"), [CreditBasket("branch", D("80"), D("4"), credit_brought_forward=y1.unused_credit["branch"])]
    )
    assert (y2.pre_credit_tax, y2.credit_limit["branch"], y2.tax_payable) == (D("36"), D("16"), D("28"))
    alloc, _ = allocate_cross_crediting_tax(
        y2.allocable_covered_tax["branch"], D("0.20"), [("PE1", D("40"), D("0"), True), ("PE2", D("40"), D("4"), True)]
    )
    assert {k: _r2(v) for k, v in alloc.items()} == {"PE1": D("5.33"), "PE2": D("2.67")}
    assert round(alloc["PE1"] / D("40"), 3) == D("0.133")
    assert round((D("4") + alloc["PE2"]) / D("40"), 3) == D("0.167")


def test_example_4_3_2_11_limit_per_pe() -> None:
    # Year 1: PE1's loss of 40 moves to the Main Entity (Art. 3.4.5), so its domestic income is 60
    y1 = compute_home_tax_with_credits(D("60"), D("0.20"), [CreditBasket("PE2", D("40"), D("4"))])
    assert (y1.taxable_income, y1.credit_limit["PE2"], y1.tax_payable) == (D("100"), D("8"), D("16"))
    assert (y1.domestic_tax, y1.allocable_covered_tax["PE2"]) == (D("12"), D("4"))
    assert _country(2024, [("Main", "60", "16", "0")]).adj_covered_tax - y1.allocable_covered_tax["PE2"] == D("12")
    assert y1.domestic_tax / D("60") == (D("4") + y1.allocable_covered_tax["PE2"]) / D("40") == D("0.20")
    # Year 2: PE1's income of 40 also counts as the Main Entity's
    y2 = compute_home_tax_with_credits(D("140"), D("0.20"), [CreditBasket("PE2", D("40"), D("4"))])
    assert (y2.taxable_income, y2.tax_payable, y2.allocable_covered_tax["PE2"]) == (D("180"), D("32"), D("4"))
    assert y2.domestic_tax / D("140") == (D("4") + y2.allocable_covered_tax["PE2"]) / D("40") == D("0.20")


def test_example_4_3_2_12_loss_carried_forward_at_home() -> None:
    # Year 1: PE1 loses 40, which moves to the Main Entity
    y1 = compute_home_tax_with_credits(D("-40"), D("0.20"), [])
    assert (y1.taxable_income, y1.tax_payable) == (D("-40"), D("0"))
    main_y1 = MNEGroupInput(
        "G", 2024, entities=(EntityInput("Main", "JX", fanil=D("-40")),),
        elections={"JX": JurisdictionElectionState(elect_globe_loss=True)},
    )
    dta = evaluate_group(main_y1).jurisdiction_results[("JX", "STANDARD")].globe_loss_dta_out
    assert dta == D("6")
    # Year 2: domestic 100, less the loss of 40 brought forward, plus PE1's 40
    y2 = compute_home_tax_with_credits(D("100") - D("40") + D("40"), D("0.20"), [CreditBasket("PE2", D("40"), D("4"))])
    assert (y2.taxable_income, y2.pre_credit_tax, y2.credit_limit["PE2"]) == (D("140"), D("28"), D("8"))
    assert (y2.tax_payable, y2.domestic_tax, y2.allocable_covered_tax["PE2"]) == (D("24"), D("20"), D("4"))
    main_y2 = MNEGroupInput(
        "G", 2025,
        entities=(EntityInput("Main", "JX", fanil=D("140"), current_tax=y2.tax_payable, cross_border_tax_out=D("4")),),
        elections={"JX": JurisdictionElectionState(elect_globe_loss=True, globe_loss_dta_in=dta)},
    )
    jr = evaluate_group(main_y2).jurisdiction_results[("JX", "STANDARD")]
    assert jr.adj_covered_tax == D("26")
    assert abs(jr.etr - D("0.185")) < D("0.001")  # 26 / 140 = 18.57%; the OECD prints 18.5%
    assert (D("4") + y2.allocable_covered_tax["PE2"]) / D("40") == D("0.20")


def test_example_4_3_2_13_two_years_with_timing_differences() -> None:
    rate = D("0.20")
    foreign_tax = {"PE1": "25", "ACo": "5", "PE2": "25", "BCo": "65", "CCo": "29.25", "Main": "10"}
    passive_etr = (D("5") + D("25")) / (D("100") + D("500"))  # Country A without the CFC charge: 5%
    expected = {
        1: dict(income={"PE1": "300", "ACo": "100", "PE2": "200", "BCo": "200", "CCo": "300", "Main": "100"},
                payable="160.75", allocable="80.75", back_to_upe="1.45", moved="71.66",
                alloc={"PE1": "26.73", "ACo": "11.45", "PE2": "11.45", "CCo": "23.48", "Main": "7.64"},
                # timing differences: PE1's equipment (200) and PE2's bad debt reserve (-100)
                deferred={"PE1": "200", "PE2": "-100"},
                etr={"X": "0.1982", "A": "0.1612", "B": "0.2145", "C": "0.1758"}),
        2: dict(income={"PE1": "700", "ACo": "100", "PE2": "0", "BCo": "200", "CCo": "300", "Main": "100"},
                payable="200.75", allocable="120.75", back_to_upe="0.61", moved="113.07",
                alloc={"PE1": "81.32", "ACo": "10.61", "PE2": "0", "CCo": "21.75", "Main": "7.07"},
                deferred={"PE1": "-200", "PE2": "100"},
                etr={"X": "0.1954", "A": "0.1522", "B": "0.4000", "C": "0.1700"}),
    }
    for year, want in expected.items():
        items = [(k, D(v), D(foreign_tax[k]), k != "BCo") for k, v in want["income"].items()]
        home = _home(D("400"), rate, {"all": items})
        assert (home.tax_payable, home.allocable_covered_tax["all"]) == (D(want["payable"]), D(want["allocable"]))
        alloc, non_ce = allocate_cross_crediting_tax(home.allocable_covered_tax["all"], rate, items)
        assert alloc.keys() == want["alloc"].keys()
        # the OECD prints 81.325 as 81.32
        assert all(abs(v - D(want["alloc"][k])) < D("0.0055") for k, v in alloc.items()), (year, alloc)
        assert non_ce == D("0")
        # A Co's income is passive: Art. 4.3.3 caps what it receives, and the rest returns to the UPE
        to_aco, back = cap_passive_cfc_pushdown(alloc["ACo"], D("100"), passive_etr)
        assert (to_aco, _r2(back)) == (D("10"), D(want["back_to_upe"]))
        moved = alloc["PE1"] + to_aco + alloc["PE2"] + alloc["CCo"]
        assert _r2(moved) == D(want["moved"])
        dt = {k: recast_deferred_tax(D(v), rate) for k, v in want["deferred"].items()}
        grp = MNEGroupInput("G", 2024, entities=(
            # home income 400 plus the royalty of 100; its withholding tax of 10 is a tax of the UPE
            EntityInput("UPE", "X", EntityType.UPE, fanil=D("500"), current_tax=home.tax_payable + D("10"), cross_border_tax_out=moved),
            EntityInput("PE1", "A", fanil=D("500"), current_tax=D("25"), cross_border_tax_in=alloc["PE1"], dt_adj_recast=dt["PE1"]),
            EntityInput("ACo", "A", fanil=D("100"), current_tax=D("5"), cross_border_tax_in=to_aco),
            EntityInput("PE2", "B", fanil=D("100"), current_tax=D("25"), cross_border_tax_in=alloc["PE2"], dt_adj_recast=dt["PE2"]),
            EntityInput("CCo", "C", fanil=D("300"), current_tax=D("29.25"), cross_border_tax_in=alloc["CCo"]),
        ))
        res = evaluate_group(grp).jurisdiction_results
        assert {j: round(res[(j, "STANDARD")].etr, 4) for j in "XABC"} == {k: D(v) for k, v in want["etr"].items()}, year


def test_example_4_3_2_14_cfc_tax_through_transparent_entity() -> None:
    # C Co is transparent for B Co, its only owner: the CFC tax of 15 follows the income to B Co
    assert allocate_transparent_cfc_tax(D("15"), [("B", D("1"), True)]) == ({"B": D("15")}, D("0"))


def test_example_4_3_2_15_cfc_tax_split_by_owner_view() -> None:
    # A Co is taxed on the 60% held through B Co (sees C Co as transparent) and D Co (does not)
    cfc_tax = D("0.15") * D("0.60") * D("100")
    assert cfc_tax == D("9")
    by_owner, stays_in_c = allocate_transparent_cfc_tax(cfc_tax, [("B", D("0.30"), True), ("D", D("0.30"), False)])
    assert (by_owner, stays_in_c) == ({"B": D("4.5")}, D("4.5"))


def test_example_4_3_3_1_passive_cfc_pushdown_cap() -> None:
    pushed, retained = cap_passive_cfc_pushdown(D("10"), D("50"), D("0.05"))
    assert pushed == D("5")
    assert retained == D("5")
    b = _country(2024, [("B", "100", str(D("5") + pushed), "0")])
    assert (b.etr, b.jurisdictional_topup_tax) == (D("0.10"), D("5"))


def test_example_4_4_1_1_credit_carryforward_excluded() -> None:
    # Year 1: tax 25, credit 15, but at least 17 must be paid, so 7 is carried forward
    tax1, carry1 = apply_credit_under_minimum_tax(D("100"), D("0.25"), D("15"), D("0.17"))
    tax2, carry2 = apply_credit_under_minimum_tax(D("100"), D("0.25"), carry1, D("0.17"))
    assert (tax1, carry1, tax2, carry2) == (D("17"), D("7"), D("18"), D("0"))
    # Art. 4.4.1(e): the carry-forward changes Covered Taxes in neither year
    y1 = _country(2024, [("A", "100", str(tax1), "0")])
    y2 = _country(2025, [("A", "100", str(tax2), "0")])
    assert (y1.etr, y1.jurisdictional_topup_tax) == (D("0.17"), D("0"))
    assert (y2.etr, y2.jurisdictional_topup_tax) == (D("0.18"), D("0"))


def test_example_4_4_1_e_1_substitute_loss_dta_ftc_cf() -> None:
    # Loss 100 at 17.5% = 17.5, less than the credit of 20 carried forward; recast to 15%
    dta = substitute_loss_carryforward_dta(D("100"), D("0.175"), credit_carried_forward=D("20"))
    assert dta == D("15")
    # Year 1: loss 100 with tax of -15, which is what is expected. Year 2: income 100, the asset reverses
    y1, y2 = _country(2024, [("A", "-100", "0", "-15")]), _country(2025, [("A", "100", "0", "15")])
    assert (y1.jurisdictional_topup_tax, y2.etr, y2.jurisdictional_topup_tax) == (D("0"), D("0.15"), D("0"))


def test_example_4_4_1_e_2_substitute_loss_dta_recharacterization() -> None:
    # No credit is carried forward; the loss of 100 is recaptured later, which has the same effect
    dta = substitute_loss_carryforward_dta(D("100"), D("0.175"))
    assert dta == D("15")
    # Year 1: loss 100 with tax of -15, which is what is expected. Year 2: income 100, the asset reverses
    y1, y2 = _country(2024, [("A", "-100", "0", "-15")]), _country(2025, [("A", "100", "0", "15")])
    assert (y1.jurisdictional_topup_tax, y2.etr, y2.jurisdictional_topup_tax) == (D("0"), D("0.15"), D("0"))


def test_example_4_4_1_e_3_deferred_cfc_tax_year1_and_year2() -> None:
    # Year 1: DTL 25 recast to 15 minus FTC 5 = 10; capped at (15%-7%)*100 = 8
    d1 = recast_deferred_tax(D("100"), D("0.25")) - D("5")
    assert d1 == D("10")
    pushed1, ret1 = cap_passive_cfc_pushdown(d1, D("100"), D("0.07"))
    assert (pushed1, ret1) == (D("8"), D("2"))
    assert _country(2024, [("B", "200", "14", str(pushed1))]).etr == D("0.11")
    # Year 2: the limit is (15% - 6.33%) x 200 = 17.34 (the OECD rounds the rate first)
    limit, _ = cap_passive_cfc_pushdown(D("32"), D("200"), D("0.0633"))
    assert limit == D("17.34")
    further = recast_deferred_tax(D("200"), D("0.25")) - D("10")
    assert further == D("20")
    reversal, current, new = allocate_cfc_tax_in_order(-pushed1, D("20"), further, limit)
    assert (reversal, current, new) == (D("-8"), D("20"), D("5.34"))
    b = _country(2025, [("B", "300", str(D("19") + current), str(reversal + new))])
    assert (b.adj_covered_tax, round(b.etr, 4)) == (D("36.34"), D("0.1211"))
    assert -ret1 + further - new == D("12.66")  # what A Co keeps


def test_example_4_4_1_e_4_deferred_pe_tax_recast() -> None:
    # (change in A Co's timing difference, change in foreign tax credit asset, PE's own deferred tax, allocated, PE total)
    for change, credit, own, allocated, total in [
        ("600", "-15", "15", "75", "90"),
        ("-300", "-15", "15", "-60", "-45"),
        ("-300", "30", "-30", "-15", "-45"),
    ]:
        moved = recast_deferred_tax(D(change), D("0.20")) + D(credit)  # the credit itself is not recast
        assert (moved, D(own) + moved) == (D(allocated), D(total))


def test_example_4_4_4_1_dtl_tracking_definition() -> None:
    accounts = {"product 1": "200", "product 2": "200", "service A": "0", "service B": "300"}  # IFRS less tax basis
    dtl = {k: recast_deferred_tax(D(v), D("0.15")) for k, v in accounts.items()}
    assert dtl == {"product 1": D("30"), "product 2": D("30"), "service A": D("0"), "service B": D("45")}
    assert sum(dtl.values()) == D("105")


def test_example_4_4_4_2_fifo_methodology_exact_table() -> None:
    moves = [D(x) for x in [10, 120, 130, 120, 10, 120, 10, -80, 0, -90, 10, -320, -10, -10, -10, -10]]
    rows = track_dtl_recapture(moves, method="FIFO")
    assert [r.outstanding_balance for r in rows] == [D(x) for x in [10, 130, 260, 380, 390, 510, 520, 440, 440, 350, 360, 40, 30, 20, 10, 0]]
    assert [r.max_justifiable for r in rows[5:]] == [D(x) for x in [500, 390, 260, 140, 130, 20, 10, 10, 10, 10, 0]]
    assert [r.unjustified_balance for r in rows[5:]] == [D(x) for x in [10, 130, 180, 300, 220, 340, 30, 20, 10, 0, 0]]
    assert [r.yearly_recapture_movement for r in rows[5:]] == [D(x) for x in [10, 120, 50, 120, -80, 120, -310, -10, -10, -10, 0]]


def test_example_4_4_4_3_lifo_methodology_exact_table() -> None:
    moves = [D(x) for x in [10, 210, 0, 200, 0, -50, -10, -190, -10, -10, -10, -100, -10, -10, -10, -10]]
    rows = track_dtl_recapture(moves, method="LIFO")
    assert [r.outstanding_balance for r in rows] == [D(x) for x in [10, 220, 220, 420, 420, 370, 360, 170, 160, 150, 140, 40, 30, 20, 10, 0]]
    assert [r.max_justifiable for r in rows[5:]] == [D(x) for x in [360, 140, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
    assert [r.unjustified_balance for r in rows[5:]] == [D(x) for x in [10, 220, 170, 160, 150, 140, 40, 30, 20, 10, 0]]
    assert [r.yearly_recapture_movement for r in rows[5:]] == [D(x) for x in [10, 210, -50, -10, -10, -10, -100, -10, -10, -10, -10]]


def test_example_4_4_4_4_pre_transition_fifo_exact_table() -> None:
    moves = [D(x) for x in [10, 100, 130, 70, 0, 120, -20, -80, 0, -90, 10, -360, -10, -10, -10, -10]]
    rows = track_dtl_recapture(moves, method="FIFO", pre_transition_dtl=D("150"))
    assert [r.pre_transition_reversal for r in rows[6:10]] == [D("-20"), D("-80"), D("0"), D("-50")]
    assert [r.outstanding_balance for r in rows] == [D(x) for x in [10, 110, 240, 310, 310, 430, 430, 430, 430, 390, 400, 40, 30, 20, 10, 0]]
    assert [r.max_justifiable for r in rows[5:]] == [D(x) for x in [420, 320, 190, 120, 120, 10, 10, 10, 10, 10, 0]]
    assert [r.yearly_recapture_movement for r in rows[5:]] == [D(x) for x in [10, 100, 130, 70, -40, 120, -360, -10, -10, -10, 0]]
    assert [r.unjustified_balance for r in rows[5:]] == [D(x) for x in [10, 110, 240, 310, 270, 390, 30, 20, 10, 0, 0]]


def test_example_4_4_4_5_pre_transition_lifo_exact_table() -> None:
    moves = [D(x) for x in [10, 190, 0, 150, -10, -50, -40, -190, -10, -10, -10, -140, -10, -10, -10, -10]]
    rows = track_dtl_recapture(moves, method="LIFO", pre_transition_dtl=D("150"))
    assert [r.pre_transition_reversal for r in rows[11:]] == [D("-110"), D("-10"), D("-10"), D("-10"), D("-10")]
    assert [r.outstanding_balance for r in rows] == [D(x) for x in [10, 200, 200, 350, 340, 290, 250, 60, 50, 40, 30, 0, 0, 0, 0, 0]]
    assert [r.max_justifiable for r in rows[5:]] == [D(x) for x in [280, 50, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
    assert [r.yearly_recapture_movement for r in rows[5:]] == [D(x) for x in [10, 190, -140, -10, -10, -10, -30, 0, 0, 0, 0]]
    assert [r.unjustified_balance for r in rows[5:]] == [D(x) for x in [10, 200, 60, 50, 40, 30, 0, 0, 0, 0, 0]]


def test_example_4_4_7_1_unclaimed_accrual_five_year_election() -> None:
    # The OECD gives only the 100 of older DTLs; the movements are ours. Decreases use up the 100 first (counted in
    # Covered Taxes); later ones are reversals of unclaimed accruals (left out).
    rows = track_dtl_recapture([D("50"), D("-40"), D("-80"), D("-30")], method="FIFO", pre_transition_dtl=D("100"))
    assert [r.pre_transition_reversal for r in rows] == [D("0"), D("-40"), D("-60"), D("0")]
    assert [r.adjusted_movement for r in rows] == [D("50"), D("0"), D("-20"), D("-30")]


def test_example_4_4_7_2_annual_unclaimed_accrual_election() -> None:
    # The accrual of 100 in Year 1 is unclaimed and stays out of the balance; Year 2 is claimed and reversals count.
    # The OECD gives only the 100; the other movements are ours.
    rows = track_dtl_recapture([D("100"), D("80"), D("-50")], method="FIFO", unclaimed_accrual_years=frozenset({1}))
    assert [r.outstanding_balance for r in rows] == [D("0"), D("80"), D("30")]


def test_example_4_4_7_3_pre_transition_unclaimed_fifo_exact() -> None:
    moves = [D(x) for x in [10, 100, 130, 70, 0, 120, -20, -80, 0, -90, 10, -360, -10, -10, -10, -10]]
    rows = track_dtl_recapture(moves, method="FIFO", pre_transition_dtl=D("150"))
    assert [r.pre_transition_reversal for r in rows] == [D(x) for x in [0, 0, 0, 0, 0, 0, -20, -80, 0, -50, 0, 0, 0, 0, 0, 0]]
    # what the Unclaimed Accrual election leaves out of Adjusted Covered Taxes
    assert [r.adjusted_movement for r in rows] == [D(x) for x in [10, 100, 130, 70, 0, 120, 0, 0, 0, -40, 10, -360, -10, -10, -10, -10]]
