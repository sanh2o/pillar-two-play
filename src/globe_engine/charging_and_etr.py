"""Chapters 1, 2, 5, 6, 7, 9, 10 exact Decimal rules: scope, SBIE, Safe Harbours, IIR/UTPR.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from .constants import (
    DE_MINIMIS_INCOME_EUR,
    DE_MINIMIS_REVENUE_EUR,
    GRACE_PERIOD_DTA_CAP,
    MINIMUM_RATE,
    ONE,
    POPE_THIRD_PARTY_THRESHOLD,
    REVENUE_THRESHOLD_EUR,
    UTPR_ASSET_WEIGHT,
    UTPR_PAYROLL_WEIGHT,
    UTPR_SAFE_HARBOUR_MIN_CIT,
    ZERO,
    cbcr_sh_etr_threshold,
    sbie_rates,
)
from .models import EntityInput, EntityType, JurisdictionRule, OwnershipEdge


# ---------------------------------------------------------------------------
# Chapter 1 & Chapter 6 — Scope & M&A Carrying Value
# ---------------------------------------------------------------------------

def check_scope(revenue_history_4yr: tuple[Decimal, ...]) -> bool:
    """Art. 1.1.1: In scope if consolidated revenue >= EUR 750M in >= 2 of 4 preceding FYs."""
    hits = sum(1 for r in revenue_history_4yr[-4:] if r >= REVENUE_THRESHOLD_EUR)
    return hits >= 2


def compute_ma_asset_carrying_value(
    begin_value: Decimal,
    end_value: Decimal,
    months_in_group: int,
) -> Decimal:
    """Art. 6.2.1(e): Prorated average carrying value for entity joining/leaving MNE Group."""
    if months_in_group <= 0:
        return ZERO
    return ((begin_value + end_value) / Decimal("2")) * (Decimal(months_in_group) / Decimal("12"))


# ---------------------------------------------------------------------------
# Chapter 5 — SBIE, De Minimis, Transitional CbCR Safe Harbour
# ---------------------------------------------------------------------------

def compute_sbie(
    payroll: Decimal,
    tangible_assets: Decimal,
    fiscal_year: int,
) -> Decimal:
    """Art. 5.3 & Art. 9.2 transitional Substance-Based Income Exclusion."""
    pr, ar = sbie_rates(fiscal_year)
    return max(ZERO, payroll) * pr + max(ZERO, tangible_assets) * ar


def compute_lease_carrying_value(
    begin_balance: Decimal,
    end_balance: Decimal,
    *,
    lessor_remaining_lease_payments_avg: Decimal = ZERO,
    asset_in_owner_jurisdiction: bool = True,
) -> Decimal:
    """Art. 5.3.4: Average carrying value net of operating-lease right-of-use deduction.

    An asset used outside the owner's jurisdiction is not an Eligible Tangible Asset (Example 5.3.4-2).
    """
    if not asset_in_owner_jurisdiction:
        return ZERO
    return max(ZERO, (begin_balance + end_balance) / Decimal("2") - lessor_remaining_lease_payments_avg)


def allocate_flow_through_entity(
    amount: Decimal,
    *,
    pe_share: Decimal,
    owner_shares: dict[str, Decimal],
) -> tuple[Decimal, dict[str, Decimal], Decimal]:
    """Art. 3.5.1 / 3.5.3 and Art. 5.3.6 / 5.3.7: split a Tax Transparent Entity's income, payroll or assets.

    `pe_share` goes to the owner's PE and `owner_shares` to Constituent Entity-owners in the same jurisdiction.
    Returns (to_pe, by_owner, left_out); the part left out belongs to non-Group owners (Example 5.3.7(a)-1).
    """
    left_out_share = ONE - pe_share - sum(owner_shares.values(), ZERO)
    if left_out_share < ZERO:
        raise ValueError("Ownership shares exceed 100%")
    return amount * pe_share, {o: amount * s for o, s in owner_shares.items()}, amount * left_out_share


def compute_3yr_average_annualized(
    year_values: list[tuple[Decimal, int]],
) -> Decimal:
    """Art. 5.5.2: Annualize short Fiscal Years (value * 12 / months) before 3-year average."""
    if not year_values:
        return ZERO
    total = sum(val * (Decimal("12") / Decimal(months)) for val, months in year_values)
    return total / Decimal(len(year_values))


def evaluate_de_minimis(
    avg3_revenue: Decimal,
    avg3_income: Decimal,
    elected: bool,
) -> bool:
    """Art. 5.5.1: 3-yr avg revenue < EUR 10M AND 3-yr avg income < EUR 1M (strict <)."""
    return elected and (avg3_revenue < DE_MINIMIS_REVENUE_EUR) and (avg3_income < DE_MINIMIS_INCOME_EUR)


def evaluate_cbcr_safe_harbour(
    *,
    elected: bool,
    prior_failed: bool,
    fiscal_year: int,
    cbcr_revenue: Decimal,
    cbcr_pbt: Decimal,
    cbcr_tax: Decimal,
    sbie_amount: Decimal,
) -> tuple[bool, str | None]:
    """Transitional CbCR Safe Harbour (Dec 2022 & Dec 2023 AG) with 'once out, always out'.

    Returns (qualified, reason).
    """
    if not elected:
        return False, None
    if prior_failed:
        return False, "LOCKED_OUT_PRIOR_FAILURE"
    etr_thresh = cbcr_sh_etr_threshold(fiscal_year)
    if etr_thresh is None:
        return False, "EXPIRED_POST_2026"

    # Test 1: De Minimis test (revenue < 10M and PBT < 1M)
    if cbcr_revenue < DE_MINIMIS_REVENUE_EUR and cbcr_pbt < DE_MINIMIS_INCOME_EUR:
        return True, "CBCR_DE_MINIMIS"
    # Test 2: Simplified ETR test
    if cbcr_pbt > ZERO and (cbcr_tax / cbcr_pbt) >= etr_thresh:
        return True, "CBCR_SIMPLIFIED_ETR"
    # Test 3: Routine Profits test (PBT <= SBIE)
    if cbcr_pbt <= sbie_amount:
        return True, "CBCR_ROUTINE_PROFITS"
    return False, "FAILED_ALL_TESTS"


# ---------------------------------------------------------------------------
# Chapter 2 — Ownership DAG, POPE Detection, Top-Down IIR & Offset, UTPR
# ---------------------------------------------------------------------------

def _build_adj(edges: tuple[OwnershipEdge, ...]) -> tuple[dict[str, list[OwnershipEdge]], dict[str, list[OwnershipEdge]]]:
    children: dict[str, list[OwnershipEdge]] = defaultdict(list)
    parents: dict[str, list[OwnershipEdge]] = defaultdict(list)
    for e in edges:
        children[e.parent_id].append(e)
        parents[e.child_id].append(e)
    return children, parents


def _total_ownership(
    ancestor: str,
    target: str,
    children: dict[str, list[OwnershipEdge]],
) -> Decimal:
    """Compute direct + indirect economic ownership share from ancestor to target in a DAG."""
    if ancestor == target:
        return ONE
    memo: dict[str, Decimal] = {}

    def dfs(node: str) -> Decimal:
        if node == target:
            return ONE
        if node in memo:
            return memo[node]
        s = ZERO
        for e in children.get(node, []):
            s += e.share * dfs(e.child_id)
        memo[node] = s
        return s

    return dfs(ancestor)


def _group_ownership_from_upe(
    entity_id: str,
    upe_id: str,
    children: dict[str, list[OwnershipEdge]],
) -> Decimal:
    return min(ONE, _total_ownership(upe_id, entity_id, children))


def detect_popes(
    entities: tuple[EntityInput, ...],
    edges: tuple[OwnershipEdge, ...],
) -> set[str]:
    """Art. 10.1: POPE owns >=1 CE AND >20% of its profits are held by non-Group entities.

    Indirect ownership test does NOT count non-Group ownership held through the UPE.
    """
    children, parents = _build_adj(edges)
    # Build direct non-group share above each entity (ignoring UPE's own outside holders)
    by_id = {e.entity_id: e for e in entities}
    upes = [e.entity_id for e in entities if e.entity_type == EntityType.UPE]
    if not upes:
        return set()
    upe_id = upes[0]

    # Compute direct+indirect share held by the MNE Group starting from UPE (as 1.0)
    # and propagate each entity's third-party leakage (1 - sum of parent shares excluding UPE outside)
    memo_group_share: dict[str, Decimal] = {upe_id: ONE}

    def group_share(eid: str) -> Decimal:
        if eid in memo_group_share:
            return memo_group_share[eid]
        in_edges = parents.get(eid, [])
        if not in_edges:
            return ZERO
        s = ZERO
        for e in in_edges:
            s += e.share * group_share(e.parent_id)
        memo_group_share[eid] = s
        return s

    popes: set[str] = set()
    for e in entities:
        eid = e.entity_id
        if eid == upe_id:
            continue
        if not children.get(eid):
            continue  # Must own an Ownership Interest in another CE
        tp_share = ONE - group_share(eid)
        if tp_share > POPE_THIRD_PARTY_THRESHOLD:
            popes.add(eid)
    return popes


def allocate_iir_dag(
    ltce_id: str,
    ltce_topup_tax: Decimal,
    entities: tuple[EntityInput, ...],
    edges: tuple[OwnershipEdge, ...],
    jurisdictions: dict[str, JurisdictionRule],
) -> tuple[dict[str, Decimal], Decimal]:
    """Articles 2.1–2.3: Top-down IIR, POPE override, Inclusion Ratio, and Art. 2.3 Offset.

    Returns (final_iir_by_parent_entity, utpr_topup_tax_amount). The UTPR amount is zero when all of the UPE's
    Ownership Interests are held by Parent Entities that apply the IIR (Art. 2.5.2). What then remains is the share
    of non-Group owners, which nobody collects (Example 2.2.3-1).
    """
    if ltce_topup_tax <= ZERO:
        return {}, ZERO
    if not any(e.entity_id == ltce_id and e.third_party_share < ONE for e in entities):
        raise ValueError(f"{ltce_id} is not an entity with income belonging to the Group")

    children, parents = _build_adj(edges)
    by_id = {e.entity_id: e for e in entities}
    popes = detect_popes(entities, edges)

    def has_iir(eid: str) -> bool:
        ent = by_id[eid]
        jr = jurisdictions.get(ent.jurisdiction)
        return bool(jr and jr.has_iir)

    # Identify all ancestors with ownership > 0 in ltce_id
    ancestors = [
        e.entity_id
        for e in entities
        if e.entity_id != ltce_id and _total_ownership(e.entity_id, ltce_id, children) > ZERO
    ]

    # Determine which Parent Entities are required to apply a Qualified IIR
    def has_controlling_iir_parent(eid: str) -> bool:
        for e in parents.get(eid, []):
            if e.controlling and has_iir(e.parent_id):
                return True
            if e.controlling and has_controlling_iir_parent(e.parent_id):
                return True
        return False

    def wholly_owned_by_iir_pope(eid: str) -> bool:
        in_edges = parents.get(eid, [])
        return any(e.parent_id in popes and e.share >= ONE and has_iir(e.parent_id) for e in in_edges)

    required_parents: list[str] = []
    for eid in ancestors:
        if not has_iir(eid):
            continue
        ent = by_id[eid]
        is_upe = ent.entity_type == EntityType.UPE
        is_pope = eid in popes
        if is_upe:
            required_parents.append(eid)
        elif is_pope:
            if not wholly_owned_by_iir_pope(eid):
                required_parents.append(eid)
        else:
            # IPE: switched off if a higher Parent Entity with Controlling Interest applies IIR
            if not has_controlling_iir_parent(eid):
                required_parents.append(eid)

    if not required_parents:
        return {}, ltce_topup_tax

    # Topological bottom-up order (closest to ltce_id first)
    def dist_to_ltce(eid: str, seen: set[str] | None = None) -> int:
        if eid == ltce_id:
            return 0
        s = seen or set()
        if eid in s:
            return 999
        s = s | {eid}
        dists = [1 + dist_to_ltce(e.child_id, s) for e in children.get(eid, []) if _total_ownership(e.child_id, ltce_id, children) > ZERO]
        return min(dists) if dists else 999

    req_sorted = sorted(required_parents, key=dist_to_ltce)
    req_set = set(required_parents)

    # Art. 2.2.4: income of a Flow-through Entity allocated to non-Group owners (Art. 3.5.3) is outside the ratio
    group_part = ONE - by_id[ltce_id].third_party_share

    def inclusion_ratio(eid: str) -> Decimal:
        return min(ONE, _total_ownership(eid, ltce_id, children) / group_part)

    def share_covered_below(eid: str) -> Decimal:
        """Share of the Top-up Tax held by `eid` through lower Parent Entities that apply the IIR."""
        memo_covered: dict[str, Decimal] = {}

        def covered_share(node: str) -> Decimal:
            if node == ltce_id:
                return ZERO
            if node in memo_covered:
                return memo_covered[node]
            s = ZERO
            for e in children.get(node, []):
                ch = e.child_id
                if ch in req_set and ch != eid:
                    # All of ch's IIR covers its own inclusion ratio of ltce_id
                    s += e.share * inclusion_ratio(ch)
                else:
                    s += e.share * covered_share(ch)
            memo_covered[node] = s
            return s

        return covered_share(eid)

    # Art. 2.2 tentative Allocable Share = Inclusion Ratio * Top-up Tax
    tentative: dict[str, Decimal] = {}
    final_iir: dict[str, Decimal] = {}
    for eid in req_sorted:
        inc_ratio = inclusion_ratio(eid)
        tentative[eid] = ltce_topup_tax * inc_ratio

        # Art. 2.3 Offset: subtract share of lower-tier required Parent Entities' final IIR
        # held by `eid`, counted once per path that passes through a lower-tier required parent.
        offset_share = min(inc_ratio, share_covered_below(eid))
        offset = ltce_topup_tax * offset_share
        final_iir[eid] = max(ZERO, tentative[eid] - offset)

    # Art. 2.5.2: no UTPR when the UPE's whole interest is held by Parent Entities that apply the IIR
    for upe in (e.entity_id for e in entities if e.entity_type == EntityType.UPE):
        held = inclusion_ratio(upe)
        if upe in req_set or (held > ZERO and held - share_covered_below(upe) <= Decimal("1e-20")):
            return final_iir, ZERO

    total_iir = sum(final_iir.values(), ZERO)
    # Art. 2.5.3: Residual UTPR = Top-up Tax - IIR brought into charge
    residual_utpr = max(ZERO, ltce_topup_tax - total_iir)
    return final_iir, residual_utpr


def compute_utpr_percentages(
    utpr_jurisdictions: dict[str, tuple[Decimal, Decimal]],
    uncollected_flag: dict[str, bool] | None = None,
) -> dict[str, Decimal]:
    """Art. 2.6.1–2.6.4: 50% employees + 50% tangible assets; zero-out uncollected except all-zero."""
    flags = uncollected_flag or {}
    eligible = {j: v for j, v in utpr_jurisdictions.items() if not flags.get(j, False)}
    # Art. 2.6.4: if all UTPR jurisdictions would be zeroed out, ignore Art. 2.6.3!
    if not eligible:
        eligible = dict(utpr_jurisdictions)
    tot_emp = sum((emp for emp, _ in eligible.values()), ZERO)
    tot_tan = sum((tan for _, tan in eligible.values()), ZERO)

    out: dict[str, Decimal] = {j: ZERO for j in utpr_jurisdictions}
    if tot_emp <= ZERO and tot_tan <= ZERO:
        return out
    for j, (emp, tan) in eligible.items():
        pct = ZERO
        if tot_emp > ZERO and tot_tan > ZERO:
            pct = UTPR_PAYROLL_WEIGHT * (emp / tot_emp) + UTPR_ASSET_WEIGHT * (tan / tot_tan)
        elif tot_emp > ZERO:
            pct = emp / tot_emp
        else:
            pct = tan / tot_tan
        out[j] = pct
    return out


def compute_utpr_cash_tax_schedule(
    revenues: list[Decimal],
    deductible_expenses: list[Decimal],
    utpr_topup_allocated: Decimal,
    cit_rate: Decimal,
    *,
    allow_loss_carryforward: bool = True,
) -> list[dict[str, Decimal]]:
    """Art. 2.4.1 & 2.4.2: Compute denial of deductions & additional cash tax across years."""
    n = len(revenues)
    # Before UTPR
    lcf_before = ZERO
    tax_before: list[Decimal] = []
    for r, e in zip(revenues, deductible_expenses):
        p = r - e
        if allow_loss_carryforward:
            if p < ZERO:
                lcf_before += -p
                tax_before.append(ZERO)
            else:
                used = min(lcf_before, p)
                lcf_before -= used
                tax_before.append((p - used) * cit_rate)
        else:
            tax_before.append(max(ZERO, p) * cit_rate)

    # After UTPR (with Art. 2.4.2 carryforward if needed)
    remaining_topup = utpr_topup_allocated
    lcf_after = ZERO
    rows: list[dict[str, Decimal]] = []
    for i, (r, e) in enumerate(zip(revenues, deductible_expenses)):
        denial = remaining_topup / cit_rate if (remaining_topup > ZERO and (i == 0 or not allow_loss_carryforward)) else ZERO
        p = r - e + denial
        if allow_loss_carryforward:
            if p < ZERO:
                lcf_after += -p
                ta = ZERO
            else:
                used = min(lcf_after, p)
                lcf_after -= used
                ta = (p - used) * cit_rate
        else:
            ta = max(ZERO, p) * cit_rate
        add_cash = ta - tax_before[i]
        remaining_topup = max(ZERO, remaining_topup - add_cash)
        rows.append(
            {
                "year": Decimal(i + 1),
                "utpr_denial": denial,
                "tax_before": tax_before[i],
                "tax_after": ta,
                "additional_cash_tax": add_cash,
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Chapters 7, 9, 10 statutory helpers
# ---------------------------------------------------------------------------

def evaluate_flow_through_upe_reduction(
    *,
    owner_globe_income_share: Decimal,
    owner_nominal_rate: Decimal,
    owner_tax_period_within_12m: bool,
    upe_taxes_on_share: Decimal = ZERO,
    owner_expected_tax_on_share: Decimal = ZERO,
) -> tuple[bool, str]:
    """Art. 7.1.1(a)(i) & (ii): Flow-through UPE income reduction test."""
    if not owner_tax_period_within_12m:
        return False, "OUTSIDE_12M_WINDOW"
    if owner_nominal_rate >= MINIMUM_RATE:
        return True, "ART_7_1_1_A_I"
    if (upe_taxes_on_share + owner_expected_tax_on_share) >= owner_globe_income_share * MINIMUM_RATE:
        return True, "ART_7_1_1_A_II"
    return False, "BELOW_MINIMUM_RATE"


@dataclass(frozen=True)
class DistributionTaxYear:
    year: int
    globe_income: Decimal
    tax_at_min_rate: Decimal
    recapture_account_balance: Decimal
    loss_carryforward_balance: Decimal


def compute_eligible_distribution_tax(
    annual_globe_incomes: list[Decimal],
) -> list[DistributionTaxYear]:
    """Art. 7.3.1–7.3.4: Eligible Distribution Tax Regime recapture account."""
    recap = ZERO
    lcf = ZERO
    out: list[DistributionTaxYear] = []
    for i, gi in enumerate(annual_globe_incomes):
        t_min = gi * MINIMUM_RATE
        if gi >= ZERO:
            recap += t_min
            used = min(recap, lcf)
            recap -= used
            lcf -= used
        else:
            loss_amt = -t_min
            used = min(recap, loss_amt)
            recap -= used
            lcf += loss_amt - used
        out.append(DistributionTaxYear(i + 1, gi, t_min, recap, lcf))
    return out


def recast_transition_tax_credit_dta(
    dta_amount: Decimal,
    domestic_tax_rate: Decimal,
) -> Decimal:
    """Art. 9.1.1: Recast pre-transition tax credit carryforward DTA at 15% when rate >= 15%."""
    if domestic_tax_rate >= MINIMUM_RATE:
        return (dta_amount / domestic_tax_rate) * MINIMUM_RATE
    return dta_amount


def covered_tax_reduction_on_credit_settlement(credit_settled: Decimal, *, arose_before_transition_year: bool) -> Decimal:
    """Art. 9.1.1 Commentary para. 6.3: how much settling a credit once booked as income reduces Covered Taxes.

    Nothing for a credit that arose before the Transition Year (Example 9.1.1-2); the full amount otherwise.
    """
    return ZERO if arose_before_transition_year else credit_settled


def apply_grace_period_dta_reversal(
    original_dta: Decimal,
    prior_reversals_used: Decimal,
    current_reversal: Decimal,
    fiscal_year: int,
) -> tuple[Decimal, Decimal]:
    """Art. 9.1.2 (Jan 2025 AG): Grace period (2024-2025) & 20% cumulative cap.

    Returns (allowed_reversal, cumulative_used).
    """
    if fiscal_year not in (2024, 2025):
        return ZERO, prior_reversals_used
    cap = original_dta * GRACE_PERIOD_DTA_CAP
    remaining = max(ZERO, cap - prior_reversals_used)
    allowed = min(current_reversal, remaining)
    return allowed, prior_reversals_used + allowed


def compute_art_913_transition_dta(
    *,
    seller_basis: Decimal,
    transfer_price: Decimal,
    seller_tax_paid_on_gain: Decimal,
    seller_other_tax_effects: Decimal = ZERO,
    seller_tax_basis: Decimal | None = None,
    buyer_cit_rate: Decimal = MINIMUM_RATE,
) -> tuple[Decimal, Decimal, Decimal]:
    """Art. 9.1.3: Pre-transition intragroup transfer (after 30 Nov 2021).

    `seller_basis` is the seller's carrying value in the accounts; `seller_tax_basis` differs from it when the seller
    already had a deferred tax liability on the asset (Example 9.1.3-3). `seller_other_tax_effects` is the deferred tax
    asset the seller used up, or did not create, because the gain was taxable (Commentary para. 10.8).
    Returns (globe_carrying_value, globe_dta_upon_transfer, globe_preexisting_dtl_recast).
    """
    tax_basis = seller_basis if seller_tax_basis is None else seller_tax_basis
    taxable_gain = max(ZERO, transfer_price - tax_basis)
    dta = min(seller_tax_paid_on_gain + seller_other_tax_effects, taxable_gain * MINIMUM_RATE)
    dtl_recast = max(ZERO, seller_basis - tax_basis) * min(MINIMUM_RATE, buyer_cit_rate)
    return seller_basis, dta, dtl_recast


def classify_flow_through_entity(
    *,
    transparent_in_creation_jur: bool,
    creation_jur_has_cit: bool,
    ref_owner_treats_transparent: bool,
    any_indirect_owner_treats_transparent: bool = False,
) -> str:
    """Art. 10.2.1–10.2.5: Classify entity as TAX_TRANSPARENT, REVERSE_HYBRID, HYBRID, or OPAQUE."""
    if transparent_in_creation_jur:
        if creation_jur_has_cit and ref_owner_treats_transparent:
            return "TAX_TRANSPARENT"
        return "REVERSE_HYBRID"
    if any_indirect_owner_treats_transparent:
        return "HYBRID"
    return "OPAQUE"


def deemed_consolidation(
    parent_id: str,
    subsidiaries: dict[str, tuple[str, ...]],
    *,
    investment_entities: frozenset[str] = frozenset(),
    service_entities: frozenset[str] = frozenset(),
) -> frozenset[str]:
    """Art. 10.1, Consolidated Financial Statements (a) and (d): entities a parent consolidates line by line under IFRS.

    It does not matter whether the parent really prepares accounts: paragraph (d) deems it to. An IFRS 10 investment
    entity consolidates only subsidiaries that provide it with investment services; it holds the others at fair value,
    and nothing below them is consolidated either (Examples 10.1-1 to 10.1-4).
    """
    group = {parent_id}
    for sub in subsidiaries.get(parent_id, ()):
        if parent_id in investment_entities and sub not in service_entities:
            continue
        group |= deemed_consolidation(
            sub, subsidiaries, investment_entities=investment_entities, service_entities=service_entities
        )
    return frozenset(group)
