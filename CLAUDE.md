# Project: mods_101

**Claude Mods 101: turn your house rules from advice into a boundary.**

A hands-on build of a Claude MOD (a modification to Claude's own interface and
behaviour) that takes the house data-science workflow and its guardrails and makes
them live inside Claude Code: a pane beside the chat showing repo health, a status
line, slash commands for the common tasks, and the point of the whole thing, HOOKS
on tool calls that catch a convention violation at the instant the agent tries to
write it.

Deliverables: a Node hooks module (the mod), a Python test-and-fixture harness,
6 Jupyter notebooks, and a Streamlit preview of the pane logic. Built and run in a
2-CPU / 8 GB GitHub Codespace, no GPU.

## The thesis (keep this in view the whole way)

A rule written in CLAUDE.md is ADVICE. Advice is read once and then drifts out of
attention as the context fills with the actual work, so the agent that read "uv,
never pip" forty tool calls ago types `pip install` under load. The SAME rule as a
TOOL-CALL HOOK is a BOUNDARY: it fires at the moment of action and cannot be skipped.
CI catches the mistake late, after it is written and after more changes pile on top;
a pre-tool-use hook catches it before the write lands. The showpiece runs a realistic
sequence of tool calls twice, once with the rules only in CLAUDE.md and once with the
mod loaded, and shows, measured on planted fixtures, that the violation the document
allowed through stops.

## WHERE MODS RUN (say this to the user; never pretend otherwise)

- Mods run in CLAUDE CODE (terminal) and the DESKTOP CODE TAB. They do NOT run in a
  plain Claude chat; nothing in a chat can load one.
- A 2-CPU GitHub Codespace is a valid home because Claude Code runs in its TERMINAL.
  The mod is both built and loaded there.
- The README and notebook 01 must state this plainly.

## DO NOT INVENT MOD API NAMES (hard rule)

- The exact manifest fields and the hook event and field names come from the CURRENT
  plugin-authoring reference and the Claude Code docs at BUILD TIME, not from this
  file or the PRD.
- The mod is built with the current API: a hooks module `mod/hooks/register.tsx`
  (`export const register`), `on('tool.call', ...)` returning `{ deny }` or `next(e)`,
  a pane via `$.ui.open` plus a `ui.render` hook, `$.ui.status`, `$.ui.toast`, and
  `$.command.register`. Before you change anything under `mod/`, load the
  `plugin-authoring` skill and confirm the field names against the live reference,
  which wins over this file.
- This file specifies BEHAVIOUR and STRUCTURE only. Keep the rule LOGIC in plain Node
  and Python modules that are testable without the mod API, so the detectors survive
  API churn.

## Stack and hard constraints

- Node for the hooks module. Python 3.11+ with `uv` for the harness.
- Python deps: pydantic, pydantic-settings, pyyaml, matplotlib, plotly, streamlit.
- Dev deps: pytest, pytest-cov, ruff, ty, vulture, jupyter, ipykernel, nbconvert,
  nbclient.
- Package managers: `uv` for Python, `npm` for Node. NEVER pip (that is rule one, and
  the mod enforces it).
- ALL open-source. CPU only, 2 CPU / 8 GB / no GPU. NO model inference, NO API,
  NO keys, NO external data, NO registration.
- `src` is a repo-root package used without installation (`[tool.uv] package = false`,
  pytest `pythonpath = ["."]`). Notebooks run on the `python3` kernel. Node 24 runs the
  `.mjs` detectors and tests natively (no build step).

## Repository layout

