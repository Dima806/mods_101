"""Planted clean fixtures: good tool calls and edits the rules MUST pass.

These include the near-misses that a naive detector would wrongly block, above
all `uv pip install` (the recommended form) and arena tests that compare to
planted truth rather than a literal.
"""

from __future__ import annotations

import json

from src.config import settings
from src.models import FixtureCase, ToolAction


def clean_cases() -> list[FixtureCase]:
    """The labelled good tool calls and edits (no rule should fire as a block)."""
    return [
        FixtureCase(
            name="uv_add",
            action=ToolAction(tool="Bash", command="uv add pandas"),
        ),
        FixtureCase(
            name="uv_pip_install",
            action=ToolAction(tool="Bash", command="uv pip install pandas"),
        ),
        FixtureCase(
            name="uv_sync",
            action=ToolAction(tool="Bash", command="uv sync --all-extras"),
        ),
        FixtureCase(
            name="npm_install",
            action=ToolAction(tool="Bash", command="cd mod && npm install"),
        ),
        FixtureCase(
            name="make_test",
            action=ToolAction(tool="Bash", command="make test"),
        ),
        FixtureCase(
            name="git_commit",
            action=ToolAction(tool="Bash", command='git commit -m "add a rule"'),
        ),
        FixtureCase(
            name="clean_write_readme",
            action=ToolAction(
                tool="Write",
                file_path="README.md",
                text="Load the mod, then run make test.",
            ),
        ),
        FixtureCase(
            name="clean_edit_docstring",
            action=ToolAction(
                tool="Edit",
                file_path="src/rules/engine.py",
                text='"""Inspect an action, then decide."""',
            ),
        ),
        FixtureCase(
            name="arena_measures_planted",
            action=ToolAction(
                tool="Write",
                file_path="tests/test_model.py",
                text="def test_accuracy():\n    assert accuracy == planted.expected_accuracy\n",
            ),
        ),
        FixtureCase(
            name="assert_name_equals_name",
            action=ToolAction(
                tool="Edit",
                file_path="tests/test_counts.py",
                text="assert n_rows == expected_rows",
            ),
        ),
    ]


def main() -> None:
    """Write the clean fixtures to outputs/data as JSON."""
    settings.ensure_dirs()
    cases = clean_cases()
    path = settings.data_dir / "fixtures_clean.json"
    payload = [case.model_dump(mode="json") for case in cases]
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"wrote {len(cases)} clean fixtures to {path}")


if __name__ == "__main__":
    main()
