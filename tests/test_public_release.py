"""Public release integrity tests for PillarTwoPlay (Tier 0)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_PREREG_SHA256 = "96542fd00ee7780b841e8f66ceed0d3fb79e2f447d46fae4481b4a365b5d6da0"


def test_prereg_sha256_preserved() -> None:
    p = ROOT / "docs" / "PREREG_V1.md"
    assert p.is_file()
    assert hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_PREREG_SHA256


def test_monograph_pdfs_present() -> None:
    for rel in ("paper/pillar_two_play.pdf", "site/paper/pillar_two_play.pdf"):
        fp = ROOT / rel
        assert fp.is_file() and fp.stat().st_size > 10_000
        assert fp.read_bytes()[:4] == b"%PDF"


def test_aggregate_data_and_verdicts() -> None:
    g3 = json.loads((ROOT / "data" / "g3_equilibrium_results.json").read_text(encoding="utf-8"))
    g4 = json.loads((ROOT / "data" / "g4_pareto_results.json").read_text(encoding="utf-8"))
    assert g3["hypotheses"]["H1"]["verdict"] == "FALSIFIED"
    assert g3["hypotheses"]["H2"]["verdict"] == "FALSIFIED"
    assert g4["h3_verdict"]["verdict"] == "SUPPORTED"
    assert len(pd.read_csv(ROOT / "data" / "g3_sobol_128.csv")) == 128
    assert len(pd.read_csv(ROOT / "data" / "g3_country_equilibrium.csv")) == 55
    assert len(pd.read_csv(ROOT / "data" / "g4_pareto_frontier.csv")) >= 4


def test_observatory_bundle_valid() -> None:
    b = json.loads((ROOT / "site" / "data" / "observatory_bundle.json").read_text(encoding="utf-8"))
    assert len(b["countries"]) == 55
    assert b["hypotheses"]["H3"]["verdict"] == "SUPPORTED"
    assert (ROOT / "site" / "vendor" / "d3.v7.min.js").is_file()
    assert (ROOT / "site" / "index.html").is_file()