```
mod/        the mod (loaded by Claude Code / the Desktop Code tab)
  .claude-plugin/plugin.json   manifest: name, version, types
  hooks/
    hooks.json      { "modules": ["./register.tsx"] }
    register.tsx    the hooks module: tool.call guards, pane, status line, toasts, commands
    rules/
      detectors.mjs   pure JS detectors (the Node twin of src/rules/engine.py)
      detectors.d.mts types so register.tsx type-checks
      spec.json       GENERATED from src/rules/spec.py by `make spec` (do not hand-edit)
  types/index.d.ts  the $.state contract (findings, health)
  rules.test.mjs    node --test over the detectors (make hooks-test)
  package.json      "type": "module", "test": "node --test"
src/        Python harness (imported as the `src` package, run from repo root)
  rules/spec.py     SINGLE SOURCE OF TRUTH for every rule (hooks + harness read it)
  rules/engine.py   the detectors in Python (twin of mod/hooks/rules/detectors.mjs)
  models.py         ToolAction, Finding, Decision, Severity, FixtureCase
  health.py         RepoHealth + sample states (src/data/health_states.yaml)
  fixtures/         violations.py and clean.py: PLANTED labelled cases
  evaluation/       harness.py (catch vs pass), comparison.py (advice vs enforced)
app/        streamlit_app.py: PREVIEW of the pane logic only (real UI is in Claude Code)
notebooks/  01..06 plus _viz.py (shared palette and save helpers)
tools/      check_conventions.py, vulture_whitelist.py
tests/      pytest over the harness and the rule specs
outputs/    figures/ (PNG) and data/ (JSON), written by the notebooks and make targets
```

## Mod surfaces

- Pane beside the chat: pass/fail of lint, type check, dead code, conventions, and
  tests; the open findings; and what the last tool call changed. It turns "is this
  repo healthy right now" from a thing you run `make` to learn into a thing that is
  always visible.
- Status line: branch, last check result, number of open findings.
- Toasts: fire when a hook blocks something or when a check flips state.
- Slash commands: `/mods-pane` (open the pane), and `/mods-lint`, `/mods-guardrails`,
  `/mods-arena`, `/mods-notebooks`, which run the matching make target via
  `$.process.spawn` and update the pane by its exit code.
- Hooks on tool calls: the behavioural core. The `tool.call` guard is where a rule
  becomes a boundary.

## The three starter rules (reading the shared spec)

Each rule is a small, independently testable detector. The spec for each (its name,
what it matches, and whether it blocks or warns) lives ONLY in `src/rules/spec.py`;
the hooks and the harness both read it, so they cannot drift apart.

- **uv_not_pip**: a real `pip install` (pip, pip3, `python -m pip`, `sudo pip`) is
  CERTAIN, so BLOCK it and return the `uv` correction before the command runs. A
  negative lookbehind lets the recommended `uv pip install` through.
- **no_em_dash**: an edit whose added text introduces an em dash is CERTAIN, so BLOCK
  it with the no-em-dash rule attached.
- **arena_assert**: a test file whose only assertion is against a literal constant
  (for example `assert score == 0.91`) instead of comparing to planted truth is a
  HEURISTIC, so WARN (never block) with the arena rule attached.

## The certainty discipline (the WITHHOLD rule)

A hook BLOCKS only when it is CERTAIN an action violates a rule. When it cannot be
certain, it WARNS rather than blocks, so a false block never stops real work. A false
block is a failure; the silent passage of a certain violation is also a failure. This
is a tested criterion, measured as catch-rate and false-block-rate against the planted
fixtures.

## Which rule goes where

- HOOK: mechanical, cheap, unambiguous, checkable from a single tool call (uv-not-pip,
  no-em-dash).
- ADVISORY (stays in prose): judgement calls a hook would get wrong.
- CI: expensive or whole-repo checks (dead code over the whole tree, the full suite).

The mod ADDS the moment-of-action boundary; it does not remove CI or advice. Do not
claim hooks replace CI.

## House conventions (mechanical, not prose)

`tools/check_conventions.py` must pass with ZERO findings. It enforces:

- NO em dashes (U+2014) in source, docs, or notebook cell source (this file included).
  Use commas, parentheses, or hyphens; write a needed em dash as `\u2014`.
- No real `pip install` in an executable context (Makefile, pyproject, shell,
  devcontainer, CI) or a notebook shell cell (`!pip` / `%pip`). Docs and notebooks may
  quote `pip install` as the counter-example, so prose is not scanned for it.
