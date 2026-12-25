"""Chapters 3 & 4 exact Decimal rules: GloBE Income/Loss & Adjusted Covered Taxes.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from .constants import (
    DTL_RECAPTURE_YEARS,
    MINIMUM_RATE,
    ONE,
    PORTFOLIO_THRESHOLD,
    SHIPPING_ANCILLARY_CAP,
    ZERO,
)
from .models import EntityInput


# ---------------------------------------------------------------------------
# Chapter 3 — GloBE Income or Loss helpers
# ---------------------------------------------------------------------------

def fx_translation_accepted(
    *,
    follows_accounting_standard: bool,
    hyperinflationary: bool = False,
    uses_yearly_average: bool = False,
) -> bool:
    """Art. 3.1.2: is a currency translation method respected? (Examples 3.1.2-1 to 3.1.2-5; no calculation in them.)

    Any method that the Group's accounting standard allows is accepted, except yearly average rates for a unit in a
    hyperinflationary economy, which has to follow the standard's own rules for such economies.
    """
    return follows_accounting_standard and not (hyperinflationary and uses_yearly_average)


def compute_excluded_dividend_short_term(
    tranches: list[tuple[int, Decimal]],
    sales: list[tuple[int, Decimal]],
    dividend_date_days: int,
    dividend_per_share: Decimal,
    ownership_pct: Decimal,
) -> tuple[Decimal, Decimal]:
    """Art. 3.2.1(b): LIFO disposition rule for short-term portfolio shareholdings (<10%, <1 yr).

    Returns (excluded_dividend, taxable_globe_dividend).
    """
    if ownership_pct >= PORTFOLIO_THRESHOLD:
        total_shares = sum(s for _, s in tranches) - sum(s for _, s in sales)
        return total_shares * dividend_per_share, ZERO

    # Sort acquisitions chronologically; process sales chronologically with LIFO removal
    lots: list[list[Decimal | int]] = [[d, s] for d, s in sorted(tranches, key=lambda x: x[0])]
    for sale_day, sale_qty in sorted(sales, key=lambda x: x[0]):
        remaining = sale_qty
        # Remove most recently acquired lots acquired on or before sale_day
        for i in range(len(lots) - 1, -1, -1):
            if remaining <= ZERO:
                break
            if int(lots[i][0]) <= sale_day and Decimal(lots[i][1]) > ZERO:
                take = min(Decimal(lots[i][1]), remaining)
                lots[i][1] = Decimal(lots[i][1]) - take
                remaining -= take

    excluded = ZERO
    included = ZERO
    for acq_day, qty in lots:
        q = Decimal(qty)
        if q <= ZERO:
            continue
        held_days = dividend_date_days - int(acq_day)
        # 12 months threshold: held >= 365 days is excluded; < 365 days is short-term taxable
        if held_days >= 365:
            excluded += q * dividend_per_share
        else:
            included += q * dividend_per_share
    return excluded, included


def compute_asymmetric_fx_adjustment(
    *,
    tax_fx_loss_not_in_acct: Decimal = ZERO,
    tax_fx_gain_not_in_acct: Decimal = ZERO,
    acct_fx_loss_not_in_tax: Decimal = ZERO,
    acct_fx_gain_not_in_tax: Decimal = ZERO,
    third_curr_acct_gain: Decimal = ZERO,
    third_curr_acct_loss: Decimal = ZERO,
    third_curr_tax_gain: Decimal = ZERO,
    third_curr_tax_loss: Decimal = ZERO,
) -> Decimal:
    """Art. 3.2.1(f)(a)-(d) signed adjustment to Financial Accounting Net Income or Loss.

    All input magnitudes are expressed as positive amounts for the named gain/loss.
    - (a) Tax FXGL in tax func currency vs acct func currency (not in acct): +gain / -loss
    - (b) Acct FXGL in acct func currency vs tax func currency (not in tax): -gain / +loss
    - (c) Third-currency FXGL in acct func currency: -gain / +loss
    - (d) Third-currency FXGL in tax func currency (whether or not taxable): +gain / -loss
    """
    return (
        (tax_fx_gain_not_in_acct - tax_fx_loss_not_in_acct)
        + (acct_fx_loss_not_in_tax - acct_fx_gain_not_in_tax)
        + (third_curr_acct_loss - third_curr_acct_gain)
        + (third_curr_tax_gain - third_curr_tax_loss)
    )


def compute_pension_adjustment(
    accrued_income_or_expense: Decimal,
    cash_contribution: Decimal,
) -> Decimal:
    """Art. 3.2.1(i): GloBE Adj = (Accrued Income(+)/Expense(-) + Contribution(+)) * (-1)."""
    return (accrued_income_or_expense + cash_contribution) * Decimal("-1")


def compute_arms_length_adjustment(
    *,
    acct_amount_a: Decimal,
    tax_amount_a: Decimal,
    acct_amount_b: Decimal,
    tax_amount_b: Decimal,
    tax_rate_a: Decimal,
    tax_rate_b: Decimal,
) -> tuple[Decimal, Decimal]:
    """Art. 3.2.3: Adjust controlled transaction expense/income to avoid double (non-)taxation.

    Inputs represent positive expense (A) and income (B) magnitudes.
    Returns (adj_to_A_globe_income, adj_to_B_globe_income).
    """
    # Case 1: High-tax payer deducts more in tax return than accounts -> shift additional expense/income
    if tax_amount_a > acct_amount_a and tax_rate_b < MINIMUM_RATE:
        delta = tax_amount_a - acct_amount_a
        return -delta, delta
    # Case 2: High-tax payer deducts less in tax return (e.g. unilateral APA) -> avoid double tax
    if tax_amount_a < acct_amount_a and tax_rate_a >= MINIMUM_RATE:
        delta = acct_amount_a - tax_amount_a
        return delta, -delta
    # Case 3: Low-tax recipient understates taxable income relative to accounts -> do NOT adjust
    return ZERO, ZERO


def compute_asset_gain_5yr_spread(
    election_year_gain: Decimal,
    prior_4yr_net_losses: list[Decimal],
) -> list[Decimal]:
    """Art. 3.2.6: Spread Aggregate Asset Gain over 5-year Look-back Period [Y-4, Y-3, Y-2, Y-1, Y].

    `prior_4yr_net_losses` has 4 entries for [Y-4..Y-1] (positive numbers representing losses).
    First offsets earliest Loss Years; remaining gain allocated evenly over all 5 years.
    """
    if len(prior_4yr_net_losses) != 4:
        raise ValueError("prior_4yr_net_losses must contain exactly 4 entries [Y-4..Y-1]")
    alloc = [ZERO] * 5
    remaining = election_year_gain
    for i, loss in enumerate(prior_4yr_net_losses):
        if loss > ZERO and remaining > ZERO:
            offset = min(loss, remaining)
            alloc[i] += offset
            remaining -= offset
    even = remaining / Decimal("5")
    for i in range(5):
        alloc[i] += even
    return alloc


def compute_intragroup_financing_exclusion(
    *,
    interest_expense: Decimal,
    counterparty_etr: Decimal,
    borrower_etr: Decimal,
    commensurate_taxable_income_increase: bool,
) -> Decimal:
    """Art. 3.2.7: Exclude interest expense of Low-Tax Entity if High-Tax Counterparty lacks commensurate inclusion.

    Returns positive addback to borrower's GloBE Income (i.e. excluded expense).
    """
    if (
        borrower_etr < MINIMUM_RATE
        and counterparty_etr >= MINIMUM_RATE
        and not commensurate_taxable_income_increase
        and interest_expense > ZERO
    ):
        return interest_expense
    return ZERO


def compute_shipping_exclusion(
    intl_shipping_income: Decimal,
    qualified_ancillary_income: Decimal,
) -> Decimal:
    """Art. 3.3.1 & Art. 3.3.4: Exclude shipping income/loss, capping positive ancillary at 50% of shipping."""
    if intl_shipping_income >= ZERO and qualified_ancillary_income > ZERO:
        cap = intl_shipping_income * SHIPPING_ANCILLARY_CAP
        capped_anc = min(qualified_ancillary_income, cap)
        return intl_shipping_income + capped_anc
    return intl_shipping_income + qualified_ancillary_income


def compute_globe_income(entity: EntityInput) -> Decimal:
    """Compute entity GloBE Income or Loss (Art. 3.1.2 + Art. 3.2 + Art. 3.3 + Art. 3.5.3)."""
    gi = (
        entity.fanil
        + entity.net_taxes_expense
        - entity.excluded_dividends
        - entity.excluded_equity_gl
        + entity.revaluation_adj
        + entity.asymmetric_fx_adj
        + entity.policy_disallowed_exp
        + entity.prior_period_error_adj
        + entity.pension_adj
        + entity.sbc_election_adj
        + entity.arms_length_adj
        + entity.qrtc_mttc
        + entity.intragroup_financing_addback
        - entity.shipping_income_excluded
        + entity.other_globe_adj
    )
    if entity.third_party_share > ZERO:
        gi = gi * (ONE - entity.third_party_share)
    return gi


# ---------------------------------------------------------------------------
# Chapter 4 — Adjusted Covered Taxes helpers
# ---------------------------------------------------------------------------

def compute_excluded_income_tax_reduction(
    excluded_income: Decimal,
    domestic_taxable_income: Decimal,
    current_tax_expense: Decimal,
) -> Decimal:
    """Art. 4.1.3(a): Remove current tax attributable to excluded GloBE income."""
    if domestic_taxable_income <= ZERO or excluded_income <= ZERO:
        return ZERO
    return (excluded_income / domestic_taxable_income) * current_tax_expense


def compute_adjusted_covered_taxes(entity: EntityInput) -> Decimal:
    """Art. 4.1.1–4.1.3 & Art. 4.4: Adjusted Covered Taxes for an entity.

    Non-refundable tax credits reduce Covered Taxes 1-for-1 (numerator).
    QRTCs/MTTCs are NOT deducted here; they are added to GloBE Income (denominator).
    """
    return (
        entity.current_tax
        + entity.tax_additions
        - entity.tax_reductions
        - entity.non_refundable_credit
        + entity.dt_adj_recast
        - entity.dtl_recapture_adj
        + entity.cross_border_tax_in
        - entity.cross_border_tax_out
    )


def compute_art_415_additional_topup(
    net_globe_income: Decimal,
    adj_covered_tax: Decimal,
    *,
    elect_excess_neg_tax_cf: bool = False,
) -> tuple[Decimal, Decimal]:
    """Art. 4.1.5 & Feb 2023 AG: Expected Adjusted Covered Taxes vs Actual in a Loss Year.

    Returns (additional_current_topup, excess_negative_tax_cf_created).
    """
    if net_globe_income > ZERO:  # the rule covers every year without Net GloBE Income, zero included
        return ZERO, ZERO
    expected = net_globe_income * MINIMUM_RATE  # negative number
    if adj_covered_tax < expected:
        diff = expected - adj_covered_tax  # positive
        if elect_excess_neg_tax_cf:
            return ZERO, diff
        return diff, ZERO
    return ZERO, ZERO


def allocate_topup_to_entities(
    entities: list[tuple[str, Decimal, Decimal]],
    topup_tax: Decimal,
    *,
    net_globe_income: Decimal,
) -> dict[str, Decimal]:
    """Art. 5.2.4 and 5.4.3: split a jurisdiction's Top-up Tax among its entities.

    `entities`: list of (entity_id, globe_income, adj_covered_tax). With Net GloBE Income the split follows positive
    GloBE Income. Without it, the tax goes to the entities whose negative tax is below 15% of their own income or loss,
    in proportion to that shortfall (Example 4.1.5-2). If no entity has a shortfall (tax recalculated for an earlier
    year, Art. 5.4.2), the split falls back to positive income and then to equal parts.
    """
    positive = {eid: gi for eid, gi, _ in entities if gi > ZERO}
    weights = positive
    if net_globe_income <= ZERO:
        weights = {eid: gi * MINIMUM_RATE - ct for eid, gi, ct in entities if ct < ZERO and ct < gi * MINIMUM_RATE}
        weights = weights or positive or {eid: ONE for eid, _, _ in entities}
    total = sum(weights.values(), ZERO)
    return {eid: topup_tax * (w / total) for eid, w in weights.items()}


def allocate_blended_cfc_tax(
    allocable_cfc_tax: Decimal,
    applicable_rate: Decimal,
    cfcs: list[tuple[str, Decimal, Decimal, bool]],
) -> tuple[dict[str, Decimal], Decimal]:
    """Feb 2023 AG Blended CFC Tax Regime allocation (Example 4.3.2-1 / 4.3.2-2).

    `cfcs`: list of (entity_id, attributable_income, globe_jur_etr, is_constituent_entity).
    Returns (allocated_by_ce, excluded_non_ce_tax).
    """
    keys: list[tuple[str, Decimal, bool]] = []
    total_key = ZERO
    for eid, inc, etr, is_ce in cfcs:
        gap = applicable_rate - etr
        k = inc * gap if (inc > ZERO and gap > ZERO) else ZERO
        keys.append((eid, k, is_ce))
        total_key += k
    if total_key <= ZERO:
        return {eid: ZERO for eid, _, _, is_ce in cfcs if is_ce}, ZERO
    alloc: dict[str, Decimal] = {}
    excluded_non_ce = ZERO
    for eid, k, is_ce in keys:
        share = (k * allocable_cfc_tax) / total_key if k > ZERO else ZERO
        if is_ce:
            alloc[eid] = share
        else:
            excluded_non_ce += share
    return alloc, excluded_non_ce


@dataclass(frozen=True)
class CreditBasket:
    """One foreign tax credit basket of the Main Entity's home system (a single basket if there are none)."""

    name: str
    foreign_income: Decimal  # as included in the Main Entity's taxable income
    foreign_tax: Decimal
    credit_brought_forward: Decimal = ZERO
    allocated_expense: Decimal = ZERO  # home expenses set against this income for the credit limitation


