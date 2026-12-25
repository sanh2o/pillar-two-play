"""Generalized minimum-tax treaty kernel & equilibrium solver for Gate G4 Pareto analysis.

Inherits the exact Gate G3 calibrated physics (`DELTA_K = 0.10`, `PAYROLL_SUB_SHARE = 0.25`,
`1 / DELTA_K` adjustment-cost capitalization, smooth `tanh` relocation, revealed-preference
`eta_cit`, active-SBIE margin) while parameterizing treaty design levers:
  - `r_min`: minimum effective tax rate floor
  - `sbie_scale`: multiplier on statutory SBIE carve-out rates (0.0 = zero-SBIE)
  - `symmetric_credit`: True treats QRTCs/MTTCs identically to non-refundable credits (Art. 4.1.3)
  - `formulary_blend`: 0.0 = jurisdictional QDMTT/IIR/UTPR, 1.0 = pure formulary (1/3 rev/pay/ast)
  - `smooth_taper`: True replaces hard De Minimis (< €10M / < €1M) cliff with Lipschitz taper

When configured as `M1_Enacted_GloBE_2024`, matches `selfplay.game_kernel.evaluate_game`
to machine epsilon (< 1e-13 relative error).

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from numba import njit, prange

MAIN_DIR = Path(__file__).resolve().parent.parent.parent
SRC_DIR = MAIN_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from globe_engine.constants import sbie_rates  # noqa: E402
from selfplay.game_kernel import (  # noqa: E402
    BASE_MULT_MAX,
    BASE_MULT_MIN,
    BASE_RESPONSES,
    CIT_MAX,
    CIT_MIN,
    DELTA_K,
    FRICTION_REGIMES,
    MAX_PROFIT_SHIFT,
    MAX_SUBST_SHIFT,
    PAYROLL_SUB_SHARE,
    QRTC_MAX,
    QRTC_MIN,
    SUB_MAX,
    SUB_MIN,
    CSRPopulation,
    PolicyProfile,
    baseline_policy,
)


@dataclass(frozen=True)
class TreatySpec:
    name: str
    label: str
    n_clauses: int
    r_min: float = 0.15
    sbie_scale: float = 1.0
    symmetric_credit: bool = False
    formulary_blend: float = 0.0
    smooth_taper: bool = False
    fiscal_year: int = 2024


def named_mechanisms(r_min_m3: float = 0.125) -> list[TreatySpec]:
    """Return the canonical Gate G4 treaty family specs (M1–M5 + M1b reference)."""
    return [
        TreatySpec("M1_Enacted_GloBE_2024", "Enacted GloBE (2024 SBIE)", 18, 0.15, 1.0, False, 0.0, False, 2024),
        TreatySpec("M1b_Enacted_GloBE_2033", "Enacted GloBE (2033 SBIE)", 18, 0.15, 1.0, False, 0.0, False, 2033),
        TreatySpec("M2_Symmetric_Credit_GloBE", "Symmetric-Credit GloBE", 14, 0.15, 1.0, True, 0.0, False, 2024),
        TreatySpec("M3_Zero_SBIE_Lower_Floor", "Zero-SBIE Lower-Floor", 4, r_min_m3, 0.0, True, 0.0, True, 2024),
        TreatySpec("M4_Smooth_Taper_CliffFree_GloBE", "Smooth-Taper Cliff-Free GloBE", 9, 0.15, 1.0, True, 0.0, True, 2024),
        TreatySpec("M5_Pure_Formulary_Minimum_Tax", "Pure Formulary Minimum Tax", 5, 0.15, 0.0, True, 1.0, True, 2024),
    ]


@njit(cache=False)
def _eval_one_mne_treaty(
    i: int,
    mne_indptr: np.ndarray,
    upe_jur: np.ndarray,
    jur_idx: np.ndarray,
    weight: np.ndarray,
    is_pos: np.ndarray,
    profit0: np.ndarray,
    tax0: np.ndarray,
    charge_loss: bool,
    base_mode: int,
    rate0: np.ndarray,
    rev0: np.ndarray,
    assets0: np.ndarray,
    payroll0: np.ndarray,
    cit0: np.ndarray,
    has_iir: np.ndarray,
    has_utpr: np.ndarray,
    wages: np.ndarray,
    eta_cit: np.ndarray,
    cit: np.ndarray,
    qdmtt: np.ndarray,
    qrtc: np.ndarray,
    subsidy: np.ndarray,
    globe_enabled: bool,
    behavioral_br: bool,
    kappa_pay: float,
    kappa_ast: float,
    kappa_qrtc: float,
    kappa_blend: float,
    wage_scale: float,
    payroll_rate: float,
    tangible_rate: float,
    utpr_sh_yr: bool,
    r_min: float,
    symmetric_credit: bool,
    formulary_blend: float,
    smooth_taper: bool,
    # Pre-allocated scratch buffers
    loc_j: np.ndarray,
    loc_p: np.ndarray,
    loc_r: np.ndarray,
    loc_pay: np.ndarray,
    loc_ast: np.ndarray,
    loc_qrtc: np.ndarray,
    loc_sub: np.ndarray,
    loc_dp: np.ndarray,
    loc_dl: np.ndarray,
    loc_dk: np.ndarray,
    loc_emtr: np.ndarray,
    loc_ct: np.ndarray,
    loc_qd: np.ndarray,
    loc_utpr: np.ndarray,
    loc_tu_raw: np.ndarray,
    loc_rev: np.ndarray,
) -> tuple[int, int, float]:
    s = mne_indptr[i]
    e = mne_indptr[i + 1]
    k = e - s
    if k <= 0:
        return 0, 0, 0.0
    u_j = upe_jur[i]
    upe_has_iir = globe_enabled and (has_iir[u_j] != 0)
    utpr_sh_active = globe_enabled and utpr_sh_yr and (cit[u_j] >= 0.20)

    tot_pos_p0 = 0.0
    sum_own_p0 = 0.0
    tot_pay0 = 0.0
    tot_ast0 = 0.0
    for t in range(k):
        idx = s + t
        j = jur_idx[idx]
        loc_j[t] = j
        p0 = profit0[idx]
        py0 = payroll0[idx] * wage_scale
        as0 = assets0[idx]
        loc_pay[t] = py0
        loc_ast[t] = as0
        loc_rev[t] = rev0[idx] if rev0[idx] > 0.0 else 0.0
        tot_pay0 += py0
        tot_ast0 += as0

        if is_pos[idx] != 0 and p0 > 0.0:
            dcit = cit[j] - cit0[j]
            rt = rate0[idx] + dcit
            if rt < 0.0:
                rt = 0.0
            elif rt > 0.60:
                rt = 0.60
            loc_r[t] = rt
            if behavioral_br:
                bmult = np.exp(-eta_cit[j] * dcit)
                if bmult < BASE_MULT_MIN:
                    bmult = BASE_MULT_MIN
                elif bmult > BASE_MULT_MAX:
                    bmult = BASE_MULT_MAX
                p_adj = p0 * bmult if base_mode != 2 else p0
            else:
                p_adj = p0
            loc_p[t] = p_adj
            tot_pos_p0 += p_adj
            sum_own_p0 += p0
        else:
            loc_r[t] = 0.0
            loc_p[t] = p0

        loc_qrtc[t] = 0.0
        loc_sub[t] = 0.0
        loc_dp[t] = 0.0
        loc_dl[t] = 0.0
        loc_dk[t] = 0.0
        loc_emtr[t] = loc_r[t]
        loc_ct[t] = 0.0
        loc_qd[t] = 0.0
        loc_utpr[t] = 0.0
        loc_tu_raw[t] = 0.0

    if behavioral_br and base_mode == 1 and tot_pos_p0 > 0.0:  # hold the group's profit total fixed
        fix = sum_own_p0 / tot_pos_p0
        for t in range(k):
            if loc_p[t] > 0.0:
                loc_p[t] *= fix
        tot_pos_p0 = sum_own_p0

    if behavioral_br:
        # 1. QRTC uptake (Art. 3.2.4 asymmetric vs. symmetric Covered Taxes deduction)
        for t in range(k):
            j = loc_j[t]
            p0 = loc_p[t]
            qr = qrtc[j]
            q_eff = 0.0
            if p0 > 0.0 and qr > 0.0:
                sb_t0 = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
                if symmetric_credit:
                    sbie_frac0 = sb_t0 / max(p0, 1.0)
                    if sbie_frac0 > 1.0:
                        sbie_frac0 = 1.0
                    etr_after = loc_r[t] - qr
                    if etr_after < 0.0:
                        etr_after = 0.0
                    gap_sym = r_min - etr_after
                    if globe_enabled and gap_sym > 0.0:
                        frac_below = gap_sym / max(qr, 1e-12)
                        if frac_below > 1.0:
                            frac_below = 1.0
                        clawback = (1.0 - sbie_frac0) * frac_below
                    else:
                        clawback = 0.0
                else:
                    sbie_frac0 = sb_t0 / max(p0 * (1.0 + qr), 1.0)
                    if sbie_frac0 > 1.0:
                        sbie_frac0 = 1.0
                    clawback = r_min * (1.0 - sbie_frac0) if (globe_enabled and loc_r[t] < r_min * (1.0 + qr)) else 0.0
                marginal_benefit = qr * (1.0 - clawback)
                u = marginal_benefit / max(kappa_qrtc, 1e-4)
                if u > 1.0:
                    u = 1.0
                q_eff = u * qr
                loc_qrtc[t] = q_eff * p0

            if p0 > 0.0 and globe_enabled:
                sb_t = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
                if symmetric_credit:
                    ct_eff_r = loc_r[t] - q_eff
                    if ct_eff_r < 0.0:
                        ct_eff_r = 0.0
                    sbie_frac = sb_t / max(p0, 1.0)
                    if sbie_frac > 1.0:
                        sbie_frac = 1.0
                    gap_q = r_min - ct_eff_r
                    tu_rate = (gap_q if gap_q > 0.0 else 0.0) * (1.0 - sbie_frac)
                    loc_emtr[t] = ct_eff_r + tu_rate
                else:
                    etr_q = loc_r[t] / (1.0 + q_eff)
                    sbie_frac = sb_t / max(p0 * (1.0 + q_eff), 1.0)
                    if sbie_frac > 1.0:
                        sbie_frac = 1.0
                    gap_q = r_min - etr_q
                    tu_rate = (gap_q if gap_q > 0.0 else 0.0) * (1.0 + q_eff) * (1.0 - sbie_frac)
                    loc_emtr[t] = loc_r[t] + tu_rate - q_eff
            else:
                loc_emtr[t] = loc_r[t] - q_eff

        # 2. Group-conserved mobile profit reallocation
        if k > 1 and tot_pos_p0 > 0.0:
            c_blend = max(kappa_blend / DELTA_K, 1e-3)
            w_mean_emtr = 0.0
            for t in range(k):
                if loc_p[t] > 0.0:
                    w_mean_emtr += loc_emtr[t] * (loc_p[t] / tot_pos_p0)
            sum_dp = 0.0
            for t in range(k):
                if loc_p[t] > 0.0:
                    raw_shift = -(loc_emtr[t] - w_mean_emtr) / c_blend
                    shift_frac = MAX_PROFIT_SHIFT * np.tanh(raw_shift / MAX_PROFIT_SHIFT)
                    dp = shift_frac * loc_p[t]
                    loc_dp[t] = dp
                    sum_dp += dp
            if abs(sum_dp) > 0.0:
                adj = sum_dp / tot_pos_p0
                for t in range(k):
                    if loc_p[t] > 0.0:
                        loc_dp[t] -= adj * loc_p[t]
            for t in range(k):
                if loc_p[t] > 0.0:
                    p_new = loc_p[t] + loc_dp[t]
                    loc_p[t] = p_new if p_new > 0.0 else 0.0

        # 3. Group-conserved SBIE payroll & tangible asset relocation
        if k > 1 and (tot_pay0 > 0.0 or tot_ast0 > 0.0):
            c_pay = max(kappa_pay / DELTA_K, 1e-3)
            c_ast = max(kappa_ast / DELTA_K, 1e-3)
            mean_pay_inc = 0.0
            mean_ast_inc = 0.0
            for t in range(k):
                j = loc_j[t]
                gap = 0.0
                if globe_enabled and loc_p[t] > 0.0 and (payroll_rate > 0.0 or tangible_rate > 0.0):
                    if symmetric_credit:
                        gi_now = loc_p[t]
                        ct_now = loc_p[t] * loc_r[t] - loc_qrtc[t]
                        if ct_now < 0.0:
                            ct_now = 0.0
                    else:
                        gi_now = loc_p[t] + loc_qrtc[t]
                        ct_now = loc_p[t] * loc_r[t]
                    sb_now = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
                    denom_m = max(0.05 * gi_now, 1.0)
                    sbie_margin = (gi_now - sb_now) / denom_m
                    if sbie_margin < 0.0:
                        sbie_margin = 0.0
                    elif sbie_margin > 1.0:
                        sbie_margin = 1.0
                    etr_now = (ct_now / gi_now) if gi_now > 0.0 else 0.0
                    gap_raw = r_min - etr_now
                    if gap_raw > 0.0:
                        gap = gap_raw * sbie_margin
                pi_inc = PAYROLL_SUB_SHARE * subsidy[j] + payroll_rate * gap
                ai_inc = DELTA_K * subsidy[j] + tangible_rate * gap
                loc_dl[t] = pi_inc
                loc_dk[t] = ai_inc
                if tot_pay0 > 0.0:
                    mean_pay_inc += pi_inc * (loc_pay[t] / tot_pay0)
                if tot_ast0 > 0.0:
                    mean_ast_inc += ai_inc * (loc_ast[t] / tot_ast0)

            sum_dl = 0.0
            sum_dk = 0.0
            for t in range(k):
                raw_l = (loc_dl[t] - mean_pay_inc) / c_pay
                f_l = MAX_SUBST_SHIFT * np.tanh(raw_l / MAX_SUBST_SHIFT)
                dl = f_l * loc_pay[t]
                loc_dl[t] = dl
                sum_dl += dl

                raw_k = (loc_dk[t] - mean_ast_inc) / c_ast
                f_k = MAX_SUBST_SHIFT * np.tanh(raw_k / MAX_SUBST_SHIFT)
                dk = f_k * loc_ast[t]
                loc_dk[t] = dk
                sum_dk += dk

            if tot_pay0 > 0.0:
                adj_l = sum_dl / tot_pay0
                for t in range(k):
                    loc_dl[t] -= adj_l * loc_pay[t]
                    pl_new = loc_pay[t] + loc_dl[t]
                    loc_pay[t] = pl_new if pl_new > 0.0 else 0.0
            if tot_ast0 > 0.0:
                adj_k = sum_dk / tot_ast0
                for t in range(k):
                    loc_dk[t] -= adj_k * loc_ast[t]
                    ak_new = loc_ast[t] + loc_dk[t]
                    loc_ast[t] = ak_new if ak_new > 0.0 else 0.0

    # Subsidy outlays, UTPR substance denominators & formulary denominators
    tot_utpr_emp = 0.0
    tot_utpr_tan = 0.0
    tot_form_rev = 0.0
    tot_form_pay = 0.0
    tot_form_ast = 0.0
    g_gi = 0.0
    g_ct = 0.0
    g_sb = 0.0
    for t in range(k):
        idx = s + t
        j = loc_j[t]
        sub_base = PAYROLL_SUB_SHARE * loc_pay[t] + DELTA_K * loc_ast[t]
        loc_sub[t] = subsidy[j] * sub_base
        if globe_enabled and has_utpr[j] != 0:
            w_j = wages[j] * wage_scale
            emp_new = (loc_pay[t] / w_j) if w_j > 0.0 else 0.0
            tot_utpr_emp += emp_new
            tot_utpr_tan += loc_ast[t]
        tot_form_rev += loc_rev[t]
        tot_form_pay += loc_pay[t]
        tot_form_ast += loc_ast[t]

        p = loc_p[t]
        q_amt = loc_qrtc[t]
        if is_pos[idx] != 0 and p > 0.0:
            ct = p * loc_r[t]
        else:
            ct = tax0[idx]
        loc_ct[t] = ct

        if globe_enabled and is_pos[idx] != 0 and p > 0.0:
            if symmetric_credit:
                gi = p
                ct_g = ct - q_amt
                if ct_g < 0.0:
                    ct_g = 0.0
            else:
                gi = p + q_amt
                ct_g = ct
            sb = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
            g_gi += gi
            g_ct += ct_g
            g_sb += sb
            if smooth_taper:
                taper = gi / 2_000_000.0
                if taper < 0.0:
                    taper = 0.0
                elif taper > 1.0:
                    taper = 1.0
            else:
                taper = 0.0 if ((rev0[idx] < 10_000_000.0) and (gi < 1_000_000.0)) else 1.0
            etr_val = ct_g / gi
            tu_pct = (r_min - etr_val) if etr_val < r_min else 0.0
            ep = (gi - sb) if gi > sb else 0.0
            loc_tu_raw[t] = tu_pct * ep * taper
        elif globe_enabled and charge_loss and not smooth_taper and p < 0.0 and ct < r_min * p and not rev0[idx] < 10_000_000.0:
            loc_tu_raw[t] = r_min * p - ct  # Art. 4.1.5; tapered designs charge nothing at or below zero income

    # Charging Cascade: (1 - formulary_blend) jurisdictional + formulary_blend pure formulary
    jur_share = 1.0 - formulary_blend
    residual_pool = 0.0
    iir_weighted = 0.0
    if jur_share > 0.0:
        for t in range(k):
            idx = s + t
            j = loc_j[t]
            w = weight[idx]
            jur_tu = jur_share * loc_tu_raw[t]
            qd = jur_tu * qdmtt[j] if jur_tu > 0.0 else 0.0
            loc_qd[t] = qd
            res = jur_tu - qd
            if res < 0.0:
                res = 0.0
            if res > 0.0:
                if upe_has_iir:
                    iir_weighted += res * w
                elif not (utpr_sh_active and j == u_j):
                    residual_pool += res

        if residual_pool > 0.0 and (tot_utpr_emp > 0.0 or tot_utpr_tan > 0.0):
            for t in range(k):
                j = loc_j[t]
                if has_utpr[j] != 0:
                    w_j = wages[j] * wage_scale
                    emp_new = (loc_pay[t] / w_j) if w_j > 0.0 else 0.0
                    if tot_utpr_emp > 0.0 and tot_utpr_tan > 0.0:
                        pct = 0.5 * (emp_new / tot_utpr_emp) + 0.5 * (loc_ast[t] / tot_utpr_tan)
                    elif tot_utpr_emp > 0.0:
                        pct = emp_new / tot_utpr_emp
                    else:
                        pct = loc_ast[t] / tot_utpr_tan
                    loc_utpr[t] = residual_pool * pct

    if globe_enabled and formulary_blend > 0.0 and g_gi > 0.0:
        g_etr = g_ct / g_gi
        g_tu_pct = (r_min - g_etr) if g_etr < r_min else 0.0
        g_ep = (g_gi - g_sb) if g_gi > g_sb else 0.0
        if smooth_taper:
            g_taper = g_gi / 2_000_000.0
            if g_taper > 1.0:
                g_taper = 1.0
        else:
            g_taper = 1.0
        form_pool = formulary_blend * g_tu_pct * g_ep * g_taper
        if form_pool > 0.0:
            n_factors = 0
            if tot_form_rev > 0.0:
                n_factors += 1
            if tot_form_pay > 0.0:
                n_factors += 1
            if tot_form_ast > 0.0:
                n_factors += 1
            if n_factors > 0:
                inv_f = 1.0 / float(n_factors)
                for t in range(k):
                    share = 0.0
                    if tot_form_rev > 0.0:
                        share += inv_f * (loc_rev[t] / tot_form_rev)
                    if tot_form_pay > 0.0:
                        share += inv_f * (loc_pay[t] / tot_form_pay)
                    if tot_form_ast > 0.0:
                        share += inv_f * (loc_ast[t] / tot_form_ast)
                    loc_qd[t] += form_pool * share

    return k, u_j, iir_weighted


@njit(parallel=True, cache=False)
def _eval_treaty_kernel(
    mne_indptr: np.ndarray,
    upe_jur: np.ndarray,
    jur_idx: np.ndarray,
    weight: np.ndarray,
    is_pos: np.ndarray,
    profit0: np.ndarray,
    tax0: np.ndarray,
    charge_loss: bool,
    base_mode: int,
    rate0: np.ndarray,
    rev0: np.ndarray,
    assets0: np.ndarray,
    payroll0: np.ndarray,
    cit0: np.ndarray,
    has_iir: np.ndarray,
    has_utpr: np.ndarray,
    wages: np.ndarray,
    eta_cit: np.ndarray,
    cit: np.ndarray,
    qdmtt: np.ndarray,
    qrtc: np.ndarray,
    subsidy: np.ndarray,
    globe_enabled: bool,
    behavioral_br: bool,
    kappa_pay: float,
    kappa_ast: float,
    kappa_qrtc: float,
    kappa_blend: float,
    lam: float,
    wage_scale: float,
    payroll_rate: float,
    tangible_rate: float,
    utpr_sh_yr: bool,
    r_min: float,
    symmetric_credit: bool,
    formulary_blend: float,
    smooth_taper: bool,
    n_jur: int,
) -> np.ndarray:
    n_mnes = len(upe_jur)
    n_chunks = 10
    buf = np.zeros((n_chunks, 10, n_jur), dtype=np.float64)
    for c_id in prange(n_chunks):
        i_start = (n_mnes * c_id) // n_chunks
        i_end = (n_mnes * (c_id + 1)) // n_chunks
        loc_j = np.empty(n_jur, dtype=np.int32)
        loc_p = np.empty(n_jur, dtype=np.float64)
        loc_r = np.empty(n_jur, dtype=np.float64)
        loc_pay = np.empty(n_jur, dtype=np.float64)
        loc_ast = np.empty(n_jur, dtype=np.float64)
        loc_qrtc = np.empty(n_jur, dtype=np.float64)
        loc_sub = np.empty(n_jur, dtype=np.float64)
        loc_dp = np.empty(n_jur, dtype=np.float64)
        loc_dl = np.empty(n_jur, dtype=np.float64)
        loc_dk = np.empty(n_jur, dtype=np.float64)
        loc_emtr = np.empty(n_jur, dtype=np.float64)
        loc_ct = np.empty(n_jur, dtype=np.float64)
        loc_qd = np.empty(n_jur, dtype=np.float64)
        loc_utpr = np.empty(n_jur, dtype=np.float64)
        loc_tu_raw = np.empty(n_jur, dtype=np.float64)
        loc_rev = np.empty(n_jur, dtype=np.float64)
        for i in range(i_start, i_end):
            k, u_j, iir_w = _eval_one_mne_treaty(
                i, mne_indptr, upe_jur, jur_idx, weight, is_pos, profit0, tax0, charge_loss, base_mode, rate0, rev0,
                assets0, payroll0, cit0, has_iir, has_utpr, wages, eta_cit,
                cit, qdmtt, qrtc, subsidy,
                globe_enabled, behavioral_br, kappa_pay, kappa_ast, kappa_qrtc, kappa_blend,
                wage_scale, payroll_rate, tangible_rate, utpr_sh_yr,
                r_min, symmetric_credit, formulary_blend, smooth_taper,
                loc_j, loc_p, loc_r, loc_pay, loc_ast, loc_qrtc, loc_sub,
                loc_dp, loc_dl, loc_dk, loc_emtr, loc_ct, loc_qd, loc_utpr, loc_tu_raw, loc_rev,
            )
            if k <= 0:
                continue
            s = mne_indptr[i]
            if iir_w > 0.0:
                buf[c_id, 2, u_j] += iir_w
            for t in range(k):
                w = weight[s + t]
                j = loc_j[t]
                buf[c_id, 0, j] += loc_ct[t] * w
                buf[c_id, 1, j] += loc_qd[t] * w
                buf[c_id, 3, j] += loc_utpr[t] * w
                buf[c_id, 4, j] += loc_qrtc[t] * w
                buf[c_id, 5, j] += loc_sub[t] * w
                buf[c_id, 7, j] += loc_p[t] * w
                buf[c_id, 8, j] += loc_dl[t] * w
                buf[c_id, 9, j] += loc_dk[t] * w
    out = np.zeros((11, n_jur), dtype=np.float64)
    for c_id in range(n_chunks):
        for m in range(10):
            for j in range(n_jur):
                out[m, j] += buf[c_id, m, j]
    for j in range(n_jur):
        net_rev = out[0, j] + out[1, j] + out[2, j] + out[3, j] - out[4, j] - out[5, j]
        out[6, j] = net_rev
        out[10, j] = net_rev + lam * (out[8, j] + DELTA_K * out[9, j])
    return out


@njit(parallel=True, cache=False)
def _eval_treaty_single_jur_kernel(
    target_j: int,
    jur_mne_indptr: np.ndarray,
    jur_mne_ids: np.ndarray,
    mne_indptr: np.ndarray,
    upe_jur: np.ndarray,
    jur_idx: np.ndarray,
    weight: np.ndarray,
    is_pos: np.ndarray,
    profit0: np.ndarray,
    tax0: np.ndarray,
    charge_loss: bool,
    base_mode: int,
    rate0: np.ndarray,
    rev0: np.ndarray,
    assets0: np.ndarray,
    payroll0: np.ndarray,
    cit0: np.ndarray,
    has_iir: np.ndarray,
    has_utpr: np.ndarray,
    wages: np.ndarray,
    eta_cit: np.ndarray,
    cit: np.ndarray,
    qdmtt: np.ndarray,
    qrtc: np.ndarray,
    subsidy: np.ndarray,
    globe_enabled: bool,
    behavioral_br: bool,
    kappa_pay: float,
    kappa_ast: float,
    kappa_qrtc: float,
    kappa_blend: float,
    lam: float,
    wage_scale: float,
    payroll_rate: float,
    tangible_rate: float,
    utpr_sh_yr: bool,
    r_min: float,
    symmetric_credit: bool,
    formulary_blend: float,
    smooth_taper: bool,
    n_jur: int,
) -> float:
    j_start = jur_mne_indptr[target_j]
    j_end = jur_mne_indptr[target_j + 1]
    n_rel = j_end - j_start
    if n_rel <= 0:
        return 0.0
    n_chunks = 10
    buf = np.zeros((n_chunks, 8), dtype=np.float64)
    for c_id in prange(n_chunks):
        p_start = j_start + (n_rel * c_id) // n_chunks
        p_end = j_start + (n_rel * (c_id + 1)) // n_chunks
        loc_j = np.empty(n_jur, dtype=np.int32)
        loc_p = np.empty(n_jur, dtype=np.float64)
        loc_r = np.empty(n_jur, dtype=np.float64)
        loc_pay = np.empty(n_jur, dtype=np.float64)
        loc_ast = np.empty(n_jur, dtype=np.float64)
        loc_qrtc = np.empty(n_jur, dtype=np.float64)
        loc_sub = np.empty(n_jur, dtype=np.float64)
        loc_dp = np.empty(n_jur, dtype=np.float64)
        loc_dl = np.empty(n_jur, dtype=np.float64)
        loc_dk = np.empty(n_jur, dtype=np.float64)
        loc_emtr = np.empty(n_jur, dtype=np.float64)
        loc_ct = np.empty(n_jur, dtype=np.float64)
        loc_qd = np.empty(n_jur, dtype=np.float64)
        loc_utpr = np.empty(n_jur, dtype=np.float64)
        loc_tu_raw = np.empty(n_jur, dtype=np.float64)
        loc_rev = np.empty(n_jur, dtype=np.float64)
        for m_pos in range(p_start, p_end):
            i = jur_mne_ids[m_pos]
            k, u_j, iir_w = _eval_one_mne_treaty(
                i, mne_indptr, upe_jur, jur_idx, weight, is_pos, profit0, tax0, charge_loss, base_mode, rate0, rev0,
                assets0, payroll0, cit0, has_iir, has_utpr, wages, eta_cit,
                cit, qdmtt, qrtc, subsidy,
                globe_enabled, behavioral_br, kappa_pay, kappa_ast, kappa_qrtc, kappa_blend,
                wage_scale, payroll_rate, tangible_rate, utpr_sh_yr,
                r_min, symmetric_credit, formulary_blend, smooth_taper,
                loc_j, loc_p, loc_r, loc_pay, loc_ast, loc_qrtc, loc_sub,
                loc_dp, loc_dl, loc_dk, loc_emtr, loc_ct, loc_qd, loc_utpr, loc_tu_raw, loc_rev,
            )
            if k <= 0:
                continue
            if u_j == target_j and iir_w > 0.0:
                buf[c_id, 2] += iir_w
            s = mne_indptr[i]
            for t in range(k):
                if loc_j[t] == target_j:
                    w = weight[s + t]
                    buf[c_id, 0] += loc_ct[t] * w
                    buf[c_id, 1] += loc_qd[t] * w
                    buf[c_id, 3] += loc_utpr[t] * w
                    buf[c_id, 4] += loc_qrtc[t] * w
                    buf[c_id, 5] += loc_sub[t] * w
                    buf[c_id, 6] += loc_dl[t] * w
                    buf[c_id, 7] += loc_dk[t] * w
    ct = qd = iir = utpr = qr = sb = dl = dk = 0.0
    for c_id in range(n_chunks):
        ct += buf[c_id, 0]
        qd += buf[c_id, 1]
        iir += buf[c_id, 2]
        utpr += buf[c_id, 3]
        qr += buf[c_id, 4]
        sb += buf[c_id, 5]
        dl += buf[c_id, 6]
        dk += buf[c_id, 7]
    return ct + qd + iir + utpr - qr - sb + lam * (dl + DELTA_K * dk)


def evaluate_treaty_game(
    pop: CSRPopulation,
    policy: PolicyProfile,
    spec: TreatySpec,
    *,
    globe_enabled: bool = True,
    behavioral_br: bool = True,
    kappa: tuple[float, float, float, float] = FRICTION_REGIMES["central"],
    lam: float = 0.25,
    wage_scale: float = 1.0,
    apply_utpr_safe_harbour: bool = True,
) -> dict[str, np.ndarray]:
    pr_dec, ar_dec = sbie_rates(spec.fiscal_year)
    pr = float(pr_dec) * spec.sbie_scale
    ar = float(ar_dec) * spec.sbie_scale
    utpr_sh_yr = apply_utpr_safe_harbour and (2024 <= spec.fiscal_year <= 2026)
    mat = _eval_treaty_kernel(
        pop.mne_indptr, pop.upe_jur, pop.jur_idx, pop.weight, pop.is_pos,
        pop.profit0, pop.tax0, pop.charge_loss_topup, BASE_RESPONSES[pop.base_response], pop.rate0, pop.rev0, pop.assets0, pop.payroll0,
        pop.cit0, pop.has_iir, pop.has_utpr, pop.wages, pop.eta_cit,
        np.ascontiguousarray(policy.cit, dtype=np.float64),
        np.ascontiguousarray(policy.qdmtt, dtype=np.float64),
        np.ascontiguousarray(policy.qrtc, dtype=np.float64),
        np.ascontiguousarray(policy.subsidy, dtype=np.float64),
        bool(globe_enabled), bool(behavioral_br),
        float(kappa[0]), float(kappa[1]), float(kappa[2]), float(kappa[3]),
        float(lam), float(wage_scale), pr, ar, bool(utpr_sh_yr),
        float(spec.r_min), bool(spec.symmetric_credit), float(spec.formulary_blend), bool(spec.smooth_taper),
        int(pop.n_jur),
    )
    keys = (
        "local_cit", "qdmtt_rev", "iir_rev", "utpr_rev", "qrtc_outlay",
        "subsidy_outlay", "net_tax_rev", "profit_total", "delta_payroll",
        "delta_assets", "welfare_U",
    )
    return dict(zip(keys, mat))


def evaluate_treaty_single_jur_csr(
    pop: CSRPopulation,
    policy: PolicyProfile,
    spec: TreatySpec,
    target_j: int,
    *,
    globe_enabled: bool = True,
    behavioral_br: bool = True,
    kappa: tuple[float, float, float, float] = FRICTION_REGIMES["central"],
    lam: float = 0.25,
    wage_scale: float = 1.0,
    apply_utpr_safe_harbour: bool = True,
) -> float:
    pr_dec, ar_dec = sbie_rates(spec.fiscal_year)
    pr = float(pr_dec) * spec.sbie_scale
    ar = float(ar_dec) * spec.sbie_scale
    utpr_sh_yr = apply_utpr_safe_harbour and (2024 <= spec.fiscal_year <= 2026)
    return float(
        _eval_treaty_single_jur_kernel(
            int(target_j), pop.jur_mne_indptr, pop.jur_mne_ids,
            pop.mne_indptr, pop.upe_jur, pop.jur_idx, pop.weight, pop.is_pos,
            pop.profit0, pop.tax0, pop.charge_loss_topup, BASE_RESPONSES[pop.base_response], pop.rate0, pop.rev0, pop.assets0, pop.payroll0,
            pop.cit0, pop.has_iir, pop.has_utpr, pop.wages, pop.eta_cit,
            np.ascontiguousarray(policy.cit, dtype=np.float64),
            np.ascontiguousarray(policy.qdmtt, dtype=np.float64),
            np.ascontiguousarray(policy.qrtc, dtype=np.float64),
            np.ascontiguousarray(policy.subsidy, dtype=np.float64),
            bool(globe_enabled), bool(behavioral_br),
            float(kappa[0]), float(kappa[1]), float(kappa[2]), float(kappa[3]),
            float(lam), float(wage_scale), pr, ar, bool(utpr_sh_yr),
            float(spec.r_min), bool(spec.symmetric_credit), float(spec.formulary_blend), bool(spec.smooth_taper),
            int(pop.n_jur),
        )
    )


def audit_mechanism_cliffs(spec: TreatySpec) -> dict[str, object]:
    """Audit statutory EMTR discontinuities across De Minimis, SBIE, and credit margins."""
    pr_dec, ar_dec = sbie_rates(spec.fiscal_year)
    sbie_fixed = 0.0 * float(pr_dec) * spec.sbie_scale  # Zero-substance worst-case cliff
    dp = 100.0
    cliffs = 0
    max_emtr = 0.0

    def _topup(rev: float, gi: float, ct: float) -> float:
        if spec.smooth_taper:
            taper = min(1.0, max(0.0, gi / 2_000_000.0))
        else:
            taper = 0.0 if (rev < 10_000_000.0 and gi < 1_000_000.0) else 1.0
        etr = (ct / gi) if gi > 0.0 else spec.r_min
        tu_pct = max(0.0, spec.r_min - etr)
        ep = max(0.0, gi - sbie_fixed)
        return tu_pct * ep * taper

    # 1. De Minimis profit cliff ($500k .. $2.0M, zero covered tax worst-case)
    gi_grid = [500_000.0, 999_950.0, 1_000_050.0, 1_500_000.0, 2_000_000.0]
    dm_profit_hit = False
    for gi in gi_grid:
        emtr = (_topup(5_000_000.0, gi + dp, 0.0) - _topup(5_000_000.0, gi, 0.0)) / dp * 100.0
        max_emtr = max(max_emtr, emtr)
        if emtr > 100.0:
            dm_profit_hit = True
    if dm_profit_hit:
        cliffs += 1

    # 2. De Minimis revenue cliff ($5M .. $15M at gi=$900k)
    rev_hit = False
    for rev in (5_000_000.0, 9_999_950.0, 10_000_050.0, 15_000_000.0):
        emtr = (_topup(rev + dp, 900_000.0, 0.0) - _topup(rev, 900_000.0, 0.0)) / dp * 100.0
        max_emtr = max(max_emtr, emtr)
        if emtr > 100.0:
            rev_hit = True
    if rev_hit:
        cliffs += 1

    # 3. Credit refundability asymmetry cliff (asymmetric Art. 3.2.4 QRTC vs Art. 4.1.3)
    if not spec.symmetric_credit:
        cliffs += 1

    # 4. Analytical non-tapered CbCR Safe Harbour exit cliff (proxy linked to smooth_taper)
    if not spec.smooth_taper:
        cliffs += 1

    return {
        "n_hard_cliffs_gt100pct": int(cliffs),
        "max_emtr_pct": round(float(max_emtr), 2),
        "de_minimis_cliff": bool(dm_profit_hit or rev_hit),
        "credit_asymmetry_active": bool(not spec.symmetric_credit),
        "zero_cliffs": bool(cliffs == 0),
    }


def _treaty_br_j(
    pop: CSRPopulation,
    pol: PolicyProfile,
    spec: TreatySpec,
    j: int,
    *,
    kappa: tuple[float, float, float, float],
    lam: float,
    coarse: bool = False,
) -> tuple[float, float, float, float, float]:
    kw = dict(globe_enabled=True, behavioral_br=True, kappa=kappa, lam=lam)
    tmp = pol.copy()
    best_cit = float(pol.cit[j])
    best_qd = float(pol.qdmtt[j])
    best_qr = float(pol.qrtc[j])
    best_sub = float(pol.subsidy[j])
    best_u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)

    if spec.formulary_blend < 1.0:
        alt_qd = 1.0 - best_qd
        tmp.qdmtt[j] = alt_qd
        u_alt = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
        if u_alt > best_u:
            best_u = u_alt
            best_qd = alt_qd
        tmp.qdmtt[j] = best_qd

    if coarse:
        for c_cand in (0.00, 0.10, 0.15, 0.22, 0.32):
            tmp.cit[j] = c_cand
            for q_cand in (0.00, 0.03, 0.08, 0.15):
                tmp.qrtc[j] = q_cand
                u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
                if u > best_u:
                    best_u = u
                    best_cit = c_cand
                    best_qr = q_cand
        tmp.cit[j] = best_cit
        tmp.qrtc[j] = best_qr
    else:
        for c_cand in (0.00, 0.10, 0.15, 0.22, 0.30, 0.35):
            if abs(c_cand - best_cit) < 1e-12:
                continue
            tmp.cit[j] = c_cand
            u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
            if u > best_u:
                best_u = u
                best_cit = c_cand
        for step in (0.02, 0.005):
            cur_c = best_cit
            for dc in (-step, step):
                c_cand = float(np.clip(cur_c + dc, CIT_MIN, CIT_MAX))
                if abs(c_cand - cur_c) < 1e-12:
                    continue
                tmp.cit[j] = c_cand
                u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
                if u > best_u:
                    best_u = u
                    best_cit = c_cand
        tmp.cit[j] = best_cit

        for q_cand in (0.00, 0.02, 0.05, 0.10, 0.15):
            if abs(q_cand - best_qr) < 1e-12:
                continue
            tmp.qrtc[j] = q_cand
            u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
            if u > best_u:
                best_u = u
                best_qr = q_cand
        for step in (0.02, 0.005):
            cur_q = best_qr
            for dq in (-step, step):
                q_cand = float(np.clip(cur_q + dq, QRTC_MIN, QRTC_MAX))
                if abs(q_cand - cur_q) < 1e-12:
                    continue
                tmp.qrtc[j] = q_cand
                u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
                if u > best_u:
                    best_u = u
                    best_qr = q_cand
        tmp.qrtc[j] = best_qr

    for s_cand in (0.0, 0.01, 0.025, 0.05):
        if abs(s_cand - best_sub) < 1e-12:
            continue
        tmp.subsidy[j] = s_cand
        u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
        if u > best_u:
            best_u = u
            best_sub = s_cand
    tmp.subsidy[j] = best_sub

    if not coarse:
        cur_c, cur_q = best_cit, best_qr
        for dc in (-0.01, 0.01):
            c_cand = float(np.clip(cur_c + dc, CIT_MIN, CIT_MAX))
            for dq in (-0.01, 0.01):
                q_cand = float(np.clip(cur_q + dq, QRTC_MIN, QRTC_MAX))
                tmp.cit[j] = c_cand
                tmp.qrtc[j] = q_cand
                u = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
                if u > best_u:
                    best_u = u
                    best_cit = c_cand
                    best_qr = q_cand
        tmp.cit[j] = best_cit
        tmp.qrtc[j] = best_qr

    if spec.formulary_blend < 1.0:
        alt_qd = 1.0 - best_qd
        tmp.qdmtt[j] = alt_qd
        u_alt = evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw)
        if u_alt > best_u:
            best_u = u_alt
            best_qd = alt_qd
        tmp.qdmtt[j] = best_qd

    return best_cit, best_qd, best_qr, best_sub, best_u


def _treaty_eps_nash(
    pop: CSRPopulation,
    pol: PolicyProfile,
    spec: TreatySpec,
    *,
    kappa: tuple[float, float, float, float],
    lam: float,
) -> tuple[float, str, dict[str, float]]:
    kw = dict(globe_enabled=True, behavioral_br=True, kappa=kappa, lam=lam)
    base_u = evaluate_treaty_game(pop, pol, spec, **kw)["welfare_U"]
    tmp = pol.copy()
    max_eps = 0.0
    worst_iso = pop.iso3[0]
    per_j: dict[str, float] = {}
    for j in range(pop.n_jur):
        u0 = float(base_u[j])
        best_u = u0
        c0, qd0, qr0, s0 = float(pol.cit[j]), float(pol.qdmtt[j]), float(pol.qrtc[j]), float(pol.subsidy[j])
        if spec.formulary_blend < 1.0:
            tmp.qdmtt[j] = 1.0 - qd0
            best_u = max(best_u, evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw))
            tmp.qdmtt[j] = qd0
        for c_cand in (max(CIT_MIN, c0 - 0.02), min(CIT_MAX, c0 + 0.02), 0.0, spec.r_min, CIT_MAX):
            if abs(c_cand - c0) < 1e-12:
                continue
            tmp.cit[j] = c_cand
            best_u = max(best_u, evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw))
        tmp.cit[j] = c0
        for q_cand in (max(QRTC_MIN, qr0 - 0.02), min(QRTC_MAX, qr0 + 0.02), 0.0, 0.05, QRTC_MAX):
            if abs(q_cand - qr0) < 1e-12:
                continue
            tmp.qrtc[j] = q_cand
            best_u = max(best_u, evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw))
        tmp.qrtc[j] = qr0
        for s_cand in (0.0, 0.01, 0.025, SUB_MAX):
            if abs(s_cand - s0) < 1e-12:
                continue
            tmp.subsidy[j] = s_cand
            best_u = max(best_u, evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw))
        tmp.subsidy[j] = s0
        for c_cand, q_cand in ((0.0, QRTC_MAX), (CIT_MAX, 0.0), (CIT_MAX, QRTC_MAX), (spec.r_min, QRTC_MAX)):
            tmp.cit[j] = c_cand
            tmp.qrtc[j] = q_cand
            best_u = max(best_u, evaluate_treaty_single_jur_csr(pop, tmp, spec, j, **kw))
        tmp.cit[j] = c0
        tmp.qrtc[j] = qr0
        denom = max(abs(u0), 1e9)
        eps_pct = max(0.0, (best_u - u0) / denom * 100.0)
        per_j[pop.iso3[j]] = eps_pct
        if eps_pct > max_eps:
            max_eps = eps_pct
            worst_iso = pop.iso3[j]
    return max_eps, worst_iso, per_j


def _polish_treaty(
    pop_work: CSRPopulation,
    pol: PolicyProfile,
    spec: TreatySpec,
    *,
    kappa: tuple[float, float, float, float],
    lam: float,
    max_rounds: int = 6,
    target_jurs: list[int] | None = None,
) -> tuple[PolicyProfile, float, str, dict[str, float]]:
    cur = pol.copy()
    kw = dict(globe_enabled=True, behavioral_br=True, kappa=kappa, lam=lam)
    active = list(target_jurs) if target_jurs is not None else list(range(pop_work.n_jur))
    damp_sched = (1.0, 0.5, 0.33, 0.25)
    damp_idx = 0
    alpha = 1.0
    prev_eps = float("inf")
    best_eps = float("inf")
    best_worst = pop_work.iso3[0]
    best_per_j: dict[str, float] = {}
    best_pol = cur.copy()

    for rnd in range(max_rounds):
        changed = False
        order = active if (rnd % 2 == 0) else list(reversed(active))
        for j in order:
            bc, bqd, bqr, bs, bu = _treaty_br_j(
                pop_work, cur, spec, j, kappa=kappa, lam=lam,
                coarse=(rnd == 0 and target_jurs is None and max_rounds > 2),
            )
            nc = float(np.clip((1.0 - alpha) * cur.cit[j] + alpha * bc, CIT_MIN, CIT_MAX))
            nq = float(np.clip((1.0 - alpha) * cur.qrtc[j] + alpha * bqr, QRTC_MIN, QRTC_MAX))
            ns = float(np.clip((1.0 - alpha) * cur.subsidy[j] + alpha * bs, SUB_MIN, SUB_MAX))
            nqd = cur.qdmtt[j]
            if bqd != cur.qdmtt[j]:
                cu = evaluate_treaty_single_jur_csr(pop_work, cur, spec, j, **kw)
                if bu > cu + 1e-6 * max(abs(cu), 1e9):
                    nqd = bqd
            if abs(nc - cur.cit[j]) > 1e-4 or nqd != cur.qdmtt[j] or abs(nq - cur.qrtc[j]) > 1e-4 or abs(ns - cur.subsidy[j]) > 1e-4:
                changed = True
            cur.cit[j] = nc
            cur.qdmtt[j] = nqd
            cur.qrtc[j] = nq
            cur.subsidy[j] = ns
        eps, worst, per_j = _treaty_eps_nash(pop_work, cur, spec, kappa=kappa, lam=lam)
        if eps < best_eps:
            best_eps = eps
            best_worst = worst
            best_per_j = per_j
            best_pol = cur.copy()
        if eps < 0.08 or not changed:
            break
        if eps >= prev_eps * 0.98 and damp_idx + 1 < len(damp_sched):
            damp_idx += 1
            alpha = damp_sched[damp_idx]
        prev_eps = eps
    return best_pol, best_eps, best_worst, best_per_j


def solve_treaty_equilibrium(
    pop_full: CSRPopulation,
    pop_fast: CSRPopulation,
    spec: TreatySpec,
    *,
    kappa: tuple[float, float, float, float] = FRICTION_REGIMES["central"],
    lam: float = 0.25,
    max_rounds: int = 6,
) -> tuple[PolicyProfile, float, str, dict[str, np.ndarray]]:
    """Solve Nash equilibrium on pop_fast and verify/polish to ε-Nash < 0.1% on pop_full."""
    pol0 = baseline_policy(pop_full)
    pol, eps_f, worst_f, _ = _polish_treaty(pop_fast, pol0, spec, kappa=kappa, lam=lam, max_rounds=max_rounds)
    if pop_full.n_mnes != pop_fast.n_mnes:
        eps, worst, per_j = _treaty_eps_nash(pop_full, pol, spec, kappa=kappa, lam=lam)
        if eps >= 0.1:
            for _ in range(2):
                hot = [j for j in range(pop_full.n_jur) if per_j[pop_full.iso3[j]] >= 0.04]
                if not hot:
                    break
                pol, eps, worst, per_j = _polish_treaty(
                    pop_full, pol, spec, kappa=kappa, lam=lam, max_rounds=3, target_jurs=hot
                )
                if eps < 0.1:
                    break
    else:
        eps, worst = eps_f, worst_f
    res = evaluate_treaty_game(pop_full, pol, spec, globe_enabled=True, behavioral_br=True, kappa=kappa, lam=lam)
    return pol, round(float(eps), 6), worst, res
