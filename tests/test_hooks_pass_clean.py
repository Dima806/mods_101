"""Every planted clean case passes with no false block (asserted)."""

from __future__ import annotations

import pytest

from src.evaluation.harness import run
from src.fixtures.clean import clean_cases
from src.models import FixtureCase
from src.rules.engine import evaluate


@pytest.mark.parametrize("case", clean_cases(), ids=lambda case: case.name)
def test_clean_not_blocked(case: FixtureCase) -> None:
    decision = evaluate(case.action)
    blockers = [f.rule_id for f in decision.blocks]
    assert not decision.blocked, f"{case.name} was wrongly blocked by {blockers}"


def test_harness_rates() -> None:
    """Over all fixtures: every violation caught, no clean case blocked."""
    report = run()
    assert report.catch_rate == 1.0
    assert report.false_block_rate == 0.0
