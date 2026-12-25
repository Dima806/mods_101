"""The headline contrast: the same tool-call sequence under advice vs the mod.

Under ADVICE the rules live only in CLAUDE.md, so nothing stops a violation: it
lands. Under ENFORCEMENT the mod inspects each action and a certain violation is
blocked before it lands, while a heuristic one warns. Same sequence, measured.
"""

from __future__ import annotations

from pydantic import BaseModel

from src.config import settings
from src.fixtures.clean import clean_cases
from src.fixtures.violations import violation_cases
from src.models import FixtureCase
from src.rules.engine import evaluate

# A realistic session: mostly clean work with violations sprinkled in under load.
_SEQUENCE_NAMES: tuple[str, ...] = (
    "uv_sync",
    "clean_write_readme",
    "pip_install_bare",
    "uv_add",
    "em_dash_readme",
    "arena_measures_planted",
    "arena_literal_float",
    "uv_pip_install",
    "python_m_pip",
)


class SequenceStep(BaseModel):
    """One action, and what happened to it under each regime."""

    name: str
    is_violation: bool
    advice_outcome: str  # "landed" (a violation) or "clean"
    enforced_outcome: str  # "blocked", "warned", or "allowed"


class Comparison(BaseModel):
    """The advice-vs-enforcement result over one sequence."""

    steps: list[SequenceStep]
    advice_violations_landed: int
    enforced_violations_caught: int
    enforced_false_blocks: int


def realistic_sequence() -> list[FixtureCase]:
    """Build the mixed session from named fixtures, in order."""
    by_name = {case.name: case for case in [*violation_cases(), *clean_cases()]}
    return [by_name[name] for name in _SEQUENCE_NAMES]


def compare(sequence: list[FixtureCase] | None = None) -> Comparison:
    """Run the sequence under advice and under enforcement and tally the outcomes."""
    steps: list[SequenceStep] = []
    for case in sequence if sequence is not None else realistic_sequence():
        decision = evaluate(case.action)
        if decision.blocked:
            enforced = "blocked"
        elif decision.warnings:
            enforced = "warned"
        else:
            enforced = "allowed"
        steps.append(
            SequenceStep(
                name=case.name,
                is_violation=case.is_violation,
                advice_outcome="landed" if case.is_violation else "clean",
                enforced_outcome=enforced,
            )
        )
    return Comparison(
        steps=steps,
        advice_violations_landed=sum(1 for s in steps if s.is_violation),
        enforced_violations_caught=sum(
            1 for s in steps if s.is_violation and s.enforced_outcome in {"blocked", "warned"}
        ),
        enforced_false_blocks=sum(
            1 for s in steps if (not s.is_violation) and s.enforced_outcome == "blocked"
        ),
    )


def main() -> None:
    """Run the comparison and write it to outputs/data as JSON."""
    settings.ensure_dirs()
    result = compare()
    path = settings.data_dir / "advice_vs_enforced.json"
    path.write_text(result.model_dump_json(indent=2) + "\n", encoding="utf-8")
    print(
        f"advice: {result.advice_violations_landed} violations landed | "
        f"enforced: {result.enforced_violations_caught} caught, "
        f"{result.enforced_false_blocks} false blocks -> {path}"
    )


if __name__ == "__main__":
    main()
