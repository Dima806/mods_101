// Pure rule detectors for the mods_101 hooks module.
//
// The rule SPECS (patterns, severities, messages) live only in ./spec.json,
// which is generated from src/rules/spec.py by `make spec`. This file is the
// JavaScript twin of src/rules/engine.py: the same specs, the same decision,
// tested against the same planted fixtures (see ../../rules.test.mjs), so the
// two sides cannot drift. No pattern is hardcoded here; they are read from
// spec.json, which tools/check_conventions.py enforces.

import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const SPEC_PATH = fileURLToPath(new URL('./spec.json', import.meta.url))

export function loadSpec(path = SPEC_PATH) {
  const specs = JSON.parse(readFileSync(path, 'utf8'))
  return specs.map((rule) => ({
    id: rule.id,
    severity: rule.severity,
    scope: rule.scope,
    message: rule.message,
    re: new RegExp(rule.pattern),
    pathRe: rule.path_filter ? new RegExp(rule.path_filter) : null,
  }))
}

let cachedRules = null

function rules() {
  if (cachedRules === null) cachedRules = loadSpec()
  return cachedRules
}

// Map a tool.call event to the normalized action the rules inspect.
export function actionFromToolCall(event) {
  switch (event.tool) {
    case 'Bash':
      return { tool: 'Bash', command: event.command ?? '' }
    case 'Write':
      return { tool: 'Write', file_path: event.file_path, text: event.content ?? '' }
    case 'Edit':
      return { tool: 'Edit', file_path: event.file_path, text: event.new_string ?? '' }
    default:
      return { tool: event.tool }
  }
}

// Return every rule that fires on this action.
export function inspectAction(action) {
  const findings = []
  for (const rule of rules()) {
    let subject
    if (rule.scope === 'command') {
      subject = action.command
    } else {
      if (action.text === undefined || action.text === null) continue
      if (rule.pathRe && !rule.pathRe.test(action.file_path ?? '')) continue
      subject = action.text
    }
    if (subject !== undefined && subject !== null && rule.re.test(subject)) {
      findings.push({ rule_id: rule.id, severity: rule.severity, message: rule.message })
    }
  }
  return findings
}

// Reduce findings to a block/warn/allow decision (the certainty discipline):
// a `block` rule stops the action, a `warn` rule never does.
export function decide(findings) {
  const blocks = findings.filter((f) => f.severity === 'block')
  const warnings = findings.filter((f) => f.severity === 'warn')
  return { blocked: blocks.length > 0, blocks, warnings }
}

export function evaluateAction(action) {
  return decide(inspectAction(action))
}