- Notebook files are `NN_name.ipynb` with NN in 01..06, no duplicate numbers.
- RULE-SPEC-SINGLE-SOURCE: `mod/hooks/rules/spec.json` must match `src/rules/spec.py`
  (regenerate with `make spec`), and the Node detectors read it rather than hardcoding
  the patterns.
- The `.llm/` directory (the upstream PRD) is reference material and is not scanned.

## Guardrails and make targets

- `make lint` = ruff format + ruff check --fix + ty check.
- `make deadcode` = vulture as an INVENTORY to review; do NOT auto-delete; the
  whitelist in `tools/vulture_whitelist.py` is hand-checked.
- `make conventions` = the convention checks above.
- `make guardrails` = deadcode + conventions.
- `make test` = pytest (fixtures through the rule logic).
- `make hooks-test` = the Node module's own tests.
- `make spec` = regenerate `mod/hooks/rules/spec.json` from `src/rules/spec.py`;
  `make fixtures` regenerates the spec then the planted fixtures.
- `make ci` = sync + lint + guardrails + test + hooks-test. Offline, no live Claude Code.
- `make run` = the Streamlit pane preview. `make notebooks` = execute 01..06 in place.
- `make setup` = first-time setup (uv sync, npm install in mod/, register the kernel).

## Testing and acceptance

- Tests verify REQUIRED BEHAVIOUR against planted fixtures: every planted violation is
  caught by its rule, every planted clean case passes with no false block, and the
  advice-vs-enforced contrast holds (advice lets violations through, the mod does
  not). Tests assert OUTCOMES, not that a function was called a certain way.
- Fixtures are LABELLED, so catch-rate and false-block-rate are measured against
  ground truth.
- Keep the rule spec in one place so the test, the hook, CI, and `make` all agree.

## Build order (notebooks 01 to 06)

1. `01_what_a_mod_is` the surface: what a mod is, where it runs, set up the Codespace
   terminal.
2. `02_the_hooks_module` wire a pre-tool-use hook; smallest rule, block a literal
   `pip install`.
3. `03_rules_at_the_moment_of_action` the three rules, shared specs, run the fixtures.
4. `04_the_pane_and_the_status_line` the health model, status line, and toasts, driven
   by the post-tool-use hook.
5. `05_advice_vs_enforcement` the showpiece, measured on planted fixtures.
6. `06_what_to_actually_do` which rule goes where, one spec for all boundaries, ship it
   in Claude Code.

## Notebooks and outputs

- Notebooks import `notebooks/_viz.py` for the shared (validated, colorblind-safe)
  palette and the `save_fig` / `save_json` helpers; it also puts the repo root on
  sys.path so `import src...` works from any directory.
- Every figure is saved as a PNG under `outputs/figures/`, and every textual or
  numerical input is saved as JSON under `outputs/data/`. Keep the total figure count
  at or under 19 (currently 15), and keep each figure legible (large fonts, direct
  value labels, status colors always paired with a text label, never color alone).

## Definition of done

- The mod loads in Claude Code and the Desktop Code tab and its surfaces appear.
- A `pip install` command is blocked or corrected before it runs (asserted on fixtures).
- uv-not-pip, no-em-dash, and arena-assert each catch their planted violations; every
  clean case passes; no false block (asserted).
- Hooks read the rule spec from one place; no duplicated spec (checked by the project
  rule).
- The pane reflects lint, type, dead-code, conventions, and test state.
- Advice-only lets violations through; the mod blocks them on the same sequence
  (asserted).
- `make lint`, `make test`, and `make hooks-test` pass with zero errors.
  `make conventions` has zero findings.
- Every notebook runs in under 4 minutes on a 2-CPU Codespace. All open-source, CPU,
  no GPU, no API, no keys.

## Working style and token rules

- Code-first and terse. Caveman mode is ON (see `.claude/skills/caveman.md`). Run
  `/compact` at notebook boundaries.
- No em dashes in anything you write, including commit messages and this file.
- Use `uv` for every Python invocation (`uv run ...`, `uv add ...`), never pip. Use
  `npm` inside `mod/`.
- Prefer editing the shared rule spec over touching a detector twice.
