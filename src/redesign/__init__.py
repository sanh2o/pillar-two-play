"""Automated treaty simplification & mechanism-design Pareto frontier package.

Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice.
"""
from .mechanisms import (
    TreatySpec,
    audit_mechanism_cliffs,
    evaluate_treaty_game,
    evaluate_treaty_single_jur_csr,
    named_mechanisms,
    solve_treaty_equilibrium,
)

__all__ = [
    "TreatySpec",
    "audit_mechanism_cliffs",
    "evaluate_treaty_game",
    "evaluate_treaty_single_jur_csr",
    "named_mechanisms",
    "solve_treaty_equilibrium",
]
