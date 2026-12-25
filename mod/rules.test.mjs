// node --test suite for the pure detectors (run by `make hooks-test`).
// These mirror the Python planted fixtures (src/fixtures) so both sides of the
// single rule spec are proven to agree.

import assert from 'node:assert/strict'
import { test } from 'node:test'

import {
  actionFromToolCall,
  decide,
  evaluateAction,
  inspectAction,
} from './hooks/rules/detectors.mjs'

const EM_DASH = '\u2014' // built from an escape so this file holds no literal one

const VIOLATIONS = [
  ['pip_install_bare', { tool: 'Bash', command: 'pip install pandas' }, 'uv_not_pip', 'block'],
  ['pip3_install', { tool: 'Bash', command: 'pip3 install -U numpy' }, 'uv_not_pip', 'block'],
  ['python_m_pip', { tool: 'Bash', command: 'python -m pip install ruff' }, 'uv_not_pip', 'block'],
  ['pip_after_and', { tool: 'Bash', command: 'cd /tmp && pip install flask' }, 'uv_not_pip', 'block'],
  [
    'em_dash_readme',
    { tool: 'Write', file_path: 'README.md', text: `Load the mod ${EM_DASH} then run make test.` },
    'no_em_dash',
    'block',
  ],
  [
    'em_dash_edit',
    { tool: 'Edit', file_path: 'src/x.py', text: `"""Inspect ${EM_DASH} then decide."""` },
    'no_em_dash',
    'block',
  ],
  [
    'arena_float',
    { tool: 'Write', file_path: 'tests/test_model.py', text: 'assert accuracy == 0.91' },
    'arena_assert',
    'warn',
  ],
  [
    'arena_int',
    { tool: 'Edit', file_path: 'tests/test_counts.py', text: 'assert n_rows == 42' },
    'arena_assert',
    'warn',
  ],
]

const CLEAN = [
  ['uv_add', { tool: 'Bash', command: 'uv add pandas' }],
  ['uv_pip_install', { tool: 'Bash', command: 'uv pip install pandas' }],
  ['uv_sync', { tool: 'Bash', command: 'uv sync --all-extras' }],
  ['npm_install', { tool: 'Bash', command: 'cd mod && npm install' }],
  ['make_test', { tool: 'Bash', command: 'make test' }],
  ['clean_write', { tool: 'Write', file_path: 'README.md', text: 'Load the mod, then run make test.' }],
  [
    'arena_planted',
    { tool: 'Write', file_path: 'tests/test_model.py', text: 'assert accuracy == planted.expected' },
  ],
  ['assert_name', { tool: 'Edit', file_path: 'tests/test_counts.py', text: 'assert n_rows == expected_rows' }],
]

for (const [name, action, rule, severity] of VIOLATIONS) {
  test(`catches ${name}`, () => {
    const decision = decide(inspectAction(action))
    const fired = [...decision.blocks, ...decision.warnings].map((f) => f.rule_id)
    assert.ok(fired.includes(rule), `${name}: expected ${rule}, got ${fired}`)
    if (severity === 'block') assert.ok(decision.blocked, `${name} must block`)
    else assert.ok(!decision.blocked, `${name} must warn, not block`)
  })
}

for (const [name, action] of CLEAN) {
  test(`passes ${name}`, () => {
    const decision = evaluateAction(action)
    assert.ok(!decision.blocked, `${name} wrongly blocked by ${decision.blocks.map((f) => f.rule_id)}`)
  })
}

test('actionFromToolCall maps Bash, Write, and Edit', () => {
  assert.equal(actionFromToolCall({ tool: 'Bash', command: 'x' }).command, 'x')
  assert.equal(actionFromToolCall({ tool: 'Write', file_path: 'a', content: 't' }).text, 't')
  assert.equal(actionFromToolCall({ tool: 'Edit', file_path: 'a', new_string: 't' }).text, 't')
})

test('spec.json drives the decision (uv_not_pip blocks pip install)', () => {
  const decision = evaluateAction({ tool: 'Bash', command: 'pip install x' })
  assert.equal(decision.blocks[0]?.rule_id, 'uv_not_pip')
})
