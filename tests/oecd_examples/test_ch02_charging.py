"""Official OECD GloBE Illustrative Examples (May 2025 PDF) — Chapter 2 (13 examples).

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
    EntityType,
    JurisdictionRule,
    OwnershipEdge,
    allocate_iir_dag,
    compute_utpr_cash_tax_schedule,
    compute_utpr_percentages,
    detect_popes,
)

D = Decimal


def test_example_2_1_3_1_top_down_ipe_50_50() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B1", "CB", EntityType.IPE),
        EntityInput("B2", "CB", EntityType.IPE),
        EntityInput("C", "CC", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B1", D("1.0"), controlling=True),
        OwnershipEdge("A", "B2", D("1.0"), controlling=True),
        OwnershipEdge("B1", "C", D("0.5")),
        OwnershipEdge("B2", "C", D("0.5")),
    )
    jurs = {
        "CA": JurisdictionRule("CA", has_iir=False),
        "CB": JurisdictionRule("CB", has_iir=True),
        "CC": JurisdictionRule("CC", has_iir=False),
    }
    iir, rem = allocate_iir_dag("C", D("100"), ents, edges, jurs)
    assert iir == {"B1": D("50"), "B2": D("50")}
    assert rem == D("0")


def test_example_2_1_3_2_top_down_non_controlling_ipe_offset() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B1", "CB", EntityType.IPE),
        EntityInput("B2", "CB", EntityType.IPE),
        EntityInput("C", "CC", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B1", D("1.0"), controlling=True),
        OwnershipEdge("A", "B2", D("0.8"), controlling=True),
        OwnershipEdge("B1", "B2", D("0.2"), controlling=False),
        OwnershipEdge("B1", "C", D("0.1")),
        OwnershipEdge("B2", "C", D("0.9")),
    )
    jurs = {
        "CA": JurisdictionRule("CA", has_iir=False),
        "CB": JurisdictionRule("CB", has_iir=True),
        "CC": JurisdictionRule("CC", has_iir=False),
    }
    # B2 brings 90% into charge; B1 tentative 28% (10% + 20%*90%), offset 18% -> final 10%
    iir, rem = allocate_iir_dag("C", D("100"), ents, edges, jurs)
    assert iir["B2"] == D("90")
    assert iir["B1"] == D("10")
    assert rem == D("0")


def test_example_2_1_5_1_pope_wholly_owned_chain() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B", "CB", EntityType.POPE),
        EntityInput("C", "CC", EntityType.POPE),
        EntityInput("D", "CD", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B", D("0.6"), controlling=True),
        OwnershipEdge("B", "C", D("1.0"), controlling=True),
        OwnershipEdge("C", "D", D("1.0"), controlling=True),
    )
    jurs = {
        "CA": JurisdictionRule("CA", has_iir=True),
        "CB": JurisdictionRule("CB", has_iir=True),
        "CC": JurisdictionRule("CC", has_iir=True),
        "CD": JurisdictionRule("CD", has_iir=False),
    }
    assert detect_popes(ents, edges) == {"B", "C"}
    iir, rem = allocate_iir_dag("D", D("100"), ents, edges, jurs)
    assert iir == {"B": D("100"), "A": D("0")}
    assert rem == D("0")


def test_example_2_1_5_2_two_popes_90_percent() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B", "CB", EntityType.POPE),
        EntityInput("C", "CC", EntityType.POPE),
        EntityInput("D", "CD", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B", D("0.6"), controlling=True),
        OwnershipEdge("B", "C", D("0.9"), controlling=True),
        OwnershipEdge("C", "D", D("1.0"), controlling=True),
    )
    jurs = {
        "CA": JurisdictionRule("CA", has_iir=True),
        "CB": JurisdictionRule("CB", has_iir=True),
        "CC": JurisdictionRule("CC", has_iir=True),
        "CD": JurisdictionRule("CD", has_iir=False),
    }
    assert detect_popes(ents, edges) == {"B", "C"}
    iir, rem = allocate_iir_dag("D", D("100"), ents, edges, jurs)
    assert iir == {"C": D("100"), "B": D("0"), "A": D("0")}
    assert rem == D("0")


def test_example_2_2_3_1_inclusion_ratio_and_offset() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B", "CB", EntityType.POPE),
        EntityInput("C", "CC", EntityType.CE),
        EntityInput("D", "CD", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B", D("0.7"), controlling=True),
        OwnershipEdge("B", "C", D("0.2")),
        OwnershipEdge("A", "C", D("0.7"), controlling=True),
        OwnershipEdge("A", "D", D("1.0"), controlling=True),
    )
    jurs = {
        "CA": JurisdictionRule("CA", has_iir=True),
        "CB": JurisdictionRule("CB", has_iir=True),
        "CC": JurisdictionRule("CC", has_iir=True),
        "CD": JurisdictionRule("CD", has_iir=False),
    }
    iir_c, rem_c = allocate_iir_dag("C", D("1000"), ents, edges, jurs)
    assert iir_c == {"B": D("200"), "A": D("700")}
    # The 100 of the non-Group owners is charged to nobody: the UPE applies the IIR, so Art. 2.5.2 leaves no UTPR
    assert rem_c == D("0")
    iir_d, rem_d = allocate_iir_dag("D", D("500"), ents, edges, jurs)
    assert iir_d == {"A": D("500")}
    assert rem_d == D("0")


def test_example_2_2_4_1_reverse_hybrid_inclusion_ratio() -> None:
    # The Parent owns 60%. Art. 3.5.3 removes the other 40% of the income, so its Inclusion Ratio is 60 / 60 = 100%
    ents = (
        EntityInput("P", "CA", EntityType.UPE),
        EntityInput("RH", "CB", EntityType.REVERSE_HYBRID, third_party_share=D("0.4")),
    )
    edges = (OwnershipEdge("P", "RH", D("0.6"), controlling=True),)
    jurs = {"CA": JurisdictionRule("CA", has_iir=True), "CB": JurisdictionRule("CB", has_iir=False)}
    iir, rem = allocate_iir_dag("RH", D("100"), ents, edges, jurs)
    assert iir == {"P": D("100")}
    assert rem == D("0")


def test_example_2_3_2_1_iir_offset_pope() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B", "CB", EntityType.POPE),
        EntityInput("C", "CC", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B", D("0.6"), controlling=True),
        OwnershipEdge("B", "C", D("1.0"), controlling=True),
    )
    jurs = {c: JurisdictionRule(c, has_iir=True) for c in ("CA", "CB", "CC")}
    iir, rem = allocate_iir_dag("C", D("10"), ents, edges, jurs)
    assert iir == {"B": D("10"), "A": D("0")}
    assert rem == D("0")


def test_example_2_3_2_2_direct_and_indirect_pope_offset() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B", "CB", EntityType.POPE),
        EntityInput("C", "CC", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B", D("0.6"), controlling=True),
        OwnershipEdge("A", "C", D("0.5"), controlling=True),
        OwnershipEdge("B", "C", D("0.5")),
    )
    jurs = {c: JurisdictionRule(c, has_iir=True) for c in ("CA", "CB", "CC")}
    # B: 50% -> 5; A tentative: 80% -> 8, offset 60%*5 = 3 -> A final 5
    iir, rem = allocate_iir_dag("C", D("10"), ents, edges, jurs)
    assert iir == {"B": D("5"), "A": D("5")}
    assert rem == D("0")


def test_example_2_3_2_3_two_ipes_offset() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B", "CB", EntityType.IPE),
        EntityInput("C", "CC", EntityType.IPE),
        EntityInput("D", "CD", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B", D("1.0"), controlling=True),
        OwnershipEdge("A", "C", D("0.6"), controlling=True),
        OwnershipEdge("B", "C", D("0.4"), controlling=False),
        OwnershipEdge("C", "D", D("1.0"), controlling=True),
    )
    jurs = {
        "CA": JurisdictionRule("CA", has_iir=False),
        "CB": JurisdictionRule("CB", has_iir=True),
        "CC": JurisdictionRule("CC", has_iir=True),
        "CD": JurisdictionRule("CD", has_iir=False),
    }
    iir, rem = allocate_iir_dag("D", D("10"), ents, edges, jurs)
    assert iir == {"C": D("10"), "B": D("0")}
    assert rem == D("0")


def test_example_2_4_1_1_utpr_with_loss_carryforward() -> None:
    rows = compute_utpr_cash_tax_schedule(
        [D("200"), D("200")], [D("300"), D("100")], D("60"), D("0.20"), allow_loss_carryforward=True
    )
    assert rows[0]["additional_cash_tax"] == D("40")
    assert rows[1]["additional_cash_tax"] == D("20")
    assert rows[1]["utpr_denial"] == D("0")
    assert rows[0]["utpr_denial"] == D("300")
    assert [(r["tax_before"], r["tax_after"]) for r in rows] == [(D("0"), D("40")), (D("0"), D("20"))]


def test_example_2_4_2_1_utpr_without_loss_carryforward() -> None:
    rows = compute_utpr_cash_tax_schedule(
        [D("200"), D("200")], [D("300"), D("100")], D("60"), D("0.20"), allow_loss_carryforward=False
    )
    assert rows[0]["additional_cash_tax"] == D("40")
    assert rows[0]["utpr_denial"] == D("300")
    assert rows[1]["additional_cash_tax"] == D("20")
    assert rows[1]["utpr_denial"] == D("100")
    assert [(r["tax_before"], r["tax_after"]) for r in rows] == [(D("0"), D("40")), (D("20"), D("40"))]


def test_example_2_5_3_1_utpr_residual_amount() -> None:
    ents = (
        EntityInput("A", "CA", EntityType.UPE),
        EntityInput("B", "CB", EntityType.IPE),
        EntityInput("C", "CC", EntityType.CE),
        EntityInput("D", "CD", EntityType.CE),
    )
    edges = (
        OwnershipEdge("A", "B", D("1.0"), controlling=True),
        OwnershipEdge("A", "C", D("0.55"), controlling=True),
        OwnershipEdge("B", "C", D("0.40")),
        OwnershipEdge("A", "D", D("1.0"), controlling=True),
    )
    jurs = {
        "CA": JurisdictionRule("CA", has_iir=False, has_utpr=False),
        "CB": JurisdictionRule("CB", has_iir=True, has_utpr=True),
        "CC": JurisdictionRule("CC", has_iir=False, has_utpr=False),
        "CD": JurisdictionRule("CD", has_iir=True, has_utpr=True),
    }
    iir, rem = allocate_iir_dag("C", D("100"), ents, edges, jurs)
    assert iir == {"B": D("40")}
    assert rem == D("60")


def test_example_2_6_4_1_utpr_all_zero_reset() -> None:
    factors = {"B": (D("50"), D("50")), "D": (D("50"), D("50"))}
    y1 = compute_utpr_percentages(factors, {"B": False, "D": False})
    assert y1 == {"B": D("0.5"), "D": D("0.5")}
    y2 = compute_utpr_percentages(factors, {"B": True, "D": False})
    assert y2 == {"B": D("0"), "D": D("1")}
    # Both uncollected -> Art. 2.6.4 restores 50%/50%
    y3 = compute_utpr_percentages(factors, {"B": True, "D": True})
    assert y3 == {"B": D("0.5"), "D": D("0.5")}
    y4 = compute_utpr_percentages(factors, {"B": False, "D": False})
    assert y4 == {"B": D("0.5"), "D": D("0.5")}


def test_art_2_5_2_no_utpr_when_a_lower_parent_holds_the_upe_interest() -> None:
    """Commentary to Art. 2.5.2, para. 74: the UPE's whole interest runs through an IIR parent, so no UTPR."""
    ents = (EntityInput("A", "CA", EntityType.UPE), EntityInput("B", "CB", EntityType.IPE), EntityInput("C", "CC"))
    edges = (OwnershipEdge("A", "B", D("1"), controlling=True), OwnershipEdge("B", "C", D("0.9"), controlling=True))
    jurs = {"CA": JurisdictionRule("CA"), "CB": JurisdictionRule("CB", has_iir=True), "CC": JurisdictionRule("CC")}
    assert allocate_iir_dag("C", D("100"), ents, edges, jurs) == ({"B": D("90")}, D("0"))
