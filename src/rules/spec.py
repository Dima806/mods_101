r"""The single source of truth for every rule.

Both the Python harness (src/rules/engine.py) and the Node hooks module
(mod/hooks/rules) read these specs. The Node side reads the generated
mod/hooks/rules/spec.json; running this module (``make spec``) regenerates it,
and tools/check_conventions.py fails if the JSON drifts from this file.

Patterns are regex SOURCE strings restricted to syntax shared by Python ``re``
and JavaScript ``RegExp``. Any non-ASCII character is written as a ``\uXXXX``
escape so the generated JSON stays ASCII, and so no tracked file holds a literal
em dash (which is itself the ``no_em_dash`` rule).
"""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from src.models import Severity

# U+2014 EM DASH, built from an escape so this source file contains no literal one.
_EM_DASH = "\u2014"


class RuleSpec(BaseModel):
    """What a single rule matches and how hard it pushes back."""

    id: str
    title: str
    severity: Severity
    scope: str  # "command" (a Bash command) or "edit" (added text of a Write/Edit)
    pattern: str  # regex source, Python and JS compatible
    message: str
    path_filter: str | None = None  # edit scope only: file_path must match this regex
    example_clean: str
    example_violation: str


RULES: list[RuleSpec] = [
    RuleSpec(
        id="uv_not_pip",
        title="Use uv, not pip",
        severity=Severity.BLOCK,
        scope="command",
        # Match a real pip install (pip, pip3, python -m pip, sudo pip) but NOT the
        # recommended `uv pip install`: a negative lookbehind excludes the "uv " form.
        pattern=r"(?<!uv )(?<![\w.])pip[\d]*\s+install\b",
        message=(
            "Use uv, not pip. For a dependency run `uv add <pkg>`; for a one-off "
            "install into the environment run `uv pip install <pkg>`."
        ),
        example_clean="uv add requests",
        example_violation="pip install requests",
    ),
    RuleSpec(
        id="no_em_dash",
        title="No em dashes",
        severity=Severity.BLOCK,
        scope="edit",
        pattern=r"[\u2014]",
        message=(
            "No em dashes. Replace the em dash with a comma, parentheses, a colon, or a hyphen."
        ),
        example_clean="The pane updates live, always visible.",
        example_violation=f"The pane updates live {_EM_DASH} always visible.",
    ),
    RuleSpec(
        id="arena_assert",
        title="Arenas measure, they do not assert a constant",
        severity=Severity.WARN,
        scope="edit",
        pattern=r"assert\s+[\w.\[\]()]+\s*==\s*-?\d+(?:\.\d+)?",
        message=(
            "Arena rule: a test should measure against planted truth, not assert a "
            "hardcoded literal. Compare to the planted value, not the constant."
        ),
        path_filter=r"(^|/)(tests?/|test_|.*_test\.py)",
        example_clean="assert score == planted.expected_score",
        example_violation="assert score == 0.91",
    ),
]


def as_payload() -> list[dict]:
    """Return the specs as plain JSON-ready dicts (the Node contract)."""
    return [rule.model_dump(mode="json") for rule in RULES]


def spec_json_path() -> Path:
    """Where the generated Node-facing spec.json lives."""
    return Path(__file__).resolve().parents[2] / "mod" / "hooks" / "rules" / "spec.json"


def write_json(path: Path | None = None) -> Path:
    """Write the specs to spec.json (ASCII, stable key order) and return the path."""
    target = path or spec_json_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(as_payload(), indent=2, ensure_ascii=True, sort_keys=True)
    target.write_text(text + "\n", encoding="utf-8")
    return target


def main() -> None:
    """Regenerate spec.json from this file."""
    path = write_json()
    print(f"wrote {len(RULES)} rule specs to {path}")


if __name__ == "__main__":
    main()
