"""Run every planted fixture through the engine and score it against the labels.

catch-rate: of the planted violations, how many the expected rule caught.
false-block-rate: of the planted clean cases, how many were wrongly blocked.
Both are measured against ground truth, never asserted as a bare constant.
"""

from __future__ import annotations

from pydantic import BaseModel

from src.config import settings
from src.fixtures.clean import clean_cases
from src.fixtures.violations import violation_cases
from src.models import FixtureCase
from src.rules.engine import evaluate


class CaseResult(BaseModel):
    """What the engine did with one fixture, and whether that matched the label."""

    name: str
    is_violation: bool
    expect_rule: str | None
    fired_rules: list[str]
    blocked: bool
    caught: bool
    false_block: bool


class HarnessReport(BaseModel):
    """Aggregate scores over all fixtures."""

    total: int
    violations: int
    clean: int
    caught: int
    false_blocks: int
    catch_rate: float
    false_block_rate: float
    results: list[CaseResult]


def run_case(case: FixtureCase) -> CaseResult:
    """Score a single fixture against its label."""
    decision = evaluate(case.action)
    fired = [finding.rule_id for finding in decision.blocks + decision.warnings]
    caught = case.is_violation and case.expect_rule in fired
    false_block = (not case.is_violation) and decision.blocked
    return CaseResult(
        name=case.name,
        is_violation=case.is_violation,
        expect_rule=case.expect_rule,
        fired_rules=fired,
        blocked=decision.blocked,
        caught=caught,
        false_block=false_block,
    )


def run(cases: list[FixtureCase] | None = None) -> HarnessReport:
    """Run every fixture and aggregate the scores."""
    all_cases = cases if cases is not None else [*violation_cases(), *clean_cases()]
    results = [run_case(case) for case in all_cases]
    violations = [r for r in results if r.is_violation]
    clean = [r for r in results if not r.is_violation]
    caught = sum(1 for r in violations if r.caught)
    false_blocks = sum(1 for r in clean if r.false_block)
    return HarnessReport(
        total=len(results),
        violations=len(violations),
        clean=len(clean),
        caught=caught,
        false_blocks=false_blocks,
        catch_rate=(caught / len(violations) if violations else 1.0),
        false_block_rate=(false_blocks / len(clean) if clean else 0.0),
        results=results,
    )


def main() -> None:
    """Run the harness and write the report to outputs/data as JSON."""
    settings.ensure_dirs()
    report = run()
    path = settings.data_dir / "harness_report.json"
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    print(
        f"catch_rate={report.catch_rate:.2f} "
        f"false_block_rate={report.false_block_rate:.2f} -> {path}"
    )


if __name__ == "__main__":
    main()
