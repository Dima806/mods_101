// Types for detectors.mjs so the hooks module (register.tsx) type-checks.

export type Severity = 'block' | 'warn'
export type NormalizedAction = {
  tool: string
  command?: string
  file_path?: string
  text?: string
}
export type RuleFinding = { rule_id: string; severity: Severity; message: string }
export type Decision = { blocked: boolean; blocks: RuleFinding[]; warnings: RuleFinding[] }

export function loadSpec(path?: string): unknown[]
export function actionFromToolCall(event: Record<string, unknown>): NormalizedAction
export function inspectAction(action: NormalizedAction): RuleFinding[]
export function decide(findings: RuleFinding[]): Decision
export function evaluateAction(action: NormalizedAction): Decision
