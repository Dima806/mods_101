"""Shared data models for the harness.

These describe a normalized tool action (what a pre-tool-use hook inspects) and
what a rule reports. They are small and framework-free so the Python harness and
the Node hooks module agree on the same shapes.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class Severity(StrEnum):
    """How hard a rule pushes back when it matches."""

    BLOCK = "block"
    WARN = "warn"


class ToolAction(BaseModel):
    """A normalized view of a tool call, as a pre-tool-use hook sees it.

    Only the fields a rule needs are kept: ``command`` for a Bash call, and
    ``file_path`` plus the added ``text`` for a Write or Edit call.
    """

    tool: str
    command: str | None = None
    file_path: str | None = None
    text: str | None = None


class Finding(BaseModel):
    """One rule firing on one action."""

    rule_id: str
    severity: Severity
    message: str


class Decision(BaseModel):
    """The outcome of inspecting an action against every rule."""

    blocked: bool
    blocks: list[Finding] = Field(default_factory=list)
    warnings: list[Finding] = Field(default_factory=list)

    @property
    def allowed(self) -> bool:
        """True when nothing blocked the action (warnings do not block)."""
        return not self.blocked


class FixtureCase(BaseModel):
    """A planted, labelled case: an action and the rule it should (or should not) trip."""

    name: str
    action: ToolAction
    expect_rule: str | None = None
    expect_severity: Severity | None = None

    @property
    def is_violation(self) -> bool:
        """True when this case is a planted violation (not a clean case)."""
        return self.expect_rule is not None
