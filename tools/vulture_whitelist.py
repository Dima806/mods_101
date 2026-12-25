"""Vulture whitelist: names reached in ways static analysis cannot see.

`make deadcode` runs vulture over src/ and app/. The names below are real but are
reached dynamically: pydantic model fields set by keyword and read in the tests,
the notebooks, or the Node hooks module; config fields read from the app and
notebooks; and model fields serialized to JSON. They are referenced here so
vulture treats them as used.

This is an INVENTORY aid, hand-checked, never an auto-delete list. Nothing
imports or executes this file; vulture only parses it.
"""

from __future__ import annotations

from src.config import Settings
from src.evaluation.comparison import Comparison, SequenceStep
from src.evaluation.harness import CaseResult, HarnessReport
from src.health import RepoHealth
from src.models import Decision, Finding, FixtureCase, ToolAction
from src.rules.spec import RuleSpec

_WHITELIST = (
    # config fields read from the app, notebooks, or reserved for overrides
    Settings.model_config,
    Settings.repo_root,
    Settings.outputs_dir,
    Settings.figures_dir,
    Settings.data_dir,
    Settings.spec_json,
    Settings.health_samples,
    Settings.min_confidence,
    Settings.notebook_timeout_s,
    # pane-health fields read via getattr(self, name) in RepoHealth.checks()
    RepoHealth.lint,
    RepoHealth.typecheck,
    RepoHealth.deadcode,
    RepoHealth.conventions,
    RepoHealth.tests,
    # normalized-action and finding fields (read by tests and the Node side)
    ToolAction.tool,
    ToolAction.command,
    ToolAction.file_path,
    ToolAction.text,
    Finding.rule_id,
    Finding.message,
    Decision.allowed,
    FixtureCase.expect_severity,
    FixtureCase.is_violation,
    # rule-spec fields consumed by the Node detectors and the notebooks
    RuleSpec.title,
    RuleSpec.example_clean,
    RuleSpec.example_violation,
    # evaluation report fields serialized to JSON for the notebooks
    CaseResult.fired_rules,
    HarnessReport.total,
    HarnessReport.results,
    SequenceStep.advice_outcome,
    Comparison.steps,
)