@dataclass(frozen=True)
class HomeTaxResult:
    taxable_income: Decimal
    pre_credit_tax: Decimal
    tax_payable: Decimal
    domestic_tax: Decimal  # tax without any foreign source income; stays with the Main Entity
    credit_limit: dict[str, Decimal]
    allowed_credit: dict[str, Decimal]
    unused_credit: dict[str, Decimal]
    allocable_covered_tax: dict[str, Decimal]  # what Art. 4.3.2 moves to PEs and foreign entities


def compute_home_tax_with_credits(
    domestic_income: Decimal,
    rate: Decimal,
    baskets: list[CreditBasket],
) -> HomeTaxResult:
    """Dec 2023 AG, Steps 1 and 2 of the cross-crediting method (Examples 4.3.2-3 to 4.3.2-13).

    `domestic_income` is after all home expenses, including those allocated to foreign income. A PE's loss that the
    Main Entity takes over, and the PE's later income up to that loss, count as domestic (Art. 3.4.5).
    """
    if domestic_income < ZERO and baskets:
        raise ValueError("A home loss together with foreign income is not covered by the OECD examples")
    if len(baskets) > 1 and any(b.foreign_income < ZERO for b in baskets):
        raise ValueError("Count a loss basket as domestic: the Main Entity takes the loss over (Art. 3.4.5)")
    taxable = domestic_income + sum((b.foreign_income for b in baskets), ZERO)
    pre_credit = max(ZERO, taxable) * rate
    expense = sum((b.allocated_expense for b in baskets), ZERO)
    limit: dict[str, Decimal] = {}
    allowed: dict[str, Decimal] = {}
    unused: dict[str, Decimal] = {}
    allocable: dict[str, Decimal] = {}
    for b in baskets:
        net_foreign = max(ZERO, b.foreign_income - b.allocated_expense)
        limit[b.name] = min(pre_credit, net_foreign * rate)
        gross = b.foreign_tax + b.credit_brought_forward
        allowed[b.name] = min(gross, limit[b.name])
        unused[b.name] = gross - allowed[b.name]
        allocable[b.name] = limit[b.name] - allowed[b.name]
    return HomeTaxResult(
        taxable_income=taxable,
        pre_credit_tax=pre_credit,
        tax_payable=pre_credit - sum(allowed.values(), ZERO),
        domestic_tax=max(ZERO, domestic_income + expense) * rate,
        credit_limit=limit,
        allowed_credit=allowed,
        unused_credit=unused,
        allocable_covered_tax=allocable,
    )


