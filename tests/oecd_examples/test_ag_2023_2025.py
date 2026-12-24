"""2023-2025 Administrative Guidance tests + 100% coverage audit of all 103 PDF examples.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from decimal import Decimal
import re
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from globe_engine import (  # noqa: E402
    EntityInput,
    EntityType,
    JurisdictionElectionState,
    JurisdictionRule,
    MNEGroupInput,
    evaluate_cbcr_safe_harbour,
    evaluate_group,
    sbie_rates,
)

D = Decimal
PDF_TEXT_PATH = Path("data/oecd_examples_text.txt")
TESTS_DIR = Path(__file__).resolve().parent


def test_ag_qrtc_vs_non_refundable_credit_asymmetry() -> None:
    # Identical cash value credit = 10M on 100M pre-credit profit and 20M current tax (20% rate), no SBIE
    g_qrtc = MNEGroupInput(
        "QRTC", 2024,
        entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), qrtc_mttc=D("10000000"), current_tax=D("20000000")),),
        jurisdictions={"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)},
    )
    g_nrc = MNEGroupInput(
        "NRC", 2024,
        entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100000000"), current_tax=D("20000000"), non_refundable_credit=D("10000000")),),
        jurisdictions={"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)},
    )
    r_qrtc = evaluate_group(g_qrtc)
    r_nrc = evaluate_group(g_nrc)
    # QRTC: ETR = 20 / 110 = 18.18% -> Top-up = 0
    assert r_qrtc.total_topup_tax == D("0")
    # Non-refundable: ETR = 10 / 100 = 10.00% -> Top-up = 5M
    assert r_nrc.total_topup_tax == D("5000000")
    # Marginal ETR preservation ratio: 1 / 0.15 = 6.6667x
    # Verify incremental credit delta on 15% base (with UTPR active so uncollected residual is charged):
    # +1 of NRC raises top-up by 1.00; +1 of QRTC raises top-up by 0.15 -> ratio 1.00 / 0.15 = 20/3
    jur_q = {"JA": JurisdictionRule("JA", has_qdmtt=True, qdmtt_safe_harbour=True)}
    base_q = evaluate_group(MNEGroupInput("B1", 2024, entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100"), qrtc_mttc=D("1"), current_tax=D("15")),), jurisdictions=jur_q))
    base_n = evaluate_group(MNEGroupInput("B2", 2024, entities=(EntityInput("A", "JA", EntityType.UPE, fanil=D("100"), current_tax=D("15"), non_refundable_credit=D("1")),), jurisdictions=jur_q))
    ratio = base_n.total_topup_tax / base_q.total_topup_tax
    assert abs(ratio - (D("1") / D("0.15"))) < D("1e-20")


def test_ag_cbcr_safe_harbour_and_once_out_always_out() -> None:
    # 2024: 15% passes; 2025: 15.5% fails (threshold 16%); 2026: prior_failed locks out even at 20%!
    assert evaluate_cbcr_safe_harbour(elected=True, prior_failed=False, fiscal_year=2024, cbcr_revenue=D("50e6"), cbcr_pbt=D("10e6"), cbcr_tax=D("1.5e6"), sbie_amount=D("0")) == (True, "CBCR_SIMPLIFIED_ETR")
    assert evaluate_cbcr_safe_harbour(elected=True, prior_failed=False, fiscal_year=2025, cbcr_revenue=D("50e6"), cbcr_pbt=D("10e6"), cbcr_tax=D("1.55e6"), sbie_amount=D("0")) == (False, "FAILED_ALL_TESTS")
    assert evaluate_cbcr_safe_harbour(elected=True, prior_failed=True, fiscal_year=2026, cbcr_revenue=D("50e6"), cbcr_pbt=D("10e6"), cbcr_tax=D("2.0e6"), sbie_amount=D("0")) == (False, "LOCKED_OUT_PRIOR_FAILURE")
    # Routine profits test
    assert evaluate_cbcr_safe_harbour(elected=True, prior_failed=False, fiscal_year=2025, cbcr_revenue=D("50e6"), cbcr_pbt=D("2e6"), cbcr_tax=D("0"), sbie_amount=D("2e6")) == (True, "CBCR_ROUTINE_PROFITS")


def test_ag_sbie_2024_to_2033_schedule() -> None:
    assert sbie_rates(2024) == (D("0.098"), D("0.078"))
    assert sbie_rates(2028) == (D("0.090"), D("0.070"))
    assert sbie_rates(2032) == (D("0.058"), D("0.054"))
    assert sbie_rates(2033) == (D("0.050"), D("0.050"))
    assert sbie_rates(2040) == (D("0.050"), D("0.050"))


def test_ag_utpr_safe_harbour_and_qdmtt_safe_harbour() -> None:
    grp = MNEGroupInput(
        "USH", 2025,
        entities=(
            EntityInput("U", "US_LIKE", EntityType.UPE, fanil=D("100"), current_tax=D("10"), employees=D("100"), tangible_assets=D("100")),
            EntityInput("S", "EU_LIKE", EntityType.CE, fanil=D("50"), current_tax=D("10"), employees=D("50"), tangible_assets=D("50")),
        ),
        jurisdictions={
            "US_LIKE": JurisdictionRule("US_LIKE", has_qdmtt=False, has_iir=False, has_utpr=False, statutory_cit_rate=D("0.21")),
            "EU_LIKE": JurisdictionRule("EU_LIKE", has_qdmtt=True, qdmtt_safe_harbour=True, has_iir=True, has_utpr=True, statutory_cit_rate=D("0.25")),
        },
        apply_utpr_safe_harbour=True,
    )
    res = evaluate_group(grp)
    assert res.total_utpr == D("0")


def test_all_official_pdf_examples_covered() -> None:
    """Meta-audit: every numbered Example heading in the May 2025 OECD PDF maps to a test."""
    if not PDF_TEXT_PATH.is_file():
        import pytest
        pytest.skip("OECD PDF extract omitted from public repo; download May 2025 OECD Illustrative Examples to run this meta-audit locally.")
    raw_text = PDF_TEXT_PATH.read_text(encoding="utf-8")
    # Collect normalized example IDs from PDF lines starting with "Example <chapter>..."
    pdf_ids: set[str] = set()
    for line in raw_text.splitlines():
        m = re.match(r"^\s*Example\s+(\d+\.\d+(?:\.\d+)?(?:\([a-z]\))?)\s*[-–]\s*(\d+)", line)
        if m:
            art, num = m.group(1), m.group(2)
            # Exclude prose cross-reference "Example 10.1 – 1, Invest Co is not deemed..."
            if "Invest Co is not deemed" in line:
                continue
            pdf_ids.add(f"{art}-{num}")

    # Sanity: official May 2025 PDF contains ~103 distinct numbered examples
    assert len(pdf_ids) >= 100, f"Parsed too few PDF examples: {len(pdf_ids)}"

    # Gather all test file source text in oecd_examples/
    all_tests = "\n".join(p.read_text(encoding="utf-8") for p in TESTS_DIR.glob("test_ch*.py"))

    missing: list[str] = []
    for eid in sorted(pdf_ids):
        # Convert e.g. "3.2.1(b)-1" -> "3_2_1_b_1" or check range coverage for 4.3.2-7..15 & 9.1.3-4..7
        norm = re.sub(r"[().\-]", "_", eid)
        norm = re.sub(r"_+", "_", norm)
        if f"test_example_{norm}" in all_tests:
            continue
        if eid.startswith("4.3.2-") and int(eid.split("-")[1]) in range(7, 16) and "test_example_4_3_2_7_to_15" in all_tests:
            continue
        if eid.startswith("9.1.3-") and int(eid.split("-")[1]) in range(4, 8) and "test_example_9_1_3_4_to_7" in all_tests:
            continue
        missing.append(eid)

    assert missing == [], f"Uncovered official OECD PDF examples ({len(missing)}): {missing}"
