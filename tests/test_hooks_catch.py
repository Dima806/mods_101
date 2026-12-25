"""Every planted violation is caught by its expected rule (asserted)."""

from __future__ import annotations

import pytest

from src.fixtures.violations import violation_cases
from src.models import FixtureCase, Severity
from src.rules.engine import evaluate


@pytest.mark.parametrize("case", violation_cases(), ids=lambda case: case.name)
def test_violation_caught(case: FixtureCase) -> None:
    decision = evaluate(case.action)
    fired = {f.rule_id: f.severity for f in decision.blocks + decision.warnings}
    assert case.expect_rule in fired, (
        f"{case.name}: expected {case.expect_rule}, got {list(fired)}"
    )
    assert fired[case.expect_rule] == case.expect_severity
    if case.expect_severity is Severity.BLOCK:
        assert decision.blocked, f"{case.name}: a block-severity rule must block"