def allocate_cross_crediting_tax(
    allocable_covered_tax: Decimal,
    applicable_rate: Decimal,
    items: list[tuple[str, Decimal, Decimal, bool]],
) -> tuple[dict[str, Decimal], Decimal]:
    """Dec 2023 AG cross-crediting method, Steps 3 and 4 (Examples 4.3.2-3 to 4.3.2-13).

    `items`: list of (entity_id, foreign_source_income, creditable_foreign_tax, is_constituent_entity).
    Returns (allocated_by_ce, excluded_non_ce_tax).
    """
    keys: list[tuple[str, Decimal, bool]] = []
    total_key = ZERO
    for eid, inc, ftc, is_ce in items:
        k = inc * applicable_rate - ftc
        if k < ZERO:
            k = ZERO
        keys.append((eid, k, is_ce))
        total_key += k
    if total_key <= ZERO:
        return {eid: ZERO for eid, _, _, is_ce in items if is_ce}, ZERO
    alloc: dict[str, Decimal] = {}
    excluded_non_ce = ZERO
    for eid, k, is_ce in keys:
        share = (k * allocable_covered_tax) / total_key if k > ZERO else ZERO
        if is_ce:
            alloc[eid] = share
        else:
            excluded_non_ce += share
    return alloc, excluded_non_ce


