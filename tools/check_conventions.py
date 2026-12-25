"""House and project convention checks (mechanical, zero findings required).

Each check yields findings printed as ``path:locator: message``; a non-empty
result exits non-zero.

  no_em_dash            no literal em dash (U+2014) in tracked source, docs, or
                        notebook cell source
  uv_only               no real `pip install` in an executable context (Makefile,
                        pyproject, shell, devcontainer, CI) or a notebook shell cell
  notebook_numbering    notebooks are NN_name.ipynb with NN in 01..06, no duplicates
  rule_spec_single_src  mod/hooks/rules/spec.json matches src/rules/spec.py, and the
                        Node detectors read it rather than hardcoding the patterns

Docs and notebooks mention `pip install` only as the counter-example, so the
uv_only check scans executable contexts and real notebook shell installs (``!pip``
/ ``%pip``), never prose.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

EM_DASH = "\u2014"

_SKIP_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".ruff_cache",
    ".pytest_cache",
    ".mypy_cache",
    "outputs",
    ".llm",  # upstream PRD and notes: reference material, not authored project source
}
_TEXT_SUFFIXES = {
    ".py",
    ".md",
    ".toml",
    ".cfg",
    ".ini",
    ".mjs",
    ".cjs",
    ".js",
    ".ts",
    ".tsx",
    ".json",
    ".yaml",
    ".yml",
}
_EXEC_SUFFIXES = {".sh", ".toml", ".cfg", ".ini"}
_EXEC_DIRS = {".devcontainer", ".github"}
_NOTEBOOK_SHELL_PIP = re.compile(
    r"^\s*[!%]\s*(?:sudo\s+)?(?:python[\d.]*\s+-m\s+)?pip[\d]*\s+install"
)


def _iter_files() -> list[Path]:
    """Every tracked-ish file, skipping build and output directories."""
    out: list[Path] = []
    for path in REPO.rglob("*"):
        if not path.is_file():
            continue
        if any(part in _SKIP_DIRS for part in path.relative_to(REPO).parts):
            continue
        if path.name.endswith(".nbconvert.ipynb"):
            continue
        out.append(path)
    return out


def _rel(path: Path) -> str:
    return str(path.relative_to(REPO))


def _notebook_sources(path: Path) -> list[tuple[int, str, str]]:
    """Return (cell_index, cell_type, source) for each cell of a notebook."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    cells = doc.get("cells", []) if isinstance(doc, dict) else []
    out: list[tuple[int, str, str]] = []
    for index, cell in enumerate(cells):
        source = cell.get("source", "")
        text = "".join(source) if isinstance(source, list) else str(source)
        out.append((index, cell.get("cell_type", "code"), text))
    return out


def check_em_dash(files: list[Path]) -> list[str]:
    """No literal em dash in source, docs, or notebook cell source."""
    findings: list[str] = []
    for path in files:
        if path.suffix in _TEXT_SUFFIXES or path.name == "Makefile":
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if EM_DASH in line:
                    findings.append(
                        f"{_rel(path)}:{lineno}: literal em dash (use a comma or hyphen)"
                    )
        elif path.suffix == ".ipynb":
            for index, _kind, text in _notebook_sources(path):
                if EM_DASH in text:
                    findings.append(f"{_rel(path)}:cell{index}: literal em dash in cell source")
    return findings


def check_uv_only(files: list[Path]) -> list[str]:
    """No real pip install in an executable context or a notebook shell cell."""
    from src.rules.spec import RULES

    pip_rule = next(rule for rule in RULES if rule.id == "uv_not_pip")
    pip_re = re.compile(pip_rule.pattern)
    findings: list[str] = []
    for path in files:
        is_exec = (
            path.name == "Makefile"
            or path.suffix in _EXEC_SUFFIXES
            or any(part in _EXEC_DIRS for part in path.relative_to(REPO).parts)
        )
        if is_exec:
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if pip_re.search(line):
                    findings.append(f"{_rel(path)}:{lineno}: real pip install (use uv)")
        elif path.suffix == ".ipynb":
            for index, kind, text in _notebook_sources(path):
                if kind != "code":
                    continue
                for line in text.splitlines():
                    if _NOTEBOOK_SHELL_PIP.search(line):
                        findings.append(
                            f"{_rel(path)}:cell{index}: notebook shell runs pip (use uv)"
                        )
    return findings


def check_notebook_numbering() -> list[str]:
    """Notebooks are NN_name.ipynb with NN in 01..06 and no duplicates."""
    notebooks_dir = REPO / "notebooks"
    if not notebooks_dir.is_dir():
        return []
    pattern = re.compile(r"^(0[1-6])_[a-z0-9_]+\.ipynb$")
    findings: list[str] = []
    seen: dict[str, str] = {}
    for path in sorted(notebooks_dir.glob("*.ipynb")):
        if path.name.endswith(".nbconvert.ipynb"):
            continue
        match = pattern.match(path.name)
        if match is None:
            findings.append(f"notebooks/{path.name}: name must be NN_name.ipynb with NN in 01..06")
            continue
        number = match.group(1)
        if number in seen:
            findings.append(
                f"notebooks/{path.name}: duplicate number {number} (also {seen[number]})"
            )
        seen[number] = path.name
    return findings


def check_single_source() -> list[str]:
    """spec.json matches the Python spec, and the Node detectors read it."""
    from src.rules.spec import as_payload, spec_json_path

    findings: list[str] = []
    spec_file = spec_json_path()
    if not spec_file.exists():
        return [f"{_rel(spec_file)}: missing (run `make spec`)"]
    try:
        on_disk = json.loads(spec_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{_rel(spec_file)}: invalid JSON ({exc})"]
    if on_disk != as_payload():
        findings.append(f"{_rel(spec_file)}: drifted from src/rules/spec.py (run `make spec`)")

    detectors = REPO / "mod" / "hooks" / "rules" / "detectors.mjs"
    if not detectors.exists():
        findings.append(f"{_rel(detectors)}: missing Node detector module")
        return findings
    text = detectors.read_text(encoding="utf-8")
    if "spec.json" not in text:
        findings.append(f"{_rel(detectors)}: must read spec.json (the single source of truth)")
    for rule in as_payload():
        if rule["pattern"] in text:
            findings.append(
                f"{_rel(detectors)}: hardcodes the '{rule['id']}' pattern; read it from spec.json"
            )
    return findings


def run_checks() -> dict[str, list[str]]:
    """Run every convention check and return findings grouped by check name."""
    files = _iter_files()
    return {
        "no_em_dash": check_em_dash(files),
        "uv_only": check_uv_only(files),
        "notebook_numbering": check_notebook_numbering(),
        "rule_spec_single_src": check_single_source(),
    }


def main() -> int:
    """Print findings and return the process exit code."""
    grouped = run_checks()
    total = sum(len(v) for v in grouped.values())
    for name, findings in grouped.items():
        mark = "ok" if not findings else f"{len(findings)} findings"
        print(f"[{mark:>12}] {name}")
        for finding in findings:
            print(f"    {finding}")
    if total:
        print(f"\n{total} convention finding(s). Fix them or run `make spec`.")
        return 1
    print("\nAll conventions pass (zero findings).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
