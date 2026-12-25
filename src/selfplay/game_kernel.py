"""Sparse CSR Corporate Best-Response & 55-Country Sovereign Payoff Kernel.

Operates on all N = 250,000 synthetic MNEs (1,514,637 active (MNE, jurisdiction) cells)
calibrated to 2023 OECD CbCR Table I. 100% deterministic / zero-LLM Numba-parallel
execution on 10 CPU threads, with an inverted jurisdiction-to-MNE CSR index for exact
single-jurisdiction unilateral welfare evaluation.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from numba import njit, prange

MAIN_DIR = Path(__file__).resolve().parent.parent.parent
SRC_DIR = MAIN_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from globe_engine.constants import sbie_rates  # noqa: E402

PANEL_PATH = Path(os.environ.get("P2_DATA_DIR", Path(__file__).resolve().parents[2] / "data")) / "jurisdiction_panel.parquet"
POP_PATH = Path(os.environ.get("P2_DATA_DIR", Path(__file__).resolve().parents[2] / "data")) / "synthetic_mnes_250k.parquet"

# PREREG_V1 locked friction regimes: (kappa_pay, kappa_ast, kappa_qrtc, kappa_blend)
FRICTION_REGIMES: dict[str, tuple[float, float, float, float]] = {
    "low": (0.02, 0.04, 0.005, 0.01),
    "central": (0.08, 0.15, 0.015, 0.03),
    "high": (0.25, 0.45, 0.040, 0.08),
}

# Implementation calibration constants (documented in G3_EQUILIBRIUM_REPORT.md)
DELTA_K = 0.10     # Annualized tangible-asset flow factor (depreciation + user cost of capital)
PAYROLL_SUB_SHARE = 0.25  # Qualifying payroll share eligible for cash subsidy
ETA_CIT_MIN = 3.0  # Revealed-preference domestic CIT semi-elasticity lower bound
ETA_CIT_MAX = 8.0  # Revealed-preference domestic CIT semi-elasticity upper bound
BASE_MULT_MIN = 0.50
BASE_MULT_MAX = 1.50
# How profit answers a country's own rate change (docs/PROFIT_CONSERVATION.md). "published" creates world profit.
BASE_RESPONSES = {"published": 0, "conserved": 1, "off": 2}
MAX_PROFIT_SHIFT = 0.45
MAX_SUBST_SHIFT = 0.35

# Sovereign action box bounds (PREREG_V1)
CIT_MIN, CIT_MAX = 0.00, 0.35
QRTC_MIN, QRTC_MAX = 0.00, 0.15
SUB_MIN, SUB_MAX = 0.00, 0.05


@dataclass
class CSRPopulation:
    n_mnes: int
    n_jur: int
    n_cells: int
    mne_indptr: np.ndarray     # (N+1,) int32
    upe_jur: np.ndarray        # (N,) int32
    jur_idx: np.ndarray        # (M,) int32
    weight: np.ndarray         # (M,) float64
    is_pos: np.ndarray         # (M,) uint8
    profit0: np.ndarray        # (M,) float64
    tax0: np.ndarray           # (M,) float64
    rate0: np.ndarray          # (M,) float64  effective local rate = tax0 / profit0 on pos cells
    rev0: np.ndarray           # (M,) float64
    emp0: np.ndarray           # (M,) float64
    assets0: np.ndarray        # (M,) float64
    payroll0: np.ndarray       # (M,) float64
    # Inverted CSR index: jurisdiction -> unique MNE IDs with active cell or UPE in j
    jur_mne_indptr: np.ndarray # (J+1,) int32
    jur_mne_ids: np.ndarray    # (K,) int32
    # Jurisdiction baseline vectors
    iso3: list[str]
    group: list[str]
    cit0: np.ndarray           # (J,) float64
    qdmtt0: np.ndarray         # (J,) float64 (0/1)
    has_iir: np.ndarray        # (J,) uint8
    has_utpr: np.ndarray       # (J,) uint8
    wages: np.ndarray          # (J,) float64
    eta_cit: np.ndarray        # (J,) float64 revealed-preference domestic CIT semi-elasticity
    # Art. 4.1.5: False = every group elects the Excess Negative Tax Expense carry-forward, so no top-up in a loss year
    charge_loss_topup: bool = False
    base_response: str = "published"  # a key of BASE_RESPONSES


@dataclass
class PolicyProfile:
    cit: np.ndarray       # (J,) float64 in [0, 0.35]
    qdmtt: np.ndarray     # (J,) float64 in {0, 1} (or [0, 1] during relaxation)
    qrtc: np.ndarray      # (J,) float64 in [0, 0.15]
    subsidy: np.ndarray   # (J,) float64 in [0, 0.05]

    def copy(self) -> "PolicyProfile":
        return PolicyProfile(
            self.cit.copy(),
            self.qdmtt.copy(),
            self.qrtc.copy(),
            self.subsidy.copy(),
        )


def _build_inverted_jur_index(
    n_mnes: int,
    n_jur: int,
    mne_indptr: np.ndarray,
    upe_jur: np.ndarray,
    jur_idx: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Build deterministic inverted CSR mapping j -> sorted unique MNE ids."""
    # Expand (jur, mne) pairs from cells
    lens = np.diff(mne_indptr)
    cell_mne = np.repeat(np.arange(n_mnes, dtype=np.int32), lens)
    # Include UPE jurisdiction explicitly so UPE IIR attribution is always covered
    all_j = np.concatenate([jur_idx.astype(np.int64, copy=False), upe_jur.astype(np.int64, copy=False)])
    all_m = np.concatenate([cell_mne.astype(np.int64, copy=False), np.arange(n_mnes, dtype=np.int64)])
    # Encode as unique key = j * n_mnes + m, sort, deduplicate
    keys = all_j * np.int64(n_mnes) + all_m
    uniq = np.unique(keys)
    u_j = (uniq // np.int64(n_mnes)).astype(np.int32)
    u_m = (uniq % np.int64(n_mnes)).astype(np.int32)
    counts = np.bincount(u_j, minlength=n_jur).astype(np.int32)
    indptr = np.zeros(n_jur + 1, dtype=np.int32)
    indptr[1:] = np.cumsum(counts)
    return indptr, u_m


def load_csr_population(
    panel_path: Path = PANEL_PATH,
    pop_path: Path = POP_PATH,
) -> CSRPopulation:
    panel = pd.read_parquet(panel_path).sort_values("jur_idx").reset_index(drop=True)
    df = pd.read_parquet(pop_path).sort_values(["mne_id", "jur_idx"]).reset_index(drop=True)

    n_jur = len(panel)
    mne_id = df["mne_id"].to_numpy(dtype=np.int32)
    n_mnes = int(mne_id.max()) + 1
    counts = np.bincount(mne_id, minlength=n_mnes).astype(np.int32)
    mne_indptr = np.zeros(n_mnes + 1, dtype=np.int32)
    mne_indptr[1:] = np.cumsum(counts)

    # First occurrence per MNE gives upe_jur_idx
    upe_all = df["upe_jur_idx"].to_numpy(dtype=np.int32)
    upe_jur = upe_all[mne_indptr[:-1]].copy()

    jur_idx = df["jur_idx"].to_numpy(dtype=np.int32)
    is_pos = df["is_pos_profit"].to_numpy(dtype=np.uint8)
    profit0 = df["profit_usd"].to_numpy(dtype=np.float64)
    tax0 = df["tax_accrued_usd"].to_numpy(dtype=np.float64)
    rate0 = np.where((is_pos != 0) & (profit0 > 0.0), np.clip(tax0 / np.maximum(profit0, 1.0), 0.0, 0.60), 0.0)
    weight_arr = df["weight"].to_numpy(dtype=np.float64)
    cit0_arr = np.clip(panel["statutory_cit"].to_numpy(dtype=np.float64), CIT_MIN, CIT_MAX)

    # Revealed-preference per-jurisdiction domestic CIT semi-elasticity: eta_j = clip(1 / r0_mean_j, 3, 8)
    eta_cit = np.empty(n_jur, dtype=np.float64)
    pos_mask = (is_pos != 0) & (profit0 > 0.0)
    pos_p_by_j = np.bincount(jur_idx[pos_mask], weights=(profit0[pos_mask] * weight_arr[pos_mask]), minlength=n_jur)
    pos_t_by_j = np.bincount(jur_idx[pos_mask], weights=(tax0[pos_mask] * weight_arr[pos_mask]), minlength=n_jur)
    for j in range(n_jur):
        r0_mean = (pos_t_by_j[j] / pos_p_by_j[j]) if pos_p_by_j[j] > 0.0 else float(cit0_arr[j])
        eta_cit[j] = float(np.clip(1.0 / max(r0_mean, 0.125), ETA_CIT_MIN, ETA_CIT_MAX))

    jur_mne_indptr, jur_mne_ids = _build_inverted_jur_index(n_mnes, n_jur, mne_indptr, upe_jur, jur_idx)

    return CSRPopulation(
        n_mnes=n_mnes,
        n_jur=n_jur,
        n_cells=len(df),
        mne_indptr=mne_indptr,
        upe_jur=upe_jur,
        jur_idx=jur_idx,
        weight=weight_arr,
        is_pos=is_pos,
        profit0=profit0,
        tax0=tax0,
        rate0=rate0,
        rev0=df["revenue_usd"].to_numpy(dtype=np.float64),
        emp0=df["employees"].to_numpy(dtype=np.float64),
        assets0=df["tangible_assets_usd"].to_numpy(dtype=np.float64),
        payroll0=df["payroll_est_usd"].to_numpy(dtype=np.float64),
        jur_mne_indptr=jur_mne_indptr,
        jur_mne_ids=jur_mne_ids,
        iso3=list(panel["iso3"]),
        group=list(panel["group"]),
        cit0=cit0_arr,
        qdmtt0=panel["has_qdmtt"].to_numpy(dtype=np.float64),
        has_iir=panel["has_iir"].to_numpy(dtype=np.uint8),
        has_utpr=panel["has_utpr"].to_numpy(dtype=np.uint8),
        wages=panel["avg_wage_usd"].to_numpy(dtype=np.float64),
        eta_cit=eta_cit,
    )


def build_subsample_csr(pop: CSRPopulation, stride: int = 10) -> CSRPopulation:
    """Deterministic stratified subsample (every `stride`-th MNE) with rescaled weight."""
    keep_mnes = np.arange(0, pop.n_mnes, stride, dtype=np.int32)
    n_sub = len(keep_mnes)
    starts = pop.mne_indptr[keep_mnes]
    ends = pop.mne_indptr[keep_mnes + 1]
    lens = ends - starts
    total_m = int(lens.sum())

    idx = np.empty(total_m, dtype=np.int32)
    indptr = np.zeros(n_sub + 1, dtype=np.int32)
    indptr[1:] = np.cumsum(lens)
    cur = 0
    for s, e in zip(starts, ends):
        ln = e - s
        idx[cur : cur + ln] = np.arange(s, e, dtype=np.int32)
        cur += ln

    upe_sub = pop.upe_jur[keep_mnes].copy()
    jur_sub = pop.jur_idx[idx].copy()
    jur_mne_indptr, jur_mne_ids = _build_inverted_jur_index(n_sub, pop.n_jur, indptr, upe_sub, jur_sub)

    scale_w = float(pop.n_mnes) / float(n_sub)
    return CSRPopulation(
        n_mnes=n_sub,
        n_jur=pop.n_jur,
        n_cells=total_m,
        mne_indptr=indptr,
        upe_jur=upe_sub,
        jur_idx=jur_sub,
        weight=pop.weight[idx] * scale_w,
        is_pos=pop.is_pos[idx].copy(),
        profit0=pop.profit0[idx].copy(),
        tax0=pop.tax0[idx].copy(),
        rate0=pop.rate0[idx].copy(),
        rev0=pop.rev0[idx].copy(),
        emp0=pop.emp0[idx].copy(),
        assets0=pop.assets0[idx].copy(),
        payroll0=pop.payroll0[idx].copy(),
        jur_mne_indptr=jur_mne_indptr,
        jur_mne_ids=jur_mne_ids,
        iso3=list(pop.iso3),
        group=list(pop.group),
        cit0=pop.cit0.copy(),
        qdmtt0=pop.qdmtt0.copy(),
        has_iir=pop.has_iir.copy(),
        has_utpr=pop.has_utpr.copy(),
        wages=pop.wages.copy(),
        eta_cit=pop.eta_cit.copy(),
        charge_loss_topup=pop.charge_loss_topup,
        base_response=pop.base_response,
    )


def baseline_policy(pop: CSRPopulation) -> PolicyProfile:
    return PolicyProfile(
        cit=pop.cit0.copy(),
        qdmtt=pop.qdmtt0.copy(),
        qrtc=np.zeros(pop.n_jur, dtype=np.float64),
        subsidy=np.zeros(pop.n_jur, dtype=np.float64),
    )


@njit(cache=False)
def _softplus(x: float, beta: float) -> float:
    if beta <= 0.0:
        return x if x > 0.0 else 0.0
    bx = beta * x
    if bx > 30.0:
        return x
    if bx < -30.0:
        return 0.0
    return np.log1p(np.exp(bx)) / beta


@njit(cache=False)
def _eval_one_mne_to_arrays(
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
    smooth_beta: float,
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
) -> tuple[int, int, float]:
    """Compute exact per-cell metrics for MNE i. Returns (k, u_j, iir_pool_weighted)."""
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

    if behavioral_br and base_mode == 1 and tot_pos_p0 > 0.0:  # hold the group's profit total fixed
        fix = sum_own_p0 / tot_pos_p0
        for t in range(k):
            if loc_p[t] > 0.0:
                loc_p[t] *= fix
        tot_pos_p0 = sum_own_p0

    # Inner Corporate Best-Response (1st-order KKT closed form)
    if behavioral_br:
        # 1. QRTC uptake & exact Art. 3.2.4 statutory net EMTR
        for t in range(k):
            j = loc_j[t]
            p0 = loc_p[t]
            qr = qrtc[j]
            q_eff = 0.0
            if p0 > 0.0 and qr > 0.0:
                sb_t0 = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
                sbie_frac0 = sb_t0 / max(p0 * (1.0 + qr), 1.0)
                if sbie_frac0 > 1.0:
                    sbie_frac0 = 1.0
                clawback = 0.15 * (1.0 - sbie_frac0) if (globe_enabled and loc_r[t] < 0.15 * (1.0 + qr)) else 0.0
                marginal_benefit = qr * (1.0 - clawback)
                u = marginal_benefit / max(kappa_qrtc, 1e-4)
                if u > 1.0:
                    u = 1.0
                q_eff = u * qr
                loc_qrtc[t] = q_eff * p0

            if p0 > 0.0 and globe_enabled:
                etr_q = loc_r[t] / (1.0 + q_eff)
                sb_t = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
                sbie_frac = sb_t / max(p0 * (1.0 + q_eff), 1.0)
                if sbie_frac > 1.0:
                    sbie_frac = 1.0
                gap_q = 0.15 - etr_q
                tu_rate = (gap_q if gap_q > 0.0 else 0.0) * (1.0 + q_eff) * (1.0 - sbie_frac)
                loc_emtr[t] = loc_r[t] + tu_rate - q_eff
            else:
                loc_emtr[t] = loc_r[t] - q_eff

        # 2. Group-conserved mobile profit reallocation / blending (capitalized adjustment cost + smooth tanh)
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

        # 3. Group-conserved SBIE payroll & tangible asset relocation (capitalized cost + active-SBIE margin + smooth tanh)
        if k > 1 and (tot_pay0 > 0.0 or tot_ast0 > 0.0):
            c_pay = max(kappa_pay / DELTA_K, 1e-3)
            c_ast = max(kappa_ast / DELTA_K, 1e-3)
            mean_pay_inc = 0.0
            mean_ast_inc = 0.0
            for t in range(k):
                j = loc_j[t]
                gap = 0.0
                if globe_enabled and loc_p[t] > 0.0:
                    gi_now = loc_p[t] + loc_qrtc[t]
                    sb_now = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
                    denom_m = max(0.05 * gi_now, 1.0)
                    sbie_margin = (gi_now - sb_now) / denom_m
                    if sbie_margin < 0.0:
                        sbie_margin = 0.0
                    elif sbie_margin > 1.0:
                        sbie_margin = 1.0
                    etr_now = (loc_p[t] * loc_r[t] / gi_now) if gi_now > 0.0 else 0.0
                    gap_raw = 0.15 - etr_now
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

    # Annualized qualifying subsidy outlay (stock-to-flow scaled) + UTPR substance denominators
    tot_utpr_emp = 0.0
    tot_utpr_tan = 0.0
    for t in range(k):
        j = loc_j[t]
        sub_base = PAYROLL_SUB_SHARE * loc_pay[t] + DELTA_K * loc_ast[t]
        loc_sub[t] = subsidy[j] * sub_base
        if globe_enabled and has_utpr[j] != 0:
            w_j = wages[j] * wage_scale
            emp_new = (loc_pay[t] / w_j) if w_j > 0.0 else 0.0
            tot_utpr_emp += emp_new
            tot_utpr_tan += loc_ast[t]

    # Exact GloBE Charging Cascade (QDMTT -> IIR -> UTPR)
    residual_pool = 0.0
    iir_weighted = 0.0
    for t in range(k):
        idx = s + t
        j = loc_j[t]
        w = weight[idx]
        p = loc_p[t]
        q_amt = loc_qrtc[t]

        if is_pos[idx] != 0 and p > 0.0:
            ct = p * loc_r[t]
        else:
            ct = tax0[idx]
        loc_ct[t] = ct

        jur_tu = 0.0
        if globe_enabled and is_pos[idx] != 0 and p > 0.0:
            gi = p + q_amt  # Art. 3.2.4: QRTC added to GloBE Income denominator
            sb = loc_pay[t] * payroll_rate + loc_ast[t] * tangible_rate
            dm_ok = (rev0[idx] < 10_000_000.0) and (gi < 1_000_000.0)
            if not dm_ok:
                etr_val = ct / gi
                tu_pct = _softplus(0.15 - etr_val, smooth_beta) if smooth_beta > 0.0 else (0.15 - etr_val if etr_val < 0.15 else 0.0)
                ep = _softplus(gi - sb, smooth_beta / 1e6 if smooth_beta > 0.0 else 0.0) if smooth_beta > 0.0 else (gi - sb if gi > sb else 0.0)
                jur_tu = tu_pct * ep
        elif globe_enabled and charge_loss and p < 0.0 and ct < 0.15 * p and not rev0[idx] < 10_000_000.0:
            jur_tu = 0.15 * p - ct  # Art. 4.1.5 additional top-up when the carry-forward is not elected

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

    return k, u_j, iir_weighted


@njit(parallel=True, cache=False)
def _evaluate_csr_kernel(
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
    smooth_beta: float,
    n_jur: int,
) -> np.ndarray:
    """Return matrix (11, n_jur)."""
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

        for i in range(i_start, i_end):
            k, u_j, iir_w = _eval_one_mne_to_arrays(
                i, mne_indptr, upe_jur, jur_idx, weight, is_pos, profit0, tax0, charge_loss, base_mode, rate0, rev0,
                assets0, payroll0, cit0, has_iir, has_utpr, wages, eta_cit,
                cit, qdmtt, qrtc, subsidy,
                globe_enabled, behavioral_br, kappa_pay, kappa_ast, kappa_qrtc, kappa_blend,
                wage_scale, payroll_rate, tangible_rate, utpr_sh_yr, smooth_beta,
                loc_j, loc_p, loc_r, loc_pay, loc_ast, loc_qrtc, loc_sub,
                loc_dp, loc_dl, loc_dk, loc_emtr, loc_ct, loc_qd, loc_utpr,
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
def _evaluate_single_jur_kernel(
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
    smooth_beta: float,
    n_jur: int,
) -> float:
    """Exact welfare_U[target_j] computed exclusively over MNEs present in target_j."""
    j_start = jur_mne_indptr[target_j]
    j_end = jur_mne_indptr[target_j + 1]
    n_rel = j_end - j_start
    if n_rel <= 0:
        return 0.0

    n_chunks = 10
    buf = np.zeros((n_chunks, 8), dtype=np.float64)
    # 0: ct, 1: qd, 2: iir, 3: utpr, 4: qrtc, 5: sub, 6: dl, 7: dk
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

        for m_pos in range(p_start, p_end):
            i = jur_mne_ids[m_pos]
            k, u_j, iir_w = _eval_one_mne_to_arrays(
                i, mne_indptr, upe_jur, jur_idx, weight, is_pos, profit0, tax0, charge_loss, base_mode, rate0, rev0,
                assets0, payroll0, cit0, has_iir, has_utpr, wages, eta_cit,
                cit, qdmtt, qrtc, subsidy,
                globe_enabled, behavioral_br, kappa_pay, kappa_ast, kappa_qrtc, kappa_blend,
                wage_scale, payroll_rate, tangible_rate, utpr_sh_yr, smooth_beta,
                loc_j, loc_p, loc_r, loc_pay, loc_ast, loc_qrtc, loc_sub,
                loc_dp, loc_dl, loc_dk, loc_emtr, loc_ct, loc_qd, loc_utpr,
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
    net_rev = ct + qd + iir + utpr - qr - sb
    return net_rev + lam * (dl + DELTA_K * dk)


def evaluate_game(
    pop: CSRPopulation,
    policy: PolicyProfile,
    *,
    globe_enabled: bool = True,
    behavioral_br: bool = True,
    kappa: tuple[float, float, float, float] = FRICTION_REGIMES["central"],
    lam: float = 0.25,
    wage_scale: float = 1.0,
    fiscal_year: int = 2024,
    apply_utpr_safe_harbour: bool = True,
    smooth_beta: float = 0.0,
) -> dict[str, np.ndarray]:
    pr_dec, ar_dec = sbie_rates(fiscal_year)
    utpr_sh_yr = apply_utpr_safe_harbour and (2024 <= fiscal_year <= 2026)
    mat = _evaluate_csr_kernel(
        pop.mne_indptr, pop.upe_jur, pop.jur_idx, pop.weight, pop.is_pos,
        pop.profit0, pop.tax0, pop.charge_loss_topup, BASE_RESPONSES[pop.base_response], pop.rate0, pop.rev0, pop.assets0, pop.payroll0,
        pop.cit0, pop.has_iir, pop.has_utpr, pop.wages, pop.eta_cit,
        np.ascontiguousarray(policy.cit, dtype=np.float64),
        np.ascontiguousarray(policy.qdmtt, dtype=np.float64),
        np.ascontiguousarray(policy.qrtc, dtype=np.float64),
        np.ascontiguousarray(policy.subsidy, dtype=np.float64),
        bool(globe_enabled), bool(behavioral_br),
        float(kappa[0]), float(kappa[1]), float(kappa[2]), float(kappa[3]),
        float(lam), float(wage_scale), float(pr_dec), float(ar_dec),
        bool(utpr_sh_yr), float(smooth_beta), int(pop.n_jur),
    )
    keys = (
        "local_cit", "qdmtt_rev", "iir_rev", "utpr_rev", "qrtc_outlay",
        "subsidy_outlay", "net_tax_rev", "profit_total", "delta_payroll",
        "delta_assets", "welfare_U",
    )
    return dict(zip(keys, mat))


def evaluate_single_jur_welfare_csr(
    pop: CSRPopulation,
    policy: PolicyProfile,
    target_j: int,
    *,
    globe_enabled: bool = True,
    behavioral_br: bool = True,
    kappa: tuple[float, float, float, float] = FRICTION_REGIMES["central"],
    lam: float = 0.25,
    wage_scale: float = 1.0,
    fiscal_year: int = 2024,
    apply_utpr_safe_harbour: bool = True,
    smooth_beta: float = 0.0,
) -> float:
    """Exact single-jurisdiction welfare using inverted CSR index (~9x faster than full eval)."""
    pr_dec, ar_dec = sbie_rates(fiscal_year)
    utpr_sh_yr = apply_utpr_safe_harbour and (2024 <= fiscal_year <= 2026)
    return float(
        _evaluate_single_jur_kernel(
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
            float(lam), float(wage_scale), float(pr_dec), float(ar_dec),
            bool(utpr_sh_yr), float(smooth_beta), int(pop.n_jur),
        )
    )


def summarize_by_group(pop: CSRPopulation, res: dict[str, np.ndarray]) -> dict[str, dict[str, float]]:
    groups = ("DEVELOPED_HUB", "CONDUIT_HAVEN", "DEVELOPING_MARKET")
    g_arr = np.array(pop.group)
    out: dict[str, dict[str, float]] = {}
    for g in groups:
        m = g_arr == g
        out[g] = {
            "net_tax_rev_b": round(float(res["net_tax_rev"][m].sum()) / 1e9, 3),
            "local_cit_b": round(float(res["local_cit"][m].sum()) / 1e9, 3),
            "topup_rev_b": round(float((res["qdmtt_rev"][m] + res["iir_rev"][m] + res["utpr_rev"][m]).sum()) / 1e9, 3),
            "qrtc_outlay_b": round(float(res["qrtc_outlay"][m].sum()) / 1e9, 3),
            "subsidy_outlay_b": round(float(res["subsidy_outlay"][m].sum()) / 1e9, 3),
            "profit_total_b": round(float(res["profit_total"][m].sum()) / 1e9, 3),
            "delta_payroll_b": round(float(res["delta_payroll"][m].sum()) / 1e9, 3),
            "delta_assets_b": round(float(res["delta_assets"][m].sum()) / 1e9, 3),
        }
    return out
