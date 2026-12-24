"""Typed Decimal dataclasses and enums for the GloBE statutory engine.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum

from .constants import ZERO


class EntityType(str, Enum):
    UPE = "UPE"
    IPE = "IPE"
    POPE = "POPE"
    CE = "CE"
    MOCE = "MOCE"
    JV = "JV"
    EXCLUDED = "EXCLUDED"
    FLOW_THROUGH = "FLOW_THROUGH"
    HYBRID = "HYBRID"
    REVERSE_HYBRID = "REVERSE_HYBRID"
    PE = "PE"
    INVESTMENT = "INVESTMENT"


class CreditType(str, Enum):
    QRTC = "QRTC"
    MTTC = "MTTC"
    NON_REFUNDABLE = "NON_REFUNDABLE"


@dataclass(frozen=True)
class OwnershipEdge:
    parent_id: str
    child_id: str
    share: Decimal  # Direct economic ownership share in [0, 1]
    controlling: bool = False  # True if parent holds a Controlling Interest (Art. 10.1)


@dataclass(frozen=True)
class JurisdictionRule:
    code: str
    has_qdmtt: bool = False
    qdmtt_safe_harbour: bool = False
    has_iir: bool = False
    has_utpr: bool = False
    statutory_cit_rate: Decimal = Decimal("0.20")
    has_corporate_income_tax: bool = True
    is_eligible_distribution_regime: bool = False
    utpr_carryforward_uncollected: bool = False


@dataclass(frozen=True)
class EntityInput:
    entity_id: str
    jurisdiction: str
    entity_type: EntityType = EntityType.CE
    subgroup: str = "STANDARD"  # "STANDARD", "MOCE:<id>", "JV:<id>", "INVESTMENT"
    # Income (Chapter 3)
    fanil: Decimal = ZERO
    net_taxes_expense: Decimal = ZERO  # Art. 3.2.1(a) added back
    excluded_dividends: Decimal = ZERO  # Art. 3.2.1(b) subtracted
    excluded_equity_gl: Decimal = ZERO  # Art. 3.2.1(c) subtracted (positive gain reduces GI)
    revaluation_adj: Decimal = ZERO  # Art. 3.2.1(d)
    asymmetric_fx_adj: Decimal = ZERO  # Art. 3.2.1(f) signed adjustment
    policy_disallowed_exp: Decimal = ZERO  # Art. 3.2.1(g) added back
    prior_period_error_adj: Decimal = ZERO  # Art. 3.2.1(h)
    pension_adj: Decimal = ZERO  # Art. 3.2.1(i) signed adjustment
    sbc_election_adj: Decimal = ZERO  # Art. 3.2.2
    arms_length_adj: Decimal = ZERO  # Art. 3.2.3
    qrtc_mttc: Decimal = ZERO  # Art. 3.2.4 & Jul 2023 AG (added to GI denominator)
    intragroup_financing_addback: Decimal = ZERO  # Art. 3.2.7
    shipping_income_excluded: Decimal = ZERO  # Art. 3.3.1 (signed)
    other_globe_adj: Decimal = ZERO
    # Taxes (Chapter 4)
    current_tax: Decimal = ZERO
    tax_additions: Decimal = ZERO
    tax_reductions: Decimal = ZERO
    non_refundable_credit: Decimal = ZERO  # Art. 4.1.3 (reduces Covered Taxes numerator 1-for-1)
    dt_adj_recast: Decimal = ZERO  # Art. 4.4.1 recast at min(rate, 15%)
    dtl_recapture_adj: Decimal = ZERO  # Art. 4.4.4 reduction when unreversed after 5 years
    cross_border_tax_in: Decimal = ZERO
    cross_border_tax_out: Decimal = ZERO
    # Substance & revenue (Chapters 5 & 2)
    revenue: Decimal = ZERO
    payroll: Decimal = ZERO
    tangible_assets: Decimal = ZERO
    employees: Decimal = ZERO
    # Optional entity-level ownership override when DAG edges are omitted
    upe_ownership_share: Decimal | None = None
    # Non-Group ownership fraction (for flow-through Art. 3.5.3)
    third_party_share: Decimal = ZERO


@dataclass(frozen=True)
class JurisdictionElectionState:
    avg3_revenue: Decimal = ZERO
    avg3_income: Decimal = ZERO
    de_minimis_elected: bool = False
    cbcr_sh_elected: bool = False
    cbcr_revenue: Decimal = ZERO
    cbcr_pbt: Decimal = ZERO
    cbcr_tax: Decimal = ZERO
    cbcr_prior_failed: bool = False  # "once out, always out" hysteresis
    excess_neg_tax_cf_in: Decimal = ZERO  # Feb 2023 AG carryforward entering year
    elect_excess_neg_tax_cf: bool = False
    globe_loss_dta_in: Decimal = ZERO  # Art. 4.5
    elect_globe_loss: bool = False
    prior_year_additional_topup: Decimal = ZERO  # Art. 4.1.5 / Art. 5.4.1 / DTL recapture


@dataclass(frozen=True)
class MNEGroupInput:
    group_id: str
    fiscal_year: int
    revenue_history_4yr: tuple[Decimal, ...] = (Decimal("1000000000"), Decimal("1000000000"))
    entities: tuple[EntityInput, ...] = ()
    ownership_edges: tuple[OwnershipEdge, ...] = ()
    jurisdictions: dict[str, JurisdictionRule] = field(default_factory=dict)
    elections: dict[str, JurisdictionElectionState] = field(default_factory=dict)
    apply_utpr_safe_harbour: bool = False
    use_cbcr_sh_for_utpr: bool = False


@dataclass(frozen=True)
class GloBEEntityResult:
    entity_id: str
    jurisdiction: str
    subgroup: str
    globe_income: Decimal
    adj_covered_tax: Decimal
    citations: tuple[str, ...] = ()


@dataclass(frozen=True)
class GloBEJurisdictionResult:
    jurisdiction: str
    subgroup: str
    net_globe_income: Decimal
    adj_covered_tax: Decimal
    etr: Decimal | None
    topup_pct: Decimal
    sbie: Decimal
    excess_profit: Decimal
    de_minimis_applied: bool
    cbcr_sh_applied: bool
    cbcr_sh_reason: str | None
    qdmtt_sh_applied: bool
    jurisdictional_topup_tax: Decimal
    additional_current_topup: Decimal
    excess_neg_tax_cf_out: Decimal
    globe_loss_dta_out: Decimal
    qdmtt_collected: Decimal
    residual_topup_for_iir_utpr: Decimal
    iir_allocated: dict[str, Decimal]
    utpr_allocated: dict[str, Decimal]
    citations: tuple[str, ...] = ()


@dataclass(frozen=True)
class GloBEGroupResult:
    group_id: str
    fiscal_year: int
    in_scope: bool
    entity_results: dict[str, GloBEEntityResult]
    jurisdiction_results: dict[tuple[str, str], GloBEJurisdictionResult]
    total_covered_tax: Decimal
    total_qdmtt: Decimal
    total_iir: Decimal
    total_utpr: Decimal
    total_topup_tax: Decimal
    total_globe_tax: Decimal
    iir_by_parent: dict[str, Decimal]
    utpr_by_jurisdiction: dict[str, Decimal]
    citations: tuple[str, ...] = ()
