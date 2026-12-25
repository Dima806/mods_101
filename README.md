# mods_101

**Claude Mods 101: turn your house rules from advice into a boundary.**

Every repo carries a `CLAUDE.md` full of house rules: use uv not pip, run ruff and
ty and pytest, write arenas that measure against planted truth, no em dashes. These
are *advice*, and advice is read once and then drifts out of an agent's attention as
the context fills with the actual work. The agent that read "uv, never pip" forty
tool calls ago will, under load, type `pip install`. The document did not stop it.

A **Claude mod** is a modification to Claude's own interface and behaviour inside
Claude Code. This project builds one that hooks the tool call: the moment the agent
tries to run a command or write a file, the hook inspects it and blocks a certain
violation *before it lands*, or warns on a heuristic one. The same rule, moved from
prose into a hook, goes from a suggestion to a boundary that cannot be skipped.

![Advice vs enforcement](outputs/figures/nb05_headline.png)

> Same sequence of tool calls, run twice. Under advice (CLAUDE.md only) every
> violation lands. Under the mod, every one is caught, with zero false blocks.

## Where mods run

Mods run in **Claude Code** (the terminal) and the **Desktop Code tab**. They do
*not* run in a plain Claude chat; nothing in a chat can load one. A 2-CPU GitHub
Codespace is a valid home because Claude Code runs in its terminal, so the mod is
both built and loaded there.

## The three rules

Each rule lives once, in `src/rules/spec.py`, and is read by both the Python harness
and the Node hooks module, so they cannot drift.

| rule | scope | severity | what it catches |
|------|-------|----------|-----------------|
| `uv_not_pip` | Bash command | block | a real `pip install` (pip, pip3, `python -m pip`, `sudo pip`); the recommended `uv pip install` is allowed |
| `no_em_dash` | Write / Edit | block | an em dash introduced in added text |
| `arena_assert` | test files | warn | a test asserting a literal constant instead of planted truth |

A rule `block`s only when a match is certain and `warn`s otherwise, so a false block
never stops real work (the certainty discipline). Measured on the planted fixtures:
**100% catch-rate, 0% false-block-rate**.

## What is in here

```
mod/        the mod: a hooks module, a repo-health pane, a status line, toasts, slash commands
src/        the Python harness: the shared rule spec, a twin detector, planted fixtures, the evaluation
app/        a Streamlit preview of the pane's health logic (the real UI is in Claude Code)
notebooks/  01..06, the build, plus _viz.py (shared chart style and save helpers)
tools/      check_conventions.py (house checks), vulture_whitelist.py
tests/      pytest: every violation caught, every clean case passed, advice vs enforced
outputs/    figures/ (PNG) and data/ (JSON) produced by the notebooks
```

![The pane for one state](outputs/figures/nb04_pane_mock.png)

## Quickstart

```bash
make setup       # uv sync, npm install in mod/, register the Jupyter kernel
make ci          # offline: lint + guardrails + tests + the Node hook tests
make run         # Streamlit preview of the pane logic
make notebooks   # execute notebooks 01..06 in place
make help        # every target
```

Everything is open-source, CPU-only, and needs no API, keys, or external data.
`make ci` runs fully offline (no live Claude Code required): it checks the rule
logic against planted fixtures in both Python and Node.

## Loading the mod in Claude Code

The mod lives in `mod/` and follows the current plugin-authoring API (a
`.claude-plugin/plugin.json` manifest, a `hooks/hooks.json`, and a
`hooks/register.tsx` module). Validate and load it from Claude Code:

```bash
claude plugin validate mod        # check the manifest and module
claude --plugin-dir "$(pwd)/mod"  # start a session with the mod on the plugin path
```

Once loaded, it adds a repo-health pane, a status line, toasts, and the slash
commands `/mods-pane`, `/mods-lint`, `/mods-guardrails`, `/mods-arena`, and
`/mods-notebooks`, and it guards every Bash, Write, and Edit tool call.

## One spec, three boundaries

The hook, the Python harness, and CI read the same rule spec. `src/rules/spec.py`
is the single source of truth; `make spec` generates `mod/hooks/rules/spec.json`
from it, and `make conventions` fails if the two drift or if the Node detectors
hardcode a pattern instead of reading the spec. That is the rule that keeps the
three boundaries honest.

![Which rule belongs where](outputs/figures/nb06_placement_quadrant.png)

## The notebooks

1. **What a mod is** - the surface, where it runs, and the pieces it can add.
2. **The hooks module** - a pre-tool-use hook and the smallest blocking rule.
3. **Rules at the moment of action** - the three rules against the planted fixtures.
4. **The pane and the status line** - the health model made always-visible.
5. **Advice vs enforcement** - the showpiece, measured on the same sequence.
6. **What to actually do** - which rule belongs in a hook, advice, or CI.

## Related projects

Part of the [Dima806](https://github.com/Dima806) `_101` and `_arena` series, which
share the same uv / ruff / ty / pytest tooling this mod enforces.

- [harness_101](https://github.com/Dima806/harness_101) - builds an agent harness
  from scratch; hooks on tool calls are harness-level control, and this mod is that
  control realized in Claude Code's own environment.
- [data_leakage_101](https://github.com/Dima806/data_leakage_101) - the same method
  this project uses: plant a known problem on purpose, then measure exactly what it
  costs.
- [semantic_duplication_101](https://github.com/Dima806/semantic_duplication_101) -
  mechanical code-quality detection (clones and "slop"), a cousin of the rule
  detectors here.
- [explainability_arena](https://github.com/Dima806/explainability_arena) and
  [feature_selection_arena](https://github.com/Dima806/feature_selection_arena) -
  arenas that measure against planted ground truth, the world the `arena_assert`
  rule defends.

## License

Apache-2.0. See [LICENSE](LICENSE).