def cap_passive_cfc_pushdown(
    cfc_tax_on_passive: Decimal,
    passive_income: Decimal,
    local_etr_without_cfc: Decimal,
) -> tuple[Decimal, Decimal]:
    """Art. 4.3.3 limitation on pushing down CFC Covered Taxes on Passive Income.

    Returns (allocated_to_cfc, retained_by_parent).
    """
    topup_pct = max(ZERO, MINIMUM_RATE - local_etr_without_cfc)
    cap = topup_pct * passive_income
    allocated = min(cfc_tax_on_passive, cap)
    retained = cfc_tax_on_passive - allocated
    return allocated, retained


def allocate_transparent_cfc_tax(
    cfc_tax: Decimal,
    owners: list[tuple[str, Decimal, bool]],
) -> tuple[dict[str, Decimal], Decimal]:
    """Art. 4.3.2(b) and (c): CFC tax on the income of a Flow-through Entity (Examples 4.3.2-14 and 4.3.2-15).

    `owners`: the Reference Entities held by the taxpayer, as (owner_id, ownership_share, treats_as_transparent).
    Leave out minority owners. The tax follows the income: it moves on to owners that treat the entity as transparent
    and otherwise stays in the entity. Returns (by_owner, stays_in_flow_through_entity).
    """
    total = sum((s for _, s, _ in owners), ZERO)
    by_owner = {o: cfc_tax * (s / total) for o, s, transparent in owners if transparent}
    return by_owner, cfc_tax - sum(by_owner.values(), ZERO)


