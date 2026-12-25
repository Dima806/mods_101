"""Harness configuration (pydantic-settings).

Defaults are correct when running from the repository root; any value can be
overridden with a ``MODS101_*`` environment variable.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_REPO_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    """Where things live and the small numeric budgets the project asserts on."""

    model_config = SettingsConfigDict(env_prefix="MODS101_")

    repo_root: Path = _REPO_ROOT
    outputs_dir: Path = _REPO_ROOT / "outputs"
    figures_dir: Path = _REPO_ROOT / "outputs" / "figures"
    data_dir: Path = _REPO_ROOT / "outputs" / "data"
    spec_json: Path = _REPO_ROOT / "mod" / "hooks" / "rules" / "spec.json"
    health_samples: Path = _REPO_ROOT / "src" / "data" / "health_states.yaml"
    min_confidence: int = Field(default=60, ge=0, le=100)
    notebook_timeout_s: int = Field(default=240, gt=0)

    def ensure_dirs(self) -> None:
        """Create the output directories if they do not exist yet."""
        for directory in (self.outputs_dir, self.figures_dir, self.data_dir):
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()
