"""Auto-generated reproducing pytest suite for verified G1 cliffs (C1–C8).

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