def allocate_cfc_tax_in_order(
    reversal: Decimal,
    current_tax: Decimal,
    further_deferred: Decimal,
    limit: Decimal,
) -> tuple[Decimal, Decimal, Decimal]:
    """Dec 2023 AG para. 71.12: order in which the Art. 4.3.3 limit is used up (Example 4.4.1(e)-3, Year 2).

    First the reversal of amounts allocated earlier, then current tax, then new deferred tax.
    Returns the three amounts allocated to the CFC; the rest stays with the parent.
    """
    out: list[Decimal] = []
    room = limit
    for amount in (reversal, current_tax, further_deferred):
        given = min(amount, max(ZERO, room)) if amount > ZERO else amount
        out.append(given)
        room -= given
    return out[0], out[1], out[2]


def apply_credit_under_minimum_tax(
    income: Decimal,
    rate: Decimal,
    credit_available: Decimal,
    minimum_tax_rate: Decimal = ZERO,
) -> tuple[Decimal, Decimal]:
    """Domestic tax after a tax credit that may not take the tax below a domestic minimum (Example 4.4.1-1).

    Returns (tax_payable, credit_carried_forward). Under Art. 4.4.1(e) the carry-forward has no effect on Covered Taxes.
    """
    tax = max(ZERO, income) * rate
    used = min(credit_available, max(ZERO, tax - max(ZERO, income) * minimum_tax_rate))
    return tax - used, credit_available - used


def substitute_loss_carryforward_dta(
    domestic_loss_offset: Decimal,
    domestic_rate: Decimal,
    credit_carried_forward: Decimal | None = None,
) -> Decimal:
    """Art. 4.4.1(e) Commentary para. 82.3 and 82.4: deferred tax asset for a home loss used against foreign income.

    The lesser of the foreign tax credit carried forward and the loss at the domestic rate, recast to 15%. Leave the
    credit out for systems that recapture the loss instead of carrying credits forward (Example 4.4.1(e)-2).
    """
    dta = domestic_loss_offset * domestic_rate
    if credit_carried_forward is not None:
        dta = min(dta, credit_carried_forward)
    return dta * MINIMUM_RATE / domestic_rate if domestic_rate > MINIMUM_RATE else dta


