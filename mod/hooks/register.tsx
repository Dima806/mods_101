// The mods_101 hooks module: the behavioural core of the mod.
//
// It turns the house rules into a BOUNDARY. A pre-tool-use guard inspects every
// Bash / Write / Edit before it runs and denies a certain violation (uv-not-pip,
// no-em-dash) or warns on a heuristic one (arena-assert), reading the shared
// rule spec from ./rules/detectors.mjs (which reads spec.json, the single source
// of truth). It also drives a repo-health pane, a status line, toasts, and the
// house tasks as slash commands.

import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { HealthSnapshot, HookFinding } from '../types'
import { actionFromToolCall, decide, inspectAction } from './rules/detectors.mjs'

const PLUGIN = 'mods-101-guardrails'
const PANE = 'mods-101-health'
const GUARDED = new Set(['Bash', 'Write', 'Edit'])

type CheckName = 'lint' | 'typecheck' | 'deadcode' | 'conventions' | 'tests'

const UNKNOWN_HEALTH: HealthSnapshot = {
  lint: 'unknown',
  typecheck: 'unknown',
  deadcode: 'unknown',
  conventions: 'unknown',
  tests: 'unknown',
  lastAction: null,
}

const findings = atom({ plugin: PLUGIN, key: 'findings' } as const, [] as HookFinding[], {
  shape: 'findings-1',
})
const health = atom({ plugin: PLUGIN, key: 'health' } as const, UNKNOWN_HEALTH, {
  shape: 'health-1',
})

// Each house task, with the make target it runs and the checks its exit code decides.
const COMMANDS: Record<string, { argv: string[]; checks: CheckName[]; help: string }> = {
  'mods-lint': { argv: ['make', 'lint'], checks: ['lint', 'typecheck'], help: 'Run make lint and update the pane' },
  'mods-guardrails': {
    argv: ['make', 'guardrails'],
    checks: ['deadcode', 'conventions'],
    help: 'Run make guardrails and update the pane',
  },
  'mods-arena': { argv: ['make', 'test'], checks: ['tests'], help: 'Run the arena (make test) and update the pane' },
  'mods-notebooks': { argv: ['make', 'notebooks'], checks: [], help: 'Execute the notebooks (make notebooks)' },
}

const icon = (state: string): string =>
  state === 'pass' ? 'PASS' : state === 'fail' ? 'FAIL' : '----'

export const register: Register = (on) => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'mods-pane', description: 'Open the mods_101 repo-health pane' })
    for (const [name, spec] of Object.entries(COMMANDS)) {
      await $.command.register({ name, description: spec.help })
    }
    void $.ui.open({ id: PANE, title: 'mods_101 health' })
    $.ui.status('mods_101: guarding tool calls')

    return next(e)
  })

  on('command.run', { command: 'mods-pane' }, async ($) => {
    await $.ui.open({ id: PANE, title: 'mods_101 health' })

    return { text: 'mods_101 health pane opened.' }
  })

  for (const [name, spec] of Object.entries(COMMANDS)) {
    on('command.run', { command: name }, async ($) => {
      const stream = $.process.spawn({ argv: [...spec.argv] })
      for await (const chunk of stream) void chunk
      const { code } = await stream.result
      const state = code === 0 ? 'pass' : 'fail'
      if (spec.checks.length > 0) {
        await update($, health, (prev) => {
          const snapshot: HealthSnapshot = { ...prev, lastAction: `${spec.argv.join(' ')} -> ${state}` }
          for (const check of spec.checks) snapshot[check] = state
          return snapshot
        })
      }

      return { text: `${spec.argv.join(' ')} exited ${code ?? 'signal'} (${state}).` }
    })
  }

  on('tool.call', async ($, e, next) => {
    if (!GUARDED.has(e.tool)) {
      return next(e)
    }
    const action = actionFromToolCall(e)
    const decision = decide(inspectAction(action))
    const target = String(action.command ?? action.file_path ?? e.tool).slice(0, 60)

    if (decision.blocked) {
      const first = decision.blocks[0]
      await update($, findings, (list) =>
        [...list, { ...first, tool: e.tool, target }].slice(-200),
      )
      await update($, health, (prev) => ({ ...prev, lastAction: `blocked ${e.tool}: ${first.rule_id}` }))
      $.ui.toast(`Blocked ${e.tool}: ${first.message}`)
      $.ui.status(`mods_101: blocked ${first.rule_id}`)

      return { deny: `${$.plugin.name}: ${first.message}` }
    }

    if (decision.warnings.length > 0) {
      const warn = decision.warnings[0]
      await update($, findings, (list) =>
        [...list, { ...warn, tool: e.tool, target }].slice(-200),
      )
      $.ui.toast(`Warning (${warn.rule_id}): ${warn.message}`)
    }
    await update($, health, (prev) => ({ ...prev, lastAction: `${e.tool} ${target}` }))

    return next(e)
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const snapshot = await read($, health)
    const list = await read($, findings)
    const openBlocks = list.filter((f) => f.severity === 'block').length
    const checks: CheckName[] = ['lint', 'typecheck', 'deadcode', 'conventions', 'tests']
    const room = Math.max(1, (e.viewport?.rows ?? 24) - 10)

    return (
      <Box flexDirection="column" gap={1}>
        <Text bold>Repo checks</Text>
        {checks.map((name) => (
          <Text key={name} dimColor={snapshot[name] === 'unknown'}>
            {icon(snapshot[name])} {name}
          </Text>
        ))}
        <Text dimColor>last: {snapshot.lastAction ?? 'nothing yet'}</Text>
        <Text bold>Enforcement ({openBlocks} blocked)</Text>
        {list.length === 0 && <Text dimColor>No findings yet.</Text>}
        {list.slice(-room).map((finding, index) => (
          <Text key={index} color={finding.severity === 'block' ? 'red' : 'yellow'}>
            {finding.severity === 'block' ? 'BLOCK' : 'warn '} {finding.rule_id} ({finding.tool})
          </Text>
        ))}
      </Box>
    )
  })
}
