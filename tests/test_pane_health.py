"""The pane health model reflects the lint/type/deadcode/conventions/test state."""

from __future__ import annotations

from src.health import CHECKS, CheckState, load_samples


def test_samples_load() -> None:
    samples = load_samples()
    assert {"healthy", "pip_blocked", "tests_failing", "fresh_clone"} <= set(samples)


def test_healthy_sample_is_healthy() -> None:
    sample = load_samples()["healthy"]
    assert sample.is_healthy
    assert sample.failing == []
    assert len(sample.checks()) == len(CHECKS)


def test_failing_sample_reflected() -> None:
    sample = load_samples()["tests_failing"]
    assert not sample.is_healthy
    assert "tests" in sample.failing
    assert sample.checks()["tests"] is CheckState.FAIL
    assert "failing" in sample.status_line()


def test_fresh_clone_is_not_healthy() -> None:
    sample = load_samples()["fresh_clone"]
    assert not sample.is_healthy  # unknown is not pass
    assert sample.failing == []  # unknown is not fail either
