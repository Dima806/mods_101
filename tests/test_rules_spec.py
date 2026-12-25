"""The rule specs are well-formed and the generated spec.json matches them."""

from __future__ import annotations

import json
import re

from src.models import ToolAction
from src.rules.engine import evaluate
from src.rules.spec import RULES, as_payload, spec_json_path


def test_rule_ids_unique() -> None:
    ids = [rule.id for rule in RULES]
    assert len(ids) == len(set(ids))


def test_fields_present_and_patterns_compile() -> None:
    for rule in RULES:
        assert rule.id and rule.title and rule.message and rule.pattern
        assert rule.scope in {"command", "edit"}
        re.compile(rule.pattern)  # must compile under Python re


def test_examples_round_trip() -> None:
    """Each rule catches its own example_violation and passes its example_clean."""
    for rule in RULES:
        if rule.scope == "command":
            violation = ToolAction(tool="Bash", command=rule.example_violation)
            clean = ToolAction(tool="Bash", command=rule.example_clean)
        else:
            path = "tests/test_x.py" if rule.path_filter else "notes.md"
            violation = ToolAction(tool="Write", file_path=path, text=rule.example_violation)
            clean = ToolAction(tool="Write", file_path=path, text=rule.example_clean)
        fired_violation = {
            f.rule_id for f in evaluate(violation).blocks + evaluate(violation).warnings
        }
        fired_clean = {f.rule_id for f in evaluate(clean).blocks + evaluate(clean).warnings}
        assert rule.id in fired_violation, f"{rule.id} missed its own example"
        assert rule.id not in fired_clean, f"{rule.id} fired on its clean example"


def test_spec_json_matches_source() -> None:
    path = spec_json_path()
    assert path.exists(), "run `make spec` to generate mod/hooks/rules/spec.json"
    on_disk = json.loads(path.read_text(encoding="utf-8"))
    assert on_disk == as_payload()
