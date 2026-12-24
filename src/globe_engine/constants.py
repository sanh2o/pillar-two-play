"""Statutory constants, schedules, and citation map for OECD Pillar Two (GloBE).

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from decimal import Decimal

MINIMUM_RATE = Decimal("0.15")
REVENUE_THRESHOLD_EUR = Decimal("750000000")
DE_MINIMIS_REVENUE_EUR = Decimal("10000000")
DE_MINIMIS_INCOME_EUR = Decimal("1000000")
DTL_RECAPTURE_YEARS = 5
POPE_THIRD_PARTY_THRESHOLD = Decimal("0.20")
MOCE_MAX_UPE_OWNERSHIP = Decimal("0.30")
PORTFOLIO_THRESHOLD = Decimal("0.10")
SHIPPING_ANCILLARY_CAP = Decimal("0.50")
UTPR_SAFE_HARBOUR_MIN_CIT = Decimal("0.20")
UTPR_PAYROLL_WEIGHT = Decimal("0.50")
UTPR_ASSET_WEIGHT = Decimal("0.50")
GRACE_PERIOD_DTA_CAP = Decimal("0.20")
ZERO = Decimal("0")
ONE = Decimal("1")

# OECD Model Rules Art. 9.2.1 & Art. 9.2.2 transitional SBIE carve-out rates (2023-2033+)
SBIE_PAYROLL_SCHEDULE: dict[int, Decimal] = {
    2023: Decimal("0.100"),
    2024: Decimal("0.098"),
    2025: Decimal("0.096"),
    2026: Decimal("0.094"),
    2027: Decimal("0.092"),
    2028: Decimal("0.090"),
    2029: Decimal("0.082"),
    2030: Decimal("0.074"),
    2031: Decimal("0.066"),
    2032: Decimal("0.058"),
    2033: Decimal("0.050"),
}

SBIE_TANGIBLE_SCHEDULE: dict[int, Decimal] = {
    2023: Decimal("0.080"),
    2024: Decimal("0.078"),
    2025: Decimal("0.076"),
    2026: Decimal("0.074"),
    2027: Decimal("0.072"),
    2028: Decimal("0.070"),
    2029: Decimal("0.066"),
    2030: Decimal("0.062"),
    2031: Decimal("0.058"),
    2032: Decimal("0.054"),
    2033: Decimal("0.050"),
}

# Dec 2022 Safe Harbours AG — Transitional CbCR Safe Harbour Simplified ETR thresholds
CBCR_SAFE_HARBOUR_ETR_SCHEDULE: dict[int, Decimal] = {
    2023: Decimal("0.15"),
    2024: Decimal("0.15"),
    2025: Decimal("0.16"),
    2026: Decimal("0.17"),
}


def sbie_rates(fiscal_year: int) -> tuple[Decimal, Decimal]:
    """Return (payroll_rate, tangible_asset_rate) for the given Fiscal Year."""
    if fiscal_year < 2023:
        return SBIE_PAYROLL_SCHEDULE[2023], SBIE_TANGIBLE_SCHEDULE[2023]
    if fiscal_year >= 2033:
        return SBIE_PAYROLL_SCHEDULE[2033], SBIE_TANGIBLE_SCHEDULE[2033]
    return SBIE_PAYROLL_SCHEDULE[fiscal_year], SBIE_TANGIBLE_SCHEDULE[fiscal_year]


def cbcr_sh_etr_threshold(fiscal_year: int) -> Decimal | None:
    """Return Transitional CbCR Safe Harbour Simplified ETR threshold, or None after 2026."""
    if fiscal_year in CBCR_SAFE_HARBOUR_ETR_SCHEDULE:
        return CBCR_SAFE_HARBOUR_ETR_SCHEDULE[fiscal_year]
    return None


# Rule ID -> exact OECD Model Rules / EU Directive 2022/2523 / Administrative Guidance citation
CITATIONS: dict[str, dict[str, str]] = {
    "SCOPE_750M": {
        "oecd": "GloBE Model Rules Art. 1.1.1",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 2(1)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "IIR_UPE": {
        "oecd": "GloBE Model Rules Art. 2.1.1",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 5",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "IIR_IPE": {
        "oecd": "GloBE Model Rules Art. 2.1.2–2.1.3",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 6",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "IIR_POPE": {
        "oecd": "GloBE Model Rules Art. 2.1.4–2.1.5",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 7",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "IIR_INCLUSION_RATIO": {
        "oecd": "GloBE Model Rules Art. 2.2.1–2.2.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 9",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "IIR_OFFSET": {
        "oecd": "GloBE Model Rules Art. 2.3.1–2.3.2",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 10",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "UTPR_CASH_TAX": {
        "oecd": "GloBE Model Rules Art. 2.4.1–2.4.2",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 12–13",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "UTPR_AMOUNT": {
        "oecd": "GloBE Model Rules Art. 2.5.1–2.5.3",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 14(1)–(4)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "UTPR_ALLOCATION": {
        "oecd": "GloBE Model Rules Art. 2.6.1–2.6.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 14(5)–(8)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "UTPR_SAFE_HARBOUR": {
        "oecd": "Transitional UTPR Safe Harbour",
        "eu_dir": "Commission / Inclusive Framework Guidance",
        "ag": "OECD Administrative Guidance (Jul 2023)",
    },
    "FANIL": {
        "oecd": "GloBE Model Rules Art. 3.1.2",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 15",
        "ag": "OECD Administrative Guidance (Feb 2023)",
    },
    "EXCLUDED_DIVIDEND": {
        "oecd": "GloBE Model Rules Art. 3.2.1(b)",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(2)(b)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "EXCLUDED_EQUITY_GL": {
        "oecd": "GloBE Model Rules Art. 3.2.1(c)",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(2)(c)",
        "ag": "OECD Administrative Guidance (Feb 2023)",
    },
    "ASYMMETRIC_FX": {
        "oecd": "GloBE Model Rules Art. 3.2.1(f)",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(2)(f)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "PENSION_ADJ": {
        "oecd": "GloBE Model Rules Art. 3.2.1(i)",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(2)(i)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "ARMS_LENGTH": {
        "oecd": "GloBE Model Rules Art. 3.2.3",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(4)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "QRTC_MTTC": {
        "oecd": "GloBE Model Rules Art. 3.2.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(5)",
        "ag": "OECD Administrative Guidance (Jul 2023 — MTTCs)",
    },
    "ASSET_GAIN_SPREAD": {
        "oecd": "GloBE Model Rules Art. 3.2.6",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(7)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "INTRAGROUP_FINANCING": {
        "oecd": "GloBE Model Rules Art. 3.2.7",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 16(8)",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "SHIPPING_EXCLUSION": {
        "oecd": "GloBE Model Rules Art. 3.3.1 & Art. 3.3.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 17",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "NON_REFUNDABLE_CREDIT": {
        "oecd": "GloBE Model Rules Art. 4.1.3(b) & Art. 4.4.1(e)",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 21(3)(b)",
        "ag": "OECD Administrative Guidance (Jul 2023)",
    },
    "ADDITIONAL_TOPUP_LOSS": {
        "oecd": "GloBE Model Rules Art. 4.1.5",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 21(5)",
        "ag": "OECD Administrative Guidance (Feb 2023 — Excess Negative Tax Expense)",
    },
    "CROSS_BORDER_TAX_ALLOC": {
        "oecd": "GloBE Model Rules Art. 4.3.2 & Art. 4.3.3",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 24",
        "ag": "OECD Administrative Guidance (Feb 2023 & Dec 2023 — Blended CFC & Cross-Crediting)",
    },
    "DTL_RECAPTURE": {
        "oecd": "GloBE Model Rules Art. 4.4.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 22(5)",
        "ag": "OECD Administrative Guidance (Jun 2024 — FIFO/LIFO Aggregate DTL)",
    },
    "UNCLAIMED_ACCRUAL": {
        "oecd": "GloBE Model Rules Art. 4.4.7",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 22(7)",
        "ag": "OECD Administrative Guidance (Jun 2024)",
    },
    "ETR_AND_TOPUP": {
        "oecd": "GloBE Model Rules Art. 5.1–5.2",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 26–27",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "SBIE": {
        "oecd": "GloBE Model Rules Art. 5.3 & Art. 9.2",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 28 & Art. 48",
        "ag": "OECD Administrative Guidance (Jul 2023)",
    },
    "DE_MINIMIS": {
        "oecd": "GloBE Model Rules Art. 5.5.1–5.5.2",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 30",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "CBCR_SAFE_HARBOUR": {
        "oecd": "Transitional CbCR Safe Harbour",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 32",
        "ag": "OECD Safe Harbours AG (Dec 2022) & Dec 2023 AG",
    },
    "QDMTT": {
        "oecd": "GloBE Model Rules Art. 5.2.3 & Art. 10.1",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 11",
        "ag": "OECD Administrative Guidance (Feb 2023 & Jul 2023 — QDMTT SH)",
    },
    "MOCE_JV": {
        "oecd": "GloBE Model Rules Art. 5.6 & Art. 6.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 31 & Art. 36",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "FLOW_THROUGH_UPE": {
        "oecd": "GloBE Model Rules Art. 7.1.1 & Art. 7.1.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 38",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "DISTRIBUTION_TAX": {
        "oecd": "GloBE Model Rules Art. 7.3.1–7.3.4",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 40",
        "ag": "Core Model Rules (Dec 2021)",
    },
    "TRANSITION_RULES": {
        "oecd": "GloBE Model Rules Art. 9.1.1–9.1.3",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 47",
        "ag": "OECD Administrative Guidance (Jan 2025 — Art. 9.1)",
    },
    "ENTITY_DEFINITIONS": {
        "oecd": "GloBE Model Rules Art. 10.1–10.2",
        "eu_dir": "Council Directive (EU) 2022/2523 Art. 3",
        "ag": "Core Model Rules (Dec 2021)",
    },
}