def recast_deferred_tax(
    timing_difference: Decimal,
    domestic_rate: Decimal,
) -> Decimal:
    """Art. 4.4.1: Recast deferred tax at min(domestic_rate, 15%)."""
    eff_rate = min(domestic_rate, MINIMUM_RATE)
    return timing_difference * eff_rate


@dataclass(frozen=True)
class DTLTrackingYear:
    year: int
    raw_movement: Decimal
    pre_transition_reversal: Decimal
    adjusted_movement: Decimal
    outstanding_balance: Decimal
    max_justifiable: Decimal | None
    unjustified_balance: Decimal
    yearly_recapture_movement: Decimal


def track_dtl_recapture(
    net_movements: list[Decimal],
    *,
    method: Literal["FIFO", "LIFO"] = "FIFO",
    pre_transition_dtl: Decimal = ZERO,
    recapture_years: int = DTL_RECAPTURE_YEARS,
    unclaimed_accrual_years: frozenset[int] = frozenset(),
) -> list[DTLTrackingYear]:
    """Art. 4.4.4 & Jun 2024 AG: Track Aggregate DTL Category with 5-year recapture.

    Matches OECD Examples 4.4.4-2 (FIFO), 4.4.4-3 (LIFO), 4.4.4-4 (pre-transition FIFO),
    and 4.4.4-5 (pre-transition LIFO) exactly.

    Net increases in `unclaimed_accrual_years` (Year 1 = 1) are left out of the balance, because an Unclaimed Accrual
    was never counted as Covered Tax; all reversals still count (Art. 4.4.7, Example 4.4.7-2).
    """
    n = len(net_movements)
    results: list[DTLTrackingYear] = []
    pre_rem = pre_transition_dtl
    adj_moves: list[Decimal] = []
    raw_cum = ZERO
    outstanding = ZERO
    prev_unjustified = ZERO

    for i, mv in enumerate(net_movements):
        yr = i + 1
        if yr in unclaimed_accrual_years and mv > ZERO:
            mv = ZERO
        pre_rev = ZERO
        if method == "FIFO":
            # First net decreases absorb pre-Transition Year DTLs (Ex. 4.4.4-4)
            if mv < ZERO and pre_rem > ZERO:
                absorb = min(pre_rem, -mv)
                pre_rev = -absorb
                pre_rem -= absorb
            adj_mv = mv - pre_rev
            outstanding += adj_mv
        else:
            # LIFO: decreases hit post-transition first; once cumulative < 0, hit pre-transition (Ex. 4.4.4-5)
            prev_raw_cum = raw_cum
            raw_cum += mv
            if mv < ZERO and raw_cum < ZERO and pre_rem > ZERO:
                excess_neg = -raw_cum if prev_raw_cum >= ZERO else -mv
                absorb = min(pre_rem, excess_neg)
                pre_rev = -absorb
                pre_rem -= absorb
            adj_mv = mv - pre_rev
            outstanding += adj_mv

        adj_moves.append(adj_mv)

        if yr <= recapture_years:
            max_just: Decimal | None = None
            unjust = ZERO
            yearly_mv = ZERO
        else:
            # Maximum justifiable amount at end of year `yr`:
            # - FIFO: sum of positive accruals in last `recapture_years` (years yr-4..yr)
            #         (matches Ex 4.4.4-2: yr 6 -> 120+130+120+10+120 = 500, yr 7 -> 390, ...)
            # - LIFO: sum of net movements in last `recapture_years` floored at 0
            #         (matches Ex 4.4.4-3: yr 6 -> 210+0+200+0-50 = 360, yr 7 -> 0+200+0-50-10 = 140, ...)
            window = adj_moves[i - recapture_years + 1 : i + 1]
            if method == "FIFO":
                max_just = sum((m for m in window if m > ZERO), ZERO)
            else:
                max_just = max(ZERO, sum(window, ZERO))
            unjust = max(ZERO, outstanding - max_just)
            yearly_mv = unjust - prev_unjustified
            prev_unjustified = unjust

        results.append(
            DTLTrackingYear(
                year=yr,
                raw_movement=net_movements[i],
                pre_transition_reversal=pre_rev,
                adjusted_movement=adj_mv,
                outstanding_balance=outstanding,
                max_justifiable=max_just,
                unjustified_balance=unjust,
                yearly_recapture_movement=yearly_mv,
            )
        )
    return results
