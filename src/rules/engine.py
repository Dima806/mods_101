"""Apply the shared rule specs to a tool action.

This is the Python twin of mod/hooks/rules: the same specs and the same
decision. The Node module reimplements this small loop in JavaScript, and both
are tested against the same planted fixtures, so they cannot drift.
"""

from __future__ import annotations

import re
from functools import lru_cache

from src.models import Decision, Finding, Severity, ToolAction
from src.rules.spec import RULES, RuleSpec

_Compiled = tuple[RuleSpec, "re.Pattern[str]", "re.Pattern[str] | None"]


@lru_cache(maxsize=1)
def _compiled() -> list[_Compiled]:
    """Compile every rule's pattern (and path filter) once."""
    out: list[_Compiled] = []
    for rule in RULES:
        path_re = re.compile(rule.path_filter) if rule.path_filter else None
        out.append((rule, re.compile(rule.pattern), path_re))
    return out


def inspect(action: ToolAction) -> list[Finding]:
    """Return every rule that fires on this action."""
    findings: list[Finding] = []
    for rule, pattern, path_re in _compiled():
        if rule.scope == "command":
            subject = action.command
        else:
            if action.text is None:
                continue
            if path_re is not None and not path_re.search(action.file_path or ""):
                continue
            subject = action.text
        if subject is not None and pattern.search(subject):
            findings.append(Finding(rule_id=rule.id, severity=rule.severity, message=rule.message))
    return findings


def decide(findings: list[Finding]) -> Decision:
    """Reduce findings to a block/warn/allow decision (the certainty discipline).

    A rule marked ``block`` stops the action; a rule marked ``warn`` never does,
    so a false block cannot stop real work.
    """
    blocks = [f for f in findings if f.severity is Severity.BLOCK]
    warnings = [f for f in findings if f.severity is Severity.WARN]
    return Decision(blocked=bool(blocks), blocks=blocks, warnings=warnings)


def evaluate(action: ToolAction) -> Decision:
    """Inspect an action and decide in one call."""
    return decide(inspect(action))
