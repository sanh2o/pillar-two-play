"""Top-level exact Decimal GloBE evaluation engine for an MNE Group.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal

from .charging_and_etr import (
    allocate_iir_dag,
    check_scope,
    compute_sbie,
    compute_utpr_percentages,
    evaluate_cbcr_safe_harbour,
    evaluate_de_minimis,
)
from .constants import (
    MINIMUM_RATE,
    ONE,
    UTPR_SAFE_HARBOUR_MIN_CIT,
    ZERO,
)
from .income_and_taxes import (
    allocate_topup_to_entities,
    compute_adjusted_covered_taxes,
    compute_art_415_additional_topup,
    compute_globe_income,
)
from .models import (
    EntityInput,
    EntityType,
    GloBEEntityResult,
    GloBEGroupResult,
    GloBEJurisdictionResult,
    JurisdictionElectionState,
    MNEGroupInput,
)


def evaluate_group(group: MNEGroupInput) -> GloBEGroupResult:
    """Evaluate a complete MNE Group under OECD Pillar Two Model Rules in exact Decimal."""
    in_scope = check_scope(group.revenue_history_4yr)
    entity_results: dict[str, GloBEEntityResult] = {}

    # Aggregate active non-excluded entities by (jurisdiction, subgroup)
    grouped: dict[tuple[str, str], list[EntityInput]] = defaultdict(list)
    jur_utpr_factors: dict[str, tuple[Decimal, Decimal]] = defaultdict(lambda: (ZERO, ZERO))
    jur_uncollected: dict[str, bool] = {}

    for ent in group.entities:
        if ent.entity_type == EntityType.EXCLUDED:
            continue
        gi = compute_globe_income(ent)
        ct = compute_adjusted_covered_taxes(ent)
        entity_results[ent.entity_id] = GloBEEntityResult(
            entity_id=ent.entity_id,
            jurisdiction=ent.jurisdiction,
            subgroup=ent.subgroup,
            globe_income=gi,
            adj_covered_tax=ct,
            citations=("FANIL", "QRTC_MTTC", "NON_REFUNDABLE_CREDIT"),
        )
        grouped[(ent.jurisdiction, ent.subgroup)].append(ent)

        jrule = group.jurisdictions.get(ent.jurisdiction)
        if jrule and jrule.has_utpr:
            pe, pt = jur_utpr_factors[ent.jurisdiction]
            jur_utpr_factors[ent.jurisdiction] = (pe + ent.employees, pt + ent.tangible_assets)
            jur_uncollected[ent.jurisdiction] = jrule.utpr_carryforward_uncollected

    # Find UPE jurisdiction for UTPR Safe Harbour check
    upe_entities = [e for e in group.entities if e.entity_type == EntityType.UPE]
    upe_jur = upe_entities[0].jurisdiction if upe_entities else None
    upe_rule = group.jurisdictions.get(upe_jur) if upe_jur else None
    utpr_sh_active = (
        group.apply_utpr_safe_harbour
        and group.fiscal_year in (2024, 2025, 2026)
        and upe_rule is not None
        and upe_rule.statutory_cit_rate >= UTPR_SAFE_HARBOUR_MIN_CIT
    )

    utpr_pcts = compute_utpr_percentages(dict(jur_utpr_factors), jur_uncollected) if jur_utpr_factors else {}

    jur_results: dict[tuple[str, str], GloBEJurisdictionResult] = {}
    iir_by_parent: dict[str, Decimal] = defaultdict(lambda: ZERO)
    utpr_by_jur: dict[str, Decimal] = defaultdict(lambda: ZERO)

    total_covered_tax = ZERO
    total_qdmtt = ZERO
    total_iir = ZERO
    total_utpr = ZERO
    total_topup = ZERO

    for key in sorted(grouped.keys()):
        jur, subgroup = key
        ents = grouped[key]
        jrule = group.jurisdictions.get(jur)
        elec = group.elections.get(jur, JurisdictionElectionState())

        net_gi = sum((entity_results[e.entity_id].globe_income for e in ents), ZERO)
        adj_ct = sum((entity_results[e.entity_id].adj_covered_tax for e in ents), ZERO)
        payroll = sum((e.payroll for e in ents), ZERO)
        tangible = sum((e.tangible_assets for e in ents), ZERO)
        total_covered_tax += adj_ct

        sbie = compute_sbie(payroll, tangible, group.fiscal_year)

        # Excess negative tax expense carryforward applied to positive-income year (Feb 2023 AG)
        excess_neg_cf_out = elec.excess_neg_tax_cf_in
        if net_gi > ZERO and elec.excess_neg_tax_cf_in > ZERO:
            used_cf = min(max(ZERO, adj_ct), elec.excess_neg_tax_cf_in)
            adj_ct -= used_cf
            excess_neg_cf_out = elec.excess_neg_tax_cf_in - used_cf

        # Art. 4.5 GloBE Loss Election
        globe_loss_dta_out = elec.globe_loss_dta_in
        if elec.elect_globe_loss:
            if net_gi < ZERO:
                globe_loss_dta_out += (-net_gi) * MINIMUM_RATE
            elif net_gi > ZERO and globe_loss_dta_out > ZERO:
                used_dta = min(globe_loss_dta_out, net_gi * MINIMUM_RATE)
                adj_ct += used_dta
                globe_loss_dta_out -= used_dta

        # Evaluate Safe Harbours & De Minimis
        dm_applied = evaluate_de_minimis(elec.avg3_revenue, elec.avg3_income, elec.de_minimis_elected)
        cbcr_applied, cbcr_reason = evaluate_cbcr_safe_harbour(
            elected=elec.cbcr_sh_elected,
            prior_failed=elec.cbcr_prior_failed,
            fiscal_year=group.fiscal_year,
            cbcr_revenue=elec.cbcr_revenue,
            cbcr_pbt=elec.cbcr_pbt,
            cbcr_tax=elec.cbcr_tax,
            sbie_amount=sbie,
        )

        add_topup = elec.prior_year_additional_topup
        etr: Decimal | None = None
        topup_pct = ZERO
        excess_profit = ZERO
        jur_topup = ZERO

        if not in_scope or dm_applied or cbcr_applied:
            excess_profit = max(ZERO, net_gi - sbie) if net_gi > ZERO else ZERO
            if net_gi > ZERO:
                etr = adj_ct / net_gi
            jur_topup = ZERO
        elif net_gi <= ZERO:
            add_415, new_cf = compute_art_415_additional_topup(
                net_gi,
                adj_ct,
                elect_excess_neg_tax_cf=elec.elect_excess_neg_tax_cf,
            )
            add_topup += add_415
            excess_neg_cf_out += new_cf
            jur_topup = add_topup
        else:
            if adj_ct < ZERO:
                # Art. 5.2.1 & Feb 2023 AG (OECD Example 5.2.1-1): with GloBE Income, the Excess Negative Tax Expense
                # procedure is mandatory. The negative tax leaves this year's ETR and is carried forward.
                excess_neg_cf_out += -adj_ct
                adj_ct = ZERO
            etr = adj_ct / net_gi
            topup_pct = max(ZERO, MINIMUM_RATE - etr)
            excess_profit = max(ZERO, net_gi - sbie)
            jur_topup = topup_pct * excess_profit + add_topup

        # QDMTT priority (Art. 5.2.3) + QDMTT Safe Harbour
        qdmtt_sh_applied = bool(jrule and jrule.has_qdmtt and jrule.qdmtt_safe_harbour)
        qdmtt_collected = jur_topup if (jrule and jrule.has_qdmtt and jur_topup > ZERO) else ZERO
        residual = ZERO if qdmtt_sh_applied else max(ZERO, jur_topup - qdmtt_collected)

        iir_alloc: dict[str, Decimal] = {}
        utpr_alloc: dict[str, Decimal] = {}

        if residual > ZERO:
            if group.ownership_edges:
                # Allocate entity-by-entity proportional to positive GloBE income
                # in a year without Net GloBE Income, to the entities that caused the shortfall (Art. 5.4.3)
                shares = allocate_topup_to_entities(
                    [(e.entity_id, entity_results[e.entity_id].globe_income, entity_results[e.entity_id].adj_covered_tax) for e in ents],
                    residual,
                    net_globe_income=net_gi,
                )
                leftover = ZERO
                if shares:
                    for e in ents:
                        share_tax = shares.get(e.entity_id, ZERO)
                        ea, rem = allocate_iir_dag(
                            e.entity_id, share_tax, group.entities, group.ownership_edges, group.jurisdictions
                        )
                        for pid, amt in ea.items():
                            iir_alloc[pid] = iir_alloc.get(pid, ZERO) + amt
                            iir_by_parent[pid] += amt
                        leftover += rem
                else:
                    leftover = residual
            else:
                # Simplified ownership fallback (e.g. vectorized parity mode)
                upe_share = ents[0].upe_ownership_share if ents[0].upe_ownership_share is not None else ONE
                if upe_rule and upe_rule.has_iir and upe_entities:
                    iir_amt = residual * upe_share
                    iir_alloc[upe_entities[0].entity_id] = iir_amt
                    iir_by_parent[upe_entities[0].entity_id] += iir_amt
                    leftover = residual if upe_share <= ZERO else ZERO  # Art. 2.5.2: the UPE applies the IIR, so no UTPR
                else:
                    leftover = residual

            # Residual UTPR allocation (respecting UTPR Safe Harbour for UPE jurisdiction)
            if leftover > ZERO and not (utpr_sh_active and jur == upe_jur):
                for uj, pct in utpr_pcts.items():
                    if pct > ZERO:
                        uamt = leftover * pct
                        utpr_alloc[uj] = uamt
                        utpr_by_jur[uj] += uamt

        total_qdmtt += qdmtt_collected
        iir_sum = sum(iir_alloc.values(), ZERO)
        utpr_sum = sum(utpr_alloc.values(), ZERO)
        total_iir += iir_sum
        total_utpr += utpr_sum
        total_topup += qdmtt_collected + iir_sum + utpr_sum

        jur_results[key] = GloBEJurisdictionResult(
            jurisdiction=jur,
            subgroup=subgroup,
            net_globe_income=net_gi,
            adj_covered_tax=adj_ct,
            etr=etr,
            topup_pct=topup_pct,
            sbie=sbie,
            excess_profit=excess_profit,
            de_minimis_applied=dm_applied,
            cbcr_sh_applied=cbcr_applied,
            cbcr_sh_reason=cbcr_reason,
            qdmtt_sh_applied=qdmtt_sh_applied,
            jurisdictional_topup_tax=jur_topup,
            additional_current_topup=add_topup,
            excess_neg_tax_cf_out=excess_neg_cf_out,
            globe_loss_dta_out=globe_loss_dta_out,
            qdmtt_collected=qdmtt_collected,
            residual_topup_for_iir_utpr=residual,
            iir_allocated=iir_alloc,
            utpr_allocated=utpr_alloc,
            citations=("ETR_AND_TOPUP", "SBIE", "DE_MINIMIS", "CBCR_SAFE_HARBOUR", "QDMTT"),
        )

    return GloBEGroupResult(
        group_id=group.group_id,
        fiscal_year=group.fiscal_year,
        in_scope=in_scope,
        entity_results=entity_results,
        jurisdiction_results=jur_results,
        total_covered_tax=total_covered_tax,
        total_qdmtt=total_qdmtt,
        total_iir=total_iir,
        total_utpr=total_utpr,
        total_topup_tax=total_topup,
        total_globe_tax=total_covered_tax + total_topup,
        iir_by_parent=dict(iir_by_parent),
        utpr_by_jurisdiction=dict(utpr_by_jur),
        citations=("SCOPE_750M", "ETR_AND_TOPUP", "QDMTT", "IIR_UPE", "UTPR_ALLOCATION"),
    )
