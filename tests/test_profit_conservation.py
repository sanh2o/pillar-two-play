"""World profit must not change when countries change tax rates (docs/PROFIT_CONSERVATION.md)."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from redesign.mechanisms import evaluate_treaty_game, evaluate_treaty_single_jur_csr, named_mechanisms  # noqa: E402
from selfplay.game_kernel import (  # noqa: E402
    POP_PATH, PolicyProfile, baseline_policy, build_subsample_csr, evaluate_game, evaluate_single_jur_welfare_csr, load_csr_population)

pytestmark = pytest.mark.skipif(not Path(POP_PATH).exists(), reason="synthetic population not present")


@pytest.fixture(scope="module")
def pop():
    return build_subsample_csr(load_csr_population(), stride=100)


def policies(pop):
    r = np.random.default_rng(1)
    for _ in range(4):
        yield PolicyProfile(r.uniform(0, .35, pop.n_jur), r.integers(0, 2, pop.n_jur).astype(float), r.uniform(0, .15, pop.n_jur), r.uniform(0, .05, pop.n_jur))
    p = baseline_policy(pop)
    p.cit[:] = 0.15
    yield p


@pytest.mark.parametrize("mode", ["conserved", "off"])
def test_world_profit_is_conserved(pop, mode):
    pop.base_response = mode
    before = pop.weight @ pop.profit0
    for p in policies(pop):
        assert evaluate_game(pop, p)["profit_total"].sum() == pytest.approx(before, rel=1e-9)
        for spec in named_mechanisms():
            assert evaluate_treaty_game(pop, p, spec)["profit_total"].sum() == pytest.approx(before, rel=1e-9)


def test_published_mode_creates_profit(pop):
    pop.base_response = "published"
    *_, cut = policies(pop)
    assert evaluate_game(pop, cut)["profit_total"].sum() > 1.2 * (pop.weight @ pop.profit0)


@pytest.mark.parametrize("mode", ["published", "conserved", "off"])
def test_no_rate_change_no_response_and_kernels_agree(pop, mode):
    p = baseline_policy(pop)
    pop.base_response = "published"
    ref = evaluate_game(pop, p)["net_tax_rev"]
    pop.base_response = mode
    np.testing.assert_allclose(evaluate_game(pop, p)["net_tax_rev"], ref, rtol=1e-9)
    m1 = named_mechanisms()[0]
    for q in policies(pop):
        g3 = evaluate_game(pop, q)["welfare_U"]
        np.testing.assert_allclose(evaluate_treaty_game(pop, q, m1)["welfare_U"], g3, rtol=1e-9, atol=1.0)
        for j in range(0, pop.n_jur, 9):
            assert evaluate_single_jur_welfare_csr(pop, q, j) == pytest.approx(g3[j], rel=1e-9, abs=1.0)
            assert evaluate_treaty_single_jur_csr(pop, q, m1, j) == pytest.approx(g3[j], rel=1e-9, abs=1.0)
