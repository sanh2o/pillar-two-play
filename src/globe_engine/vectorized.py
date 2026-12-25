"""Fast Numba-parallel vectorized float64 GloBE kernel for Gate G2/G3 simulations.

Matches decimal_engine.evaluate_group within < 1e-9 relative error across
QRTC/MTTC, Non-Refundable Credits, SBIE 2023-2033+, De Minimis, Transitional
CbCR Safe Harbour ('once out, always out'), QDMTT + Safe Harbour, IIR, UTPR, the loss-year
additional top-up (Art. 4.1.5), and the Excess Negative Tax Expense procedure (Art. 5.2.1, Feb 2023 AG).

Not covered here, only in decimal_engine: carry-forwards from earlier years, the GloBE Loss Election (Art. 4.5),
prior-year additional top-up, the EUR 750M scope test, subgroups, and ownership chains (POPE/IPE).

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

import numpy as np
from numba import njit, prange

from .constants import sbie_rates


@njit(cache=False)
def _cbcr_etr_threshold_f64(fiscal_year: int) -> float:
    if fiscal_year == 2023 or fiscal_year == 2024:
        return 0.15
    if fiscal_year == 2025:
        return 0.16
    if fiscal_year == 2026:
        return 0.17
    return -1.0


@njit(parallel=True, cache=False)
def evaluate_batch_kernel(
    fanil: np.ndarray,                 # (N, J)
    globe_adj: np.ndarray,             # (N, J)
    qrtc_mttc: np.ndarray,             # (N, J)
    current_tax: np.ndarray,           # (N, J)
    non_ref_credit: np.ndarray,        # (N, J)
    dt_adj_recast: np.ndarray,         # (N, J)
    dtl_recapture: np.ndarray,         # (N, J)
    payroll: np.ndarray,               # (N, J)
    tangible_assets: np.ndarray,       # (N, J)
    employees: np.ndarray,             # (N, J)
    avg3_rev: np.ndarray,              # (N, J)
    avg3_inc: np.ndarray,              # (N, J)
    cbcr_rev: np.ndarray,              # (N, J)
    cbcr_pbt: np.ndarray,              # (N, J)
    cbcr_tax: np.ndarray,              # (N, J)
    cbcr_prior_failed: np.ndarray,     # (N, J) uint8/bool
    de_minimis_elected: np.ndarray,    # (N, J) uint8/bool
    cbcr_sh_elected: np.ndarray,       # (N, J) uint8/bool
    upe_ownership_share: np.ndarray,   # (N, J)
    elect_neg_tax_cf: np.ndarray,      # (N, J) uint8/bool: Art. 4.1.5 election to carry forward instead of paying
    jur_has_qdmtt: np.ndarray,         # (J,) uint8/bool
    jur_qdmtt_sh: np.ndarray,          # (J,) uint8/bool
    jur_has_iir: np.ndarray,           # (J,) uint8/bool
    jur_has_utpr: np.ndarray,          # (J,) uint8/bool
    upe_jur_idx: np.ndarray,           # (N,) int64
    jur_stat_cit: np.ndarray,          # (J,) float64
    fiscal_year: int,
    payroll_rate: float,
    tangible_rate: float,
    apply_utpr_safe_harbour: bool,
) -> tuple[
    np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray,
    np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray,
]:
    n_mne, n_jur = fanil.shape
    globe_income = np.empty((n_mne, n_jur), dtype=np.float64)
    adj_covered_tax = np.empty((n_mne, n_jur), dtype=np.float64)
    etr = np.empty((n_mne, n_jur), dtype=np.float64)
    sbie = np.empty((n_mne, n_jur), dtype=np.float64)
    excess_profit = np.empty((n_mne, n_jur), dtype=np.float64)
    cbcr_sh_applied = np.zeros((n_mne, n_jur), dtype=np.uint8)
    de_minimis_applied = np.zeros((n_mne, n_jur), dtype=np.uint8)
    qdmtt = np.zeros((n_mne, n_jur), dtype=np.float64)
    iir_topup = np.zeros((n_mne, n_jur), dtype=np.float64)
    utpr_topup = np.zeros((n_mne, n_jur), dtype=np.float64)
    total_tax = np.empty((n_mne, n_jur), dtype=np.float64)
    neg_tax_cf_out = np.zeros((n_mne, n_jur), dtype=np.float64)

    etr_thresh = _cbcr_etr_threshold_f64(fiscal_year)
    utpr_sh_yr = apply_utpr_safe_harbour and (2024 <= fiscal_year <= 2026)

    for i in prange(n_mne):
        u_idx = upe_jur_idx[i]
        upe_has_iir = jur_has_iir[u_idx] != 0
        utpr_sh_active = utpr_sh_yr and (jur_stat_cit[u_idx] >= 0.20)

        tot_emp = 0.0
        tot_tan = 0.0
        for j in range(n_jur):
            if jur_has_utpr[j] != 0:
                if employees[i, j] > 0.0:
                    tot_emp += employees[i, j]
                if tangible_assets[i, j] > 0.0:
                    tot_tan += tangible_assets[i, j]

        residual_pool = 0.0
        for j in range(n_jur):
            gi = fanil[i, j] + globe_adj[i, j] + qrtc_mttc[i, j]
            ct = current_tax[i, j] - non_ref_credit[i, j] + dt_adj_recast[i, j] - dtl_recapture[i, j]
            globe_income[i, j] = gi
            total_tax[i, j] = ct  # what is really owed; the adjusted figure below only drives the top-up

            pr_base = payroll[i, j] if payroll[i, j] > 0.0 else 0.0
            ta_base = tangible_assets[i, j] if tangible_assets[i, j] > 0.0 else 0.0
            sb = pr_base * payroll_rate + ta_base * tangible_rate
            sbie[i, j] = sb

            dm_ok = (
                de_minimis_elected[i, j] != 0
                and avg3_rev[i, j] < 10_000_000.0
                and avg3_inc[i, j] < 1_000_000.0
            )
            if dm_ok:
                de_minimis_applied[i, j] = 1

            cb_ok = False
            if cbcr_sh_elected[i, j] != 0 and cbcr_prior_failed[i, j] == 0 and etr_thresh > 0.0:
                if cbcr_rev[i, j] < 10_000_000.0 and cbcr_pbt[i, j] < 1_000_000.0:
                    cb_ok = True
                elif cbcr_pbt[i, j] > 0.0 and (cbcr_tax[i, j] / cbcr_pbt[i, j]) >= etr_thresh:
                    cb_ok = True
                elif cbcr_pbt[i, j] <= sb:
                    cb_ok = True
            if cb_ok:
                cbcr_sh_applied[i, j] = 1

            jur_tu = 0.0
            if not (dm_ok or cb_ok):
                if gi > 0.0 and ct < 0.0:  # Art. 5.2.1 & Feb 2023 AG: mandatory carry-forward of negative tax
                    neg_tax_cf_out[i, j] = -ct
                    ct = 0.0
                elif gi < 0.0 and ct < 0.15 * gi:  # Art. 4.1.5: tax below the expected amount in a loss year
                    if elect_neg_tax_cf[i, j] != 0:
                        neg_tax_cf_out[i, j] = 0.15 * gi - ct
                    else:
                        jur_tu = 0.15 * gi - ct
            adj_covered_tax[i, j] = ct

            if gi > 0.0:
                e = ct / gi
                ep = gi - sb if gi > sb else 0.0
            else:
                e = np.nan
                ep = 0.0
            etr[i, j] = e
            excess_profit[i, j] = ep

            if (not dm_ok) and (not cb_ok) and gi > 0.0:
                tu_pct = 0.15 - e
                if tu_pct > 0.0:
                    jur_tu = tu_pct * ep

            qd = jur_tu if (jur_has_qdmtt[j] != 0 and jur_tu > 0.0) else 0.0
            qdmtt[i, j] = qd
            res = 0.0 if (jur_has_qdmtt[j] != 0 and jur_qdmtt_sh[j] != 0) else (jur_tu - qd)
            if res < 0.0:
                res = 0.0

            if res > 0.0:
                if upe_has_iir:
                    iir_amt = res * upe_ownership_share[i, j]
                    iir_topup[i, u_idx] += iir_amt
                    leftover = res - iir_amt
                    if leftover < 0.0:
                        leftover = 0.0
                else:
                    leftover = res

                if leftover > 0.0 and not (utpr_sh_active and j == u_idx):
                    residual_pool += leftover

        if residual_pool > 0.0 and (tot_emp > 0.0 or tot_tan > 0.0):
            for j in range(n_jur):
                if jur_has_utpr[j] != 0:
                    if tot_emp > 0.0 and tot_tan > 0.0:
                        pct = 0.5 * (employees[i, j] / tot_emp) + 0.5 * (tangible_assets[i, j] / tot_tan)
                    elif tot_emp > 0.0:
                        pct = employees[i, j] / tot_emp
                    else:
                        pct = tangible_assets[i, j] / tot_tan
                    utpr_topup[i, j] += residual_pool * pct

        for j in range(n_jur):
            total_tax[i, j] = total_tax[i, j] + qdmtt[i, j] + iir_topup[i, j] + utpr_topup[i, j]

    return (
        globe_income,
        adj_covered_tax,
        etr,
        sbie,
        excess_profit,
        cbcr_sh_applied,
        de_minimis_applied,
        qdmtt,
        iir_topup,
        utpr_topup,
        total_tax,
        neg_tax_cf_out,
    )


def evaluate_batch(
    *,
    fanil: np.ndarray,
    globe_adj: np.ndarray,
    qrtc_mttc: np.ndarray,
    current_tax: np.ndarray,
    non_ref_credit: np.ndarray,
    dt_adj_recast: np.ndarray,
    dtl_recapture: np.ndarray,
    payroll: np.ndarray,
    tangible_assets: np.ndarray,
    employees: np.ndarray,
    avg3_rev: np.ndarray,
    avg3_inc: np.ndarray,
    cbcr_rev: np.ndarray,
    cbcr_pbt: np.ndarray,
    cbcr_tax: np.ndarray,
    cbcr_prior_failed: np.ndarray,
    de_minimis_elected: np.ndarray,
    cbcr_sh_elected: np.ndarray,
    upe_ownership_share: np.ndarray,
    jur_has_qdmtt: np.ndarray,
    jur_qdmtt_sh: np.ndarray,
    jur_has_iir: np.ndarray,
    jur_has_utpr: np.ndarray,
    upe_jur_idx: np.ndarray,
    jur_stat_cit: np.ndarray,
    fiscal_year: int,
    apply_utpr_safe_harbour: bool = False,
    elect_neg_tax_cf: np.ndarray | None = None,
) -> dict[str, np.ndarray]:
    """Python wrapper around the Numba-parallel GloBE batch kernel."""
    pr_dec, ta_dec = sbie_rates(fiscal_year)
    out = evaluate_batch_kernel(
        np.ascontiguousarray(fanil, dtype=np.float64),
        np.ascontiguousarray(globe_adj, dtype=np.float64),
        np.ascontiguousarray(qrtc_mttc, dtype=np.float64),
        np.ascontiguousarray(current_tax, dtype=np.float64),
        np.ascontiguousarray(non_ref_credit, dtype=np.float64),
        np.ascontiguousarray(dt_adj_recast, dtype=np.float64),
        np.ascontiguousarray(dtl_recapture, dtype=np.float64),
        np.ascontiguousarray(payroll, dtype=np.float64),
        np.ascontiguousarray(tangible_assets, dtype=np.float64),
        np.ascontiguousarray(employees, dtype=np.float64),
        np.ascontiguousarray(avg3_rev, dtype=np.float64),
        np.ascontiguousarray(avg3_inc, dtype=np.float64),
        np.ascontiguousarray(cbcr_rev, dtype=np.float64),
        np.ascontiguousarray(cbcr_pbt, dtype=np.float64),
        np.ascontiguousarray(cbcr_tax, dtype=np.float64),
        np.ascontiguousarray(cbcr_prior_failed, dtype=np.uint8),
        np.ascontiguousarray(de_minimis_elected, dtype=np.uint8),
        np.ascontiguousarray(cbcr_sh_elected, dtype=np.uint8),
        np.ascontiguousarray(upe_ownership_share, dtype=np.float64),
        np.zeros(np.shape(fanil), dtype=np.uint8) if elect_neg_tax_cf is None else np.ascontiguousarray(elect_neg_tax_cf, dtype=np.uint8),
        np.ascontiguousarray(jur_has_qdmtt, dtype=np.uint8),
        np.ascontiguousarray(jur_qdmtt_sh, dtype=np.uint8),
        np.ascontiguousarray(jur_has_iir, dtype=np.uint8),
        np.ascontiguousarray(jur_has_utpr, dtype=np.uint8),
        np.ascontiguousarray(upe_jur_idx, dtype=np.int64),
        np.ascontiguousarray(jur_stat_cit, dtype=np.float64),
        int(fiscal_year),
        float(pr_dec),
        float(ta_dec),
        bool(apply_utpr_safe_harbour),
    )
    keys = (
        "globe_income",
        "adj_covered_tax",
        "etr",
        "sbie",
        "excess_profit",
        "cbcr_sh_applied",
        "de_minimis_applied",
        "qdmtt",
        "iir_topup",
        "utpr_topup",
        "total_tax",
        "neg_tax_cf_out",
    )
    return dict(zip(keys, out))
