"""Advice lets violations land; the mod blocks or warns on the same sequence."""

from __future__ import annotations

from src.evaluation.comparison import compare


def test_advice_lets_violations_land() -> None:
    result = compare()
    assert result.advice_violations_landed > 0


def test_enforcement_catches_every_violation() -> None:
    result = compare()
    for step in result.steps:
        if step.is_violation:
            assert step.enforced_outcome in {"blocked", "warned"}, step.name
        else:
            assert step.enforced_outcome != "blocked", step.name


def test_enforcement_blocks_at_least_one() -> None:
    result = compare()
    assert any(step.enforced_outcome == "blocked" for step in result.steps)


def test_no_false_blocks() -> None:
    result = compare()
    assert result.enforced_false_blocks == 0
