"""The repo-health model the pane renders.

The pane beside the chat and the Streamlit preview both render a RepoHealth: the
pass/fail of each house check, the count of open findings, and what the last tool
call changed. Sample states live in src/data/health_states.yaml so the preview
can show the pane without running the checks.
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

import yaml
from pydantic import BaseModel

from src.config import settings

CHECKS: tuple[str, ...] = ("lint", "typecheck", "deadcode", "conventions", "tests")


class CheckState(StrEnum):
    """The state of one house check."""

    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


class RepoHealth(BaseModel):
    """A snapshot of the repo's health, as the pane shows it."""

    branch: str = "main"
    lint: CheckState = CheckState.UNKNOWN
    typecheck: CheckState = CheckState.UNKNOWN
    deadcode: CheckState = CheckState.UNKNOWN
    conventions: CheckState = CheckState.UNKNOWN
    tests: CheckState = CheckState.UNKNOWN
    open_findings: int = 0
    last_action: str | None = None

    def checks(self) -> dict[str, CheckState]:
        """The five house checks by name."""
        return {name: getattr(self, name) for name in CHECKS}

    @property
    def is_healthy(self) -> bool:
        """True when every check passes."""
        return all(state is CheckState.PASS for state in self.checks().values())

    @property
    def failing(self) -> list[str]:
        """The names of the checks that are failing."""
        return [name for name, state in self.checks().items() if state is CheckState.FAIL]

    def status_line(self) -> str:
        """A compact one-line status (branch, result, open findings)."""
        mark = "ok" if self.is_healthy else f"{len(self.failing)} failing"
        return f"[{self.branch}] {mark} | {self.open_findings} findings"


def load_samples(path: Path | None = None) -> dict[str, RepoHealth]:
    """Load the named sample repo-health states from YAML."""
    target = path or settings.health_samples
    raw = yaml.safe_load(target.read_text(encoding="utf-8"))
    return {name: RepoHealth(**data) for name, data in raw.items()}
