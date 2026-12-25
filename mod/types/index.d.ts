// The mod's $.state contract. `claude plugin validate` holds every $.state key
// the module uses to this file.

export type Severity = 'block' | 'warn'
export type CheckState = 'pass' | 'fail' | 'unknown'

export type HookFinding = {
  rule_id: string
  severity: Severity
  message: string
  tool: string
  target: string
}

export type HealthSnapshot = {
  lint: CheckState
  typecheck: CheckState
  deadcode: CheckState
  conventions: CheckState
  tests: CheckState
  lastAction: string | null
}

declare module 'claude-code' {
  interface PluginState {
    'mods-101-guardrails': {
      findings: Shaped<HookFinding[]>
      health: Shaped<HealthSnapshot>
    }
  }
}
