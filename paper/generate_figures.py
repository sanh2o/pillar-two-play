#!/usr/bin/env python3
"""Generate 4 publication-grade Mineral Editorial figures (.pdf + .png) from G1–G4 derived data.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DERIVED = Path(os.environ.get("P2_DATA_DIR", Path(__file__).resolve().parents[2] / "data"))
FIG_DIR = Path(__file__).resolve().parent / "figures"

# Mid-Tone Mineral Editorial palette
PALETTE = {
    "bg": "#F2EFE8",
    "ink": "#1F272D",
    "ink2": "#4C5760",
    "grid": "#D3CEC2",
    "teal": "#1A6B6D",
    "terracotta": "#C0553A",
    "amber": "#B58129",
    "sage": "#4B7957",
    "indigo": "#445B7E",
}


def _style_ax(ax) -> None:
    ax.set_facecolor(PALETTE["bg"])
    ax.grid(axis="y", color=PALETTE["grid"], linewidth=0.7, alpha=0.85)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(PALETTE["ink2"])
    ax.tick_params(colors=PALETTE["ink"], labelsize=8.5)


def make_fig1(g3: dict) -> None:
    b = g3["baselines"]
    c = g3["core_grid"]
    labels = ["Pre-GloBE\n2023", "Static\n2024", "Corp BR\nCentral", "Nash\nLow κ", "Nash\nCentral κ", "Nash\nHigh κ", "Nash\n2033"]
    recs = [
        b["pre_globe_2024"]["metrics"],
        b["static_globe_2024"]["metrics"],
        b["corp_br_central_2024"]["metrics"],
        c["low_lam0.25_fy2024"]["metrics"],
        c["central_lam0.25_fy2024"]["metrics"],
        c["high_lam0.25_fy2024"]["metrics"],
        c["central_lam0.25_fy2033"]["metrics"],
    ]
    cit = np.array([r["local_cit_b"] for r in recs])
    tu = np.array([r["total_topup_b"] for r in recs])
    outlay = np.array([r["qrtc_outlay_b"] + r["subsidy_outlay_b"] for r in recs])
    net = np.array([r["net_tax_rev_b"] for r in recs])

    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(7.6, 3.8), dpi=240)
    fig.patch.set_facecolor("white")
    _style_ax(ax)
    ax.bar(x, cit, width=0.58, color=PALETTE["indigo"], label="Local CIT")
    ax.bar(x, tu, width=0.58, bottom=cit, color=PALETTE["teal"], label="GloBE Top-Up (QDMTT/IIR/UTPR)")
    ax.bar(x, -outlay, width=0.58, color=PALETTE["terracotta"], label="QRTC + Subsidy Outlay")
    ax.scatter(x, net, color=PALETTE["ink"], s=28, zorder=5, label="Net Tax Revenue")
    ax.axhline(0, color=PALETTE["ink2"], linewidth=0.9)
    for xi, ni in zip(x, net):
        ax.annotate(f"${ni:,.0f}B", (xi, ni), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7, color=PALETTE["ink"])
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("USD Billions ($B)", fontsize=9, color=PALETTE["ink"])
    ax.set_ylim(-140, 2320)
    ax.set_title("Global Corporate Tax Revenue Decomposition (N = 250,000 MNEs, λ = 0.25)", fontsize=10, color=PALETTE["ink"], fontweight="bold", pad=10)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.30), ncol=4, frameon=False, fontsize=7.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_equilibrium_comparison.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig1_equilibrium_comparison.png", bbox_inches="tight")
    plt.close(fig)


def make_fig2(g3: dict, sobol: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 3.3), dpi=240)
    fig.patch.set_facecolor("white")

    # Left: country-group relative revenue shift
    pre_g = g3["baselines"]["pre_globe_2024"]["groups"]
    eq_g = g3["core_grid"]["central_lam0.25_fy2024"]["groups"]
    groups = ["DEVELOPED_HUB", "CONDUIT_HAVEN", "DEVELOPING_MARKET"]
    short = ["Developed\nHubs (22)", "Conduit\nHavens (13)", "Developing\nMarkets (20)"]
    pre_v = [pre_g[g]["net_tax_rev_b"] for g in groups]
    eq_v = [eq_g[g]["net_tax_rev_b"] for g in groups]
    x = np.arange(3)
    _style_ax(ax1)
    ax1.bar(x - 0.19, pre_v, width=0.36, color=PALETTE["amber"], label="Pre-GloBE 2023")
    ax1.bar(x + 0.19, eq_v, width=0.36, color=PALETTE["teal"], label="Central Nash 2024")
    for xi, p0, p1 in zip(x, pre_v, eq_v):
        pct = (p1 - p0) / p0 * 100.0
        ax1.annotate(f"{pct:+.1f}%", (xi + 0.19, p1), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=7.5, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(short, fontsize=8)
    ax1.set_ylabel("Net Tax Revenue ($B)", fontsize=9)
    ax1.set_title("Country-Group Revenue Shift", fontsize=9.5, fontweight="bold")
    ax1.legend(frameon=False, fontsize=7.5, loc="upper right")

    # Right: Sobol histogram of net tax revenue
    _style_ax(ax2)
    vals = sobol["net_tax_rev_b"].to_numpy()
    ax2.hist(vals, bins=16, color=PALETTE["indigo"], alpha=0.82, edgecolor="white", linewidth=0.5)
    med = float(np.median(vals))
    ax2.axvline(med, color=PALETTE["terracotta"], linestyle="--", linewidth=1.6, label=f"Median: ${med:,.1f}B")
    ax2.set_xlabel("Equilibrium Net Tax Revenue ($B)", fontsize=9)
    ax2.set_ylabel("Sobol Draws (n = 128)", fontsize=9)
    ax2.set_title("128-Point Sobol Sensitivity", fontsize=9.5, fontweight="bold")
    ax2.legend(frameon=False, fontsize=7.5)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_sobol_and_groups.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig2_sobol_and_groups.png", bbox_inches="tight")
    plt.close(fig)


def make_fig3() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 3.2), dpi=240)
    fig.patch.set_facecolor("white")

    # Left: De Minimis €1M cliff vs smooth taper
    gi = np.linspace(0.6e6, 1.8e6, 240)
    hard = np.where(gi < 1.0e6, 0.0, 0.15 * gi) / 1e3
    smooth = 0.15 * gi * np.minimum(1.0, gi / 2.0e6) / 1e3
    _style_ax(ax1)
    ax1.plot(gi / 1e6, hard, color=PALETTE["terracotta"], linewidth=2.0, label="Enacted Art. 5.5 Cliff")
    ax1.plot(gi / 1e6, smooth, color=PALETTE["teal"], linewidth=2.0, linestyle="--", label="Smooth Lipschitz Taper")
    ax1.axvline(1.0, color=PALETTE["ink2"], linestyle=":", linewidth=1.0)
    ax1.annotate("+$150k jump\nat €1.0M", xy=(1.0, 150), xytext=(1.12, 65), fontsize=7.2,
                 arrowprops=dict(arrowstyle="->", color=PALETTE["terracotta"], lw=0.9), color=PALETTE["terracotta"])
    ax1.set_xlabel("Affiliate GloBE Income ($M, rev ≥ €10M)", fontsize=8.5)
    ax1.set_ylabel("Top-Up Tax ($k)", fontsize=8.5)
    ax1.set_title("De Minimis Statutory Cliff", fontsize=9.5, fontweight="bold")
    ax1.legend(frameon=False, fontsize=7.5, loc="upper left")

    # Right: QRTC vs Non-Refundable net benefit retention
    tax_r = np.linspace(0.0, 0.20, 100)
    q_amt = 0.05
    ret_qrtc = np.zeros_like(tax_r)
    ret_nonref = np.zeros_like(tax_r)
    for i, r in enumerate(tax_r):
        tu0 = max(0.0, 0.15 - r)
        tu_q = max(0.0, 0.15 - r / (1.0 + q_amt)) * (1.0 + q_amt)
        tu_n = max(0.0, 0.15 - max(0.0, r - q_amt))
        ret_qrtc[i] = (q_amt - (tu_q - tu0)) / q_amt * 100.0
        ret_nonref[i] = (q_amt - (tu_n - tu0)) / q_amt * 100.0
    _style_ax(ax2)
    ax2.plot(tax_r * 100, ret_qrtc, color=PALETTE["teal"], linewidth=2.1, label="QRTC (Art. 3.2.4)")
    ax2.plot(tax_r * 100, ret_nonref, color=PALETTE["terracotta"], linewidth=2.1, linestyle="--", label="Non-Refundable (Art. 4.1.3)")
    ax2.set_xlabel("Pre-Credit Local ETR (%)", fontsize=8.5)
    ax2.set_ylabel("Net Credit Value Retained (%)", fontsize=8.5)
    ax2.set_title("QRTC vs. Non-Refundable Asymmetry", fontsize=9.5, fontweight="bold")
    ax2.set_ylim(-5, 112)
    ax2.legend(frameon=False, fontsize=7.5, loc="lower right")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_cliffs_and_qrtc.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig3_cliffs_and_qrtc.png", bbox_inches="tight")
    plt.close(fig)


def make_fig4(g4: dict) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=240)
    fig.patch.set_facecolor("white")
    _style_ax(ax)

    frontier = g4["m6_pareto_frontier"]
    named = g4["named_central"]

    for p in frontier:
        ax.scatter(
            p["n_clauses"], p["nash_rev_retained_pct"],
            s=42, color=PALETTE["teal"] if p["zero_cliffs"] else PALETTE["terracotta"],
            alpha=0.55, edgecolor=PALETTE["ink"], linewidth=0.5, zorder=3,
        )

    all_y = [rec["metrics"]["nash_rev_retained_pct"] for rec in named.values()] + [p["nash_rev_retained_pct"] for p in frontier]
    ymax = max(106.0, max(all_y) + 3.0)
    ymin = min(84.0, min(all_y) - 3.0)
    ax.axvspan(2.0, 6.0, ymin=(95.0 - ymin) / (ymax - ymin), ymax=1.0, color="#DCE8DE", alpha=0.65, zorder=1)
    ax.axvline(6.0, color=PALETTE["sage"], linestyle="--", linewidth=1.0)
    ax.axhline(95.0, color=PALETTE["sage"], linestyle="--", linewidth=1.0)
    ax.text(2.2, ymax - 1.5, "H3 Target Zone\n(≤6 clauses, ≥95% rev)", fontsize=7.2, color="#2D5236", va="top")

    offsets = {
        "M1_Enacted_GloBE_2024": (-12, -13),
        "M1b_Enacted_GloBE_2033": (-12, 8),
        "M2_Symmetric_Credit_GloBE": (-14, -13),
        "M3_Zero_SBIE_Lower_Floor": (8, -6),
        "M4_Smooth_Taper_CliffFree_GloBE": (8, 5),
        "M5_Pure_Formulary_Minimum_Tax": (8, 6),
    }
    for name, rec in named.items():
        s = rec["spec"]
        m = rec["metrics"]
        zero = rec["cliffs"]["zero_cliffs"]
        ax.scatter(
            s["n_clauses"], m["nash_rev_retained_pct"],
            s=85, color=PALETTE["teal"] if zero else PALETTE["terracotta"],
            edgecolor=PALETTE["ink"], linewidth=1.0, zorder=5,
        )
        dx, dy = offsets.get(name, (6, 6))
        short_lbl = s["label"].replace(" (2024 SBIE)", " (24)").replace(" (2033 SBIE)", " (33)")
        ax.annotate(short_lbl, (s["n_clauses"], m["nash_rev_retained_pct"]),
                    textcoords="offset points", xytext=(dx, dy), fontsize=7.0, color=PALETTE["ink"])

    ax.set_xlim(2.0, 20.0)
    ax.set_ylim(ymin, ymax)
    ax.set_xlabel("Primary Statutory Clause Count (lower is simpler)", fontsize=9)
    ax.set_ylabel("Central Nash Revenue Retained vs. M1 (%)", fontsize=9)
    ax.set_title("Treaty Simplification Pareto Frontier (Full N = 250,000 Verification)", fontsize=10, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_pareto_frontier.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig4_pareto_frontier.png", bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    g3 = json.loads((DERIVED / "g3_equilibrium_results.json").read_text(encoding="utf-8"))
    g4 = json.loads((DERIVED / "g4_pareto_results.json").read_text(encoding="utf-8"))
    sobol = pd.read_csv(DERIVED / "g3_sobol_128.csv")
    make_fig1(g3)
    make_fig2(g3, sobol)
    make_fig3()
    make_fig4(g4)
    print(f"Generated 4 figures (.pdf + .png) in {FIG_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
