"""Official OECD GloBE Illustrative Examples (May 2025 PDF) — Chapter 5 (6 examples).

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
    allocate_flow_through_entity,
    compute_3yr_average_annualized,
    compute_lease_carrying_value,
    evaluate_de_minimis,
    evaluate_group,
)

D = Decimal


def test_example_5_2_1_1_excess_neg_tax_positive_year() -> None:
    # Year 1: GI 200, negative tax -15 -> removed, ACT=0, ETR=0%, Top-up=30, CF=15
    # Year 2: GI 100, reversing DTA 15, minus CF 15 -> ACT=0, ETR=0%, Top-up=15
    grp_y1 = MNEGroupInput("G", 2024, entities=(EntityInput("X", "JX", fanil=D("200"), dt_adj_recast=D("-15")),))
    y1 = evaluate_group(grp_y1).jurisdiction_results[("JX", "STANDARD")]
    assert (y1.adj_covered_tax, y1.etr, y1.jurisdictional_topup_tax, y1.excess_neg_tax_cf_out) == (D("0"), D("0"), D("30"), D("15"))
    grp_y2 = MNEGroupInput(
        "G", 2024,
        entities=(EntityInput("X", "JX", fanil=D("100"), current_tax=D("15")),),
        elections={"JX": JurisdictionElectionState(excess_neg_tax_cf_in=y1.excess_neg_tax_cf_out)},
    )
    jr = evaluate_group(grp_y2).jurisdiction_results[("JX", "STANDARD")]
    assert jr.adj_covered_tax == D("0")
    assert jr.etr == D("0")
    assert jr.jurisdictional_topup_tax == D("15")


def test_example_5_3_4_1_operating_lease_carrying_value() -> None:
    # Lessee B Co right-of-use asset
    assert compute_lease_carrying_value(D("272325"), D("181500")) == D("226912.5")
    assert compute_lease_carrying_value(D("181500"), D("90775")) == D("136137.5")
    assert compute_lease_carrying_value(D("90775"), D("0")) == D("45387.5")
    # Lessor A Co operating lease asset minus average remaining undiscounted lease payments
    assert compute_lease_carrying_value(D("1200000"), D("1120000"), lessor_remaining_lease_payments_avg=D("250000")) == D("910000")
    assert compute_lease_carrying_value(D("1120000"), D("1040000"), lessor_remaining_lease_payments_avg=D("150000")) == D("930000")
    assert compute_lease_carrying_value(D("1040000"), D("960000"), lessor_remaining_lease_payments_avg=D("50000")) == D("950000")


def test_example_5_3_4_2_cross_border_lease_excluded() -> None:
    # A Co is in Jurisdiction Y but the machine is used in X, so the values of Example 5.3.4-1 give A Co nothing
    for begin, end, lease in [("1200000", "1120000", "250000"), ("1120000", "1040000", "150000"), ("1040000", "960000", "50000")]:
        assert compute_lease_carrying_value(
            D(begin), D(end), lessor_remaining_lease_payments_avg=D(lease), asset_in_owner_jurisdiction=False
        ) == D("0")


def test_example_5_3_4_3_intragroup_same_jur_lease() -> None:
    assert compute_lease_carrying_value(D("1200000"), D("1120000")) == D("1160000")
    assert compute_lease_carrying_value(D("1120000"), D("1040000")) == D("1080000")
    assert compute_lease_carrying_value(D("1040000"), D("960000")) == D("1000000")


def test_example_5_3_7_a_1_flow_through_sbie_allocation() -> None:
    # B Co 1 is owned 50% by A Co (through the PE), 45% by B Co 2 and 5% by non-Group Entities
    for amount, pe, b2, rest in [("1000", "500", "450", "50"), ("200", "100", "90", "10"), ("400", "200", "180", "20")]:
        assert allocate_flow_through_entity(D(amount), pe_share=D("0.50"), owner_shares={"B2": D("0.45")}) == (
            D(pe), {"B2": D(b2)}, D(rest),
        )


def test_example_5_5_2_1_de_minimis_short_year_annualized() -> None:
    avg_rev = compute_3yr_average_annualized([(D("1000000"), 6), (D("1000000"), 12), (D("3000000"), 12)])
    avg_inc = compute_3yr_average_annualized([(D("50000"), 6), (D("100000"), 12), (D("-200000"), 12)])
    assert avg_rev == D("2000000")
    assert avg_inc == D("0")
    assert evaluate_de_minimis(avg_rev, avg_inc, elected=True) is True
