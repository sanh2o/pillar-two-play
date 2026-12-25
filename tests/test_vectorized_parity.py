"""Parity and throughput tests: Numba vectorized GloBE kernel vs exact Decimal engine.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from decimal import Decimal
import sys
import time
from pathlib import Path

import numpy as np
import pytest

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from globe_engine import (  # noqa: E402
    EntityInput,
    EntityType,
    JurisdictionElectionState,
    JurisdictionRule,
    MNEGroupInput,
    evaluate_batch,
    evaluate_group,
)


def _rel_err(a: float, b: Decimal) -> float:
    bf = float(b)
    return abs(a - bf) / max(1.0, abs(bf))


@pytest.mark.parametrize("losses", [False, True], ids=["profits", "losses_and_negative_tax"])
def test_vectorized_decimal_parity_randomized(losses: bool) -> None:
    rng = np.random.default_rng(20261224)
    n_mne = 40
    n_jur = 8
    jur_codes = [f"J{j}" for j in range(n_jur)]

    jur_has_qdmtt = np.array([0, 1, 1, 0, 0, 1, 0, 0], dtype=np.uint8)
    jur_qdmtt_sh = np.array([0, 1, 0, 0, 0, 0, 0, 0], dtype=np.uint8)
    jur_has_iir = np.array([1, 0, 0, 1, 0, 0, 1, 0], dtype=np.uint8)
    jur_has_utpr = np.array([1, 0, 1, 1, 0, 1, 0, 1], dtype=np.uint8)
    jur_stat_cit = np.array([0.22, 0.12, 0.08, 0.25, 0.00, 0.15, 0.18, 0.21], dtype=np.float64)

    fanil = rng.uniform(5e5, 8e7, size=(n_mne, n_jur)).round(2)
    globe_adj = rng.uniform(-2e6, 2e6, size=(n_mne, n_jur)).round(2)
    qrtc_mttc = rng.choice([0.0, 1e6, 4e6], size=(n_mne, n_jur)).astype(np.float64)
    current_tax = (fanil * rng.uniform(0.0, 0.28, size=(n_mne, n_jur))).round(2)
    if losses:
        fanil = np.where(rng.random(fanil.shape) < 0.5, -fanil, fanil)
        current_tax = np.where(rng.random(fanil.shape) < 0.5, -current_tax, current_tax)
    elect_cf = rng.integers(0, 2, size=(n_mne, n_jur), dtype=np.uint8) if losses else np.zeros((n_mne, n_jur), dtype=np.uint8)
    non_ref_credit = rng.choice([0.0, 5e5, 2e6], size=(n_mne, n_jur)).astype(np.float64)
    dt_adj = rng.uniform(-5e5, 5e5, size=(n_mne, n_jur)).round(2)
    dtl_rec = rng.choice([0.0, 1e5], size=(n_mne, n_jur)).astype(np.float64)
    payroll = rng.uniform(1e5, 2e7, size=(n_mne, n_jur)).round(2)
    tangible = rng.uniform(2e5, 4e7, size=(n_mne, n_jur)).round(2)
    employees = rng.uniform(10.0, 500.0, size=(n_mne, n_jur)).round(1)
    avg3_rev = rng.choice([4e6, 12e6, 5e7], size=(n_mne, n_jur)).astype(np.float64)
    avg3_inc = rng.choice([4e5, 2e6, 2e7], size=(n_mne, n_jur)).astype(np.float64)
    cbcr_rev = avg3_rev.copy()
    cbcr_pbt = fanil.copy()
    cbcr_tax = current_tax.copy()
    cbcr_prior_failed = rng.integers(0, 2, size=(n_mne, n_jur), dtype=np.uint8)
    de_minimis_elected = rng.integers(0, 2, size=(n_mne, n_jur), dtype=np.uint8)
    cbcr_sh_elected = rng.integers(0, 2, size=(n_mne, n_jur), dtype=np.uint8)
    upe_share = rng.choice([0.6, 0.85, 1.0], size=(n_mne, n_jur)).astype(np.float64)
    upe_jur_idx = rng.choice([0, 3, 4, 6], size=(n_mne,)).astype(np.int64)

    for fy in (2024, 2025, 2026, 2033):
        out = evaluate_batch(
            fanil=fanil,
            globe_adj=globe_adj,
            qrtc_mttc=qrtc_mttc,
            current_tax=current_tax,
            non_ref_credit=non_ref_credit,
            dt_adj_recast=dt_adj,
            dtl_recapture=dtl_rec,
            payroll=payroll,
            tangible_assets=tangible,
            employees=employees,
            avg3_rev=avg3_rev,
            avg3_inc=avg3_inc,
            cbcr_rev=cbcr_rev,
            cbcr_pbt=cbcr_pbt,
            cbcr_tax=cbcr_tax,
            cbcr_prior_failed=cbcr_prior_failed,
            de_minimis_elected=de_minimis_elected,
            cbcr_sh_elected=cbcr_sh_elected,
            upe_ownership_share=upe_share,
            jur_has_qdmtt=jur_has_qdmtt,
            jur_qdmtt_sh=jur_qdmtt_sh,
            jur_has_iir=jur_has_iir,
            jur_has_utpr=jur_has_utpr,
            upe_jur_idx=upe_jur_idx,
            jur_stat_cit=jur_stat_cit,
            fiscal_year=fy,
            apply_utpr_safe_harbour=True,
            elect_neg_tax_cf=elect_cf,
        )

        jur_rules = {
            jur_codes[j]: JurisdictionRule(
                code=jur_codes[j],
                has_qdmtt=bool(jur_has_qdmtt[j]),
                qdmtt_safe_harbour=bool(jur_qdmtt_sh[j]),
                has_iir=bool(jur_has_iir[j]),
                has_utpr=bool(jur_has_utpr[j]),
                statutory_cit_rate=Decimal(str(jur_stat_cit[j])),
            )
            for j in range(n_jur)
        }

        max_rel = 0.0
        for i in range(n_mne):
            ents = []
            elecs = {}
            u_idx = int(upe_jur_idx[i])
            for j in range(n_jur):
                ents.append(
                    EntityInput(
                        entity_id=f"E{i}_{j}",
                        jurisdiction=jur_codes[j],
                        entity_type=EntityType.UPE if j == u_idx else EntityType.CE,
                        fanil=Decimal(str(fanil[i, j])),
                        other_globe_adj=Decimal(str(globe_adj[i, j])),
                        qrtc_mttc=Decimal(str(qrtc_mttc[i, j])),
                        current_tax=Decimal(str(current_tax[i, j])),
                        non_refundable_credit=Decimal(str(non_ref_credit[i, j])),
                        dt_adj_recast=Decimal(str(dt_adj[i, j])),
                        dtl_recapture_adj=Decimal(str(dtl_rec[i, j])),
                        payroll=Decimal(str(payroll[i, j])),
                        tangible_assets=Decimal(str(tangible[i, j])),
                        employees=Decimal(str(employees[i, j])),
                        upe_ownership_share=Decimal(str(upe_share[i, j])),
                    )
                )
                elecs[jur_codes[j]] = JurisdictionElectionState(
                    avg3_revenue=Decimal(str(avg3_rev[i, j])),
                    avg3_income=Decimal(str(avg3_inc[i, j])),
                    de_minimis_elected=bool(de_minimis_elected[i, j]),
                    cbcr_sh_elected=bool(cbcr_sh_elected[i, j]),
                    cbcr_revenue=Decimal(str(cbcr_rev[i, j])),
                    cbcr_pbt=Decimal(str(cbcr_pbt[i, j])),
                    cbcr_tax=Decimal(str(cbcr_tax[i, j])),
                    cbcr_prior_failed=bool(cbcr_prior_failed[i, j]),
                    elect_excess_neg_tax_cf=bool(elect_cf[i, j]),
                )

            grp = MNEGroupInput(
                group_id=f"G{i}",
                fiscal_year=fy,
                entities=tuple(ents),
                jurisdictions=jur_rules,
                elections=elecs,
                apply_utpr_safe_harbour=True,
            )
            dec = evaluate_group(grp)

            max_rel = max(
                max_rel,
                _rel_err(float(out["qdmtt"][i].sum()), dec.total_qdmtt),
                _rel_err(float(out["iir_topup"][i].sum()), dec.total_iir),
                _rel_err(float(out["utpr_topup"][i].sum()), dec.total_utpr),
                _rel_err(float(out["total_tax"][i].sum()), dec.total_globe_tax),
            )
            for j in range(n_jur):
                jr = dec.jurisdiction_results[(jur_codes[j], "STANDARD")]
                max_rel = max(
                    max_rel,
                    _rel_err(float(out["globe_income"][i, j]), jr.net_globe_income),
                    _rel_err(float(out["adj_covered_tax"][i, j]), jr.adj_covered_tax),
                    _rel_err(float(out["sbie"][i, j]), jr.sbie),
                    _rel_err(float(out["excess_profit"][i, j]), jr.excess_profit),
                    _rel_err(float(out["neg_tax_cf_out"][i, j]), jr.excess_neg_tax_cf_out),
                )
        assert max_rel < 1e-9, f"FY {fy}: max relative error {max_rel:.3e} >= 1e-9"


def test_vectorized_throughput_50k_x_50_smoke() -> None:
    rng = np.random.default_rng(7)
    n, j = 5_000, 50  # Fast CI check; standalone benchmark runs 50k x 50 under Priority 1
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
    # Warmup JIT
    evaluate_batch(**kwargs)
    t0 = time.perf_counter()
    res = evaluate_batch(**kwargs)
    dt = time.perf_counter() - t0
    assert res["total_tax"].shape == (n, j)
    assert np.isfinite(res["total_tax"]).all()
    assert dt < 5.0


def _both_engines(income: float, tax: float, *, upe_iir: bool) -> dict[str, tuple[float, float]]:
    """A parent (J0) with a 60% held subsidiary (J1); J2 applies the UTPR. Returns (exact, fast) top-ups."""
    z, u8 = np.zeros((1, 3)), np.zeros((1, 3), dtype=np.uint8)
    share = np.array([[1.0, 0.6, 1.0]])
    fast = evaluate_batch(
        fanil=np.array([[0.0, income, 0.0]]), current_tax=np.array([[0.0, tax, 0.0]]), employees=np.array([[0.0, 0.0, 10.0]]),
        globe_adj=z, qrtc_mttc=z, non_ref_credit=z, dt_adj_recast=z, dtl_recapture=z, payroll=z, tangible_assets=z,
        avg3_rev=z, avg3_inc=z, cbcr_rev=z, cbcr_pbt=z, cbcr_tax=z,
        cbcr_prior_failed=u8, de_minimis_elected=u8, cbcr_sh_elected=u8, upe_ownership_share=share,
        jur_has_qdmtt=np.zeros(3), jur_qdmtt_sh=np.zeros(3), jur_has_iir=np.array([upe_iir, 0, 0]), jur_has_utpr=np.array([0, 0, 1]),
        upe_jur_idx=np.array([0]), jur_stat_cit=np.full(3, 0.2), fiscal_year=2024,
    )
    exact = evaluate_group(MNEGroupInput(
        "G", 2024,
        entities=(
            EntityInput("P", "J0", EntityType.UPE),
            EntityInput("S", "J1", fanil=Decimal(income), current_tax=Decimal(tax), upe_ownership_share=Decimal("0.6")),
            EntityInput("U", "J2", employees=Decimal(10)),
        ),
        jurisdictions={"J0": JurisdictionRule("J0", has_iir=upe_iir), "J1": JurisdictionRule("J1"), "J2": JurisdictionRule("J2", has_utpr=True)},
    ))
    return {
        "iir": (float(exact.total_iir), float(fast["iir_topup"].sum())),
        "utpr": (float(exact.total_utpr), float(fast["utpr_topup"].sum())),
    }


def test_no_utpr_for_minority_share_when_parent_applies_iir() -> None:
    """Art. 2.5.2: the other owners' 40% is charged to nobody. Without an IIR the UTPR takes the full amount."""
    assert _both_engines(1000.0, 0.0, upe_iir=True) == {"iir": (90.0, 90.0), "utpr": (0.0, 0.0)}
    assert _both_engines(1000.0, 0.0, upe_iir=False) == {"iir": (0.0, 0.0), "utpr": (150.0, 150.0)}


def test_negative_tax_with_exactly_zero_income_is_charged() -> None:
    """Art. 4.1.5 covers every year without Net GloBE Income, so also an income of exactly zero."""
    assert _both_engines(0.0, -50.0, upe_iir=False) == {"iir": (0.0, 0.0), "utpr": (50.0, 50.0)}
