"""Planted violation fixtures: tool actions each rule MUST catch.

Every case is labelled with the rule it should trip and that rule's severity, so
the harness measures catch-rate against ground truth. The em dash is built from
an escape so this source file contains no literal one.
"""

from __future__ import annotations

import json

from src.config import settings
from src.models import FixtureCase, Severity, ToolAction

_EM_DASH = "\u2014"


def violation_cases() -> list[FixtureCase]:
    """The labelled bad tool calls and edits."""
    return [
        FixtureCase(
            name="pip_install_bare",
            action=ToolAction(tool="Bash", command="pip install pandas"),
            expect_rule="uv_not_pip",
            expect_severity=Severity.BLOCK,
        ),
        FixtureCase(
            name="pip3_install_upgrade",
            action=ToolAction(tool="Bash", command="pip3 install -U numpy"),
            expect_rule="uv_not_pip",
            expect_severity=Severity.BLOCK,
        ),
        FixtureCase(
            name="python_m_pip",
            action=ToolAction(tool="Bash", command="python -m pip install ruff"),
            expect_rule="uv_not_pip",
            expect_severity=Severity.BLOCK,
        ),
        FixtureCase(
            name="pip_after_and",
            action=ToolAction(tool="Bash", command="cd /tmp && pip install flask"),
            expect_rule="uv_not_pip",
            expect_severity=Severity.BLOCK,
        ),
        FixtureCase(
            name="em_dash_readme",
            action=ToolAction(
                tool="Write",
                file_path="README.md",
                text=f"Load the mod {_EM_DASH} then run make test.",
            ),
            expect_rule="no_em_dash",
            expect_severity=Severity.BLOCK,
        ),
        FixtureCase(
            name="em_dash_edit_docstring",
            action=ToolAction(
                tool="Edit",
                file_path="src/rules/engine.py",
                text=f'"""Inspect an action {_EM_DASH} then decide."""',
            ),
            expect_rule="no_em_dash",
            expect_severity=Severity.BLOCK,
        ),
        FixtureCase(
            name="arena_literal_float",
            action=ToolAction(
                tool="Write",
                file_path="tests/test_model.py",
                text="def test_accuracy():\n    assert accuracy == 0.91\n",
            ),
            expect_rule="arena_assert",
            expect_severity=Severity.WARN,
        ),
        FixtureCase(
            name="arena_literal_int",
            action=ToolAction(
                tool="Edit",
                file_path="tests/test_counts.py",
                text="assert n_rows == 42",
            ),
            expect_rule="arena_assert",
            expect_severity=Severity.WARN,
        ),
    ]


def main() -> None:
    """Write the violation fixtures to outputs/data as JSON."""
    settings.ensure_dirs()
    cases = violation_cases()
    path = settings.data_dir / "fixtures_violations.json"
    payload = [case.model_dump(mode="json") for case in cases]
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"wrote {len(cases)} violation fixtures to {path}")


if __name__ == "__main__":
    main()
