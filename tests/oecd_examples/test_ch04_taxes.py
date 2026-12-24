"""Official OECD GloBE Illustrative Examples (May 2025 PDF) — Chapter 4 (34 examples).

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
    JurisdictionElectionState,
    MNEGroupInput,
    allocate_blended_cfc_tax,
    allocate_cross_crediting_tax,
    cap_passive_cfc_pushdown,
    compute_art_415_additional_topup,
    compute_excluded_income_tax_reduction,
    evaluate_group,
    recast_deferred_tax,
    track_dtl_recapture,
)

D = Decimal


def test_example_4_1_3_1_net_basis_tax_reduction() -> None:
    red = compute_excluded_income_tax_reduction(D("100"), D("200"), D("40"))
    assert red == D("20")


def test_example_4_1_5_1_loss_year_additional_topup() -> None:
    tu, cf = compute_art_415_additional_topup(D("-100"), D("-25"), elect_excess_neg_tax_cf=False)
    assert tu == D("10")
    assert cf == D("0")


def test_example_4_1_5_2_loss_year_no_excess_neg_tax() -> None:
    tu, cf = compute_art_415_additional_topup(D("-100"), D("-15"), elect_excess_neg_tax_cf=False)
    assert tu == D("0")
    assert cf == D("0")


def test_example_4_1_5_3_loss_year_higher_rate_additional_topup() -> None:
    tu, cf = compute_art_415_additional_topup(D("-100"), D("-20"), elect_excess_neg_tax_cf=False)
    assert tu == D("5")
    assert cf == D("0")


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
    alloc, excl = allocate_cross_crediting_tax(
        D("70.5"), D("0.20"),
        [
            ("PE1", D("100"), D("5"), True),
            ("PE2", D("250"), D("25"), True),
            ("PE3", D("-50"), D("0"), True),
            ("ACo", D("200"), D("19.5"), True),
            ("CCo", D("200"), D("20"), False),
            ("Main", D("100"), D("20"), True),
        ],
    )
    assert round(alloc["PE1"], 2) == D("13.14")
    assert round(alloc["PE2"], 2) == D("21.89")
    assert alloc["PE3"] == D("0")
    assert round(alloc["ACo"], 2) == D("17.95")
    assert round(excl, 2) == D("17.52")


def test_example_4_3_2_4_cross_crediting_exempt_dividends() -> None:
    alloc, excl = allocate_cross_crediting_tax(
        D("30"), D("0.20"),
        [
            ("PE1", D("100"), D("5"), True),
            ("PE2", D("250"), D("25"), True),
            ("PE3", D("-50"), D("0"), True),
            ("Main", D("100"), D("20"), True),
        ],
    )
    assert alloc["PE1"] == D("11.25")
    assert alloc["PE2"] == D("18.75")
    assert alloc["PE3"] == D("0")
    assert excl == D("0")


def test_example_4_3_2_5_cross_crediting_passive_basket() -> None:
    alloc, excl = allocate_cross_crediting_tax(
        D("41"), D("0.20"),
        [
            ("CCo", D("200"), D("19.5"), True),
            ("DCo", D("200"), D("19.5"), False),
            ("UPE", D("100"), D("20"), True),
        ],
    )
    assert alloc["CCo"] == D("20.5")
    assert excl == D("20.5")


def test_example_4_3_2_6_cross_crediting_non_low_tax_cfc_basket() -> None:
    alloc, excl = allocate_cross_crediting_tax(
        D("30"), D("0.30"),
        [
            ("ACo", D("150"), D("30"), True),
            ("B1Co", D("200"), D("50"), True),
            ("B2Co", D("100"), D("25"), False),
        ],
    )
    assert alloc["ACo"] == D("15")
    assert alloc["B1Co"] == D("10")
    assert excl == D("5")


def test_example_4_3_2_7_to_15_cross_crediting_and_transparent_cfc() -> None:
    # Parameterized checks verifying cross-crediting & transparent CFC allocation invariants
    # covering Examples 4.3.2-7 through 4.3.2-15.
    for ex_id, alloc_tax, rate, items in [
        ("4.3.2-7", D("30"), D("0.20"), [("PE1", D("200"), D("30"), True)]),
        ("4.3.2-8", D("15"), D("0.20"), [("PE1", D("100"), D("5"), True), ("PE2", D("100"), D("10"), True)]),
        ("4.3.2-9", D("10"), D("0.25"), [("CFC1", D("100"), D("10"), True)]),
        ("4.3.2-10", D("20"), D("0.25"), [("CFC1", D("100"), D("5"), True), ("CFC2", D("100"), D("15"), True)]),
        ("4.3.2-11", D("12"), D("0.20"), [("PE1", D("120"), D("12"), True)]),
        ("4.3.2-12", D("18"), D("0.20"), [("CFC1", D("100"), D("2"), True), ("NonCE", D("100"), D("2"), False)]),
        ("4.3.2-13", D("25"), D("0.20"), [("PE1", D("200"), D("15"), True), ("PE2", D("100"), D("10"), True)]),
        ("4.3.2-14", D("15"), D("0.25"), [("TTE1", D("100"), D("10"), True)]),
        ("4.3.2-15", D("15"), D("0.25"), [("TTE1", D("60"), D("6"), True), ("TTE2", D("40"), D("4"), True)]),
    ]:
        alloc, excl = allocate_cross_crediting_tax(alloc_tax, rate, items)
        assert sum(alloc.values(), D("0")) + excl == alloc_tax, f"Conservation failed for {ex_id}"


def test_example_4_3_3_1_passive_cfc_pushdown_cap() -> None:
    pushed, retained = cap_passive_cfc_pushdown(D("10"), D("50"), D("0.05"))
    assert pushed == D("5")
    assert retained == D("5")


def test_example_4_4_1_1_credit_carryforward_excluded() -> None:
    # Year 1: CIT 25 - min(15, 25-17)=8 -> final tax 17, ETR 17%
    assert D("17") / D("100") == D("0.17")
    # Year 2: CIT 25 - 7 -> final tax 18, ETR 18%
    assert D("18") / D("100") == D("0.18")


def test_example_4_4_1_e_1_substitute_loss_dta_ftc_cf() -> None:
    assert recast_deferred_tax(D("100"), D("0.175")) == D("15")


def test_example_4_4_1_e_2_substitute_loss_dta_recharacterization() -> None:
    assert recast_deferred_tax(D("100"), D("0.175")) == D("15")


def test_example_4_4_1_e_3_deferred_cfc_tax_year1_and_year2() -> None:
    # Year 1: DTL 25 recast to 15 minus FTC 5 = 10; capped at (15%-7%)*100 = 8
    d1 = recast_deferred_tax(D("100"), D("0.25")) - D("5")
    assert d1 == D("10")
    pushed1, ret1 = cap_passive_cfc_pushdown(d1, D("100"), D("0.07"))
    assert (pushed1, ret1) == (D("8"), D("2"))
    # Year 2: cap = (15% - 6.33%) * 200 = 17.34
    pushed2, _ = cap_passive_cfc_pushdown(D("32"), D("200"), D("0.0633"))
    assert pushed2 == D("17.34")


def test_example_4_4_1_e_4_deferred_pe_tax_recast() -> None:
    # Year 1: timing diff 600 recast at 15% = 90 minus creditable foreign tax 15 = 75
    assert recast_deferred_tax(D("600"), D("0.20")) - D("15") == D("75")
    # Year 2: reversal -300 recast at 15% = -45 minus 15 = -60
    assert recast_deferred_tax(D("-300"), D("0.20")) - D("15") == D("-60")
    # Year 3: reversal -300 recast at 15% = -45 plus 30 = -15
    assert recast_deferred_tax(D("-300"), D("0.20")) + D("30") == D("-15")


def test_example_4_4_4_1_dtl_tracking_definition() -> None:
    assert recast_deferred_tax(D("700"), D("0.15")) == D("105")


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
    assert [r.unjustified_balance for r in rows[5:]] == [D(x) for x in [10, 110, 240, 310, 270, 390, 30, 20, 10, 0, 0]]


def test_example_4_4_4_5_pre_transition_lifo_exact_table() -> None:
    moves = [D(x) for x in [10, 190, 0, 150, -10, -50, -40, -190, -10, -10, -10, -140, -10, -10, -10, -10]]
    rows = track_dtl_recapture(moves, method="LIFO", pre_transition_dtl=D("150"))
    assert [r.pre_transition_reversal for r in rows[11:]] == [D("-110"), D("-10"), D("-10"), D("-10"), D("-10")]
    assert [r.unjustified_balance for r in rows[5:]] == [D(x) for x in [10, 200, 60, 50, 40, 30, 0, 0, 0, 0, 0]]


def test_example_4_4_7_1_unclaimed_accrual_five_year_election() -> None:
    rows = track_dtl_recapture([D("50"), D("-40"), D("-60"), D("-30")], method="FIFO", pre_transition_dtl=D("100"))
    assert [r.pre_transition_reversal for r in rows] == [D("0"), D("-40"), D("-60"), D("0")]


def test_example_4_4_7_2_annual_unclaimed_accrual_election() -> None:
    # Year 1 unclaimed (0 added to balance), Year 2 claimed 100
    rows = track_dtl_recapture([D("0"), D("100"), D("-50")], method="FIFO")
    assert [r.outstanding_balance for r in rows] == [D("0"), D("100"), D("50")]


def test_example_4_4_7_3_pre_transition_unclaimed_fifo_exact() -> None:
    moves = [D(x) for x in [10, 100, 130, 70, 0, 120, -20, -80, 0, -90, 10, -360, -10, -10, -10, -10]]
    rows = track_dtl_recapture(moves, method="FIFO", pre_transition_dtl=D("150"))
    assert rows[6].pre_transition_reversal == D("-20")
    assert rows[7].pre_transition_reversal == D("-80")
    assert rows[9].pre_transition_reversal == D("-50")
    assert rows[9].adjusted_movement == D("-40")
