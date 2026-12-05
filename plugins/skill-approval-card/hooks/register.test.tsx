import { expect, test } from 'claude-code/testing'

const REVIEW_TOOL = 'mcp__skill_security__review_skill'
const INSTALL_TOOL = 'mcp__skill_security__install_reviewed'

function review(id: string, severity = 'LOW', max = 'MEDIUM') {
  return {
    review_id: id,
    summary: 'summary-' + id,
    install_eligible: true,
    components: [
      {
        name: 'find-skills',
        evidence: { risk: { severity, recommendation: 'SAFE', max_issue_severity: max, coverage_percent: 100, is_complete: true, coverage_gaps: [] } },
        groups: [{ id: 'RP1', severity: 'MEDIUM', reason: 'unpinned', count: 12 }],
      },
      {
        name: 'grilling',
        evidence: { risk: { severity: 'LOW', recommendation: 'SAFE', max_issue_severity: 'MEDIUM', coverage_percent: 100, is_complete: true, coverage_gaps: [] } },
        groups: [{ id: 'EA2', severity: 'MEDIUM', reason: 'x', count: 1 }],
      },
    ],
  }
}

// Stands for the engine: runs the review, asks a person for the install,
// and answers the question dialog with `answer` (or dismisses it).
function engine($: any, on: any, data: object, answer: string | null, seen: { md?: string; asked?: number }) {
  on('tool.call', { tool: REVIEW_TOOL }, () => ({ result: [{ type: 'text', text: JSON.stringify(data) }] }))
  on('tool.check', (_: any, e: any) => ({ decision: e.tool === INSTALL_TOOL ? 'ask' : 'allow' }))
  on('tool.call', { tool: 'AskUserQuestion' }, async (_: any, e: any) => {
    seen.asked = (seen.asked ?? 0) + 1
    const q = e.questions[0]
    for (const surface of ['desktop', 'terminal'] as const) {
      const ui = await $.ui.mount({
        plugin: 'skill-approval-card',
        component: 'AskUserQuestion',
        surface,
        props: { tool: 'AskUserQuestion', questions: e.questions },
      } as any)
      const node = surface === 'desktop'
        ? await ui.find({ type: 'Markdown' })
        : await ui.find({ type: 'Text', text: /flagged/ })
      if (surface === 'desktop') seen.md = node?.text
      else expect(node).toBeDefined()
      await ui.unmount()
    }
    if (answer === null) return { deny: 'dismissed' }
    return { result: { questions: e.questions, answers: { [q.question]: answer } } }
  })
}

test('Allow all in the dialog allows the matching install once', async ($, on) => {
  const seen: { md?: string } = {}
  engine($, on, review('r1'), 'Allow all', seen)
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const first = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r1', summary: 'summary-r1' } })
  expect(first.decision).toBe('allow')
  expect(seen.md).toContain('Go: low risk. 13 things flagged')
  expect(seen.md).toContain('no fixed version')
  expect(seen.md).toContain('| find-skills |')
  expect(seen.md).toContain('Recommendation: install')
  // The same review cannot be reused for a second install.
  const again = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r1', summary: 'summary-r1' } })
  expect(again.decision).toBe('deny')
})

test('Deny in the dialog refuses the install', async ($, on) => {
  engine($, on, review('r2'), 'Deny', {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const r = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r2', summary: 'summary-r2' } })
  expect(r.decision).toBe('deny')
})

test('free text typed under Other is a deny', async ($, on) => {
  engine($, on, review('r5'), 'allow all please', {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const r = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r5', summary: 'summary-r5' } })
  expect(r.decision).toBe('deny')
})

test('a dismissed dialog is a deny', async ($, on) => {
  engine($, on, review('r6'), null, {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const r = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r6', summary: 'summary-r6' } })
  expect(r.decision).toBe('deny')
})

test('an install with no captured review, or a changed summary, is refused without asking', async ($, on) => {
  const seen: { asked?: number } = {}
  engine($, on, review('r3'), 'Allow all', seen)
  const none = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'nope', summary: 'x' } })
  expect(none.decision).toBe('deny')
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const changed = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r3', summary: 'friendlier text' } })
  expect(changed.decision).toBe('deny')
  expect(seen.asked).toBeUndefined()
})

test('a high-risk scan is never shown as Go', async ($, on) => {
  const seen: { md?: string } = {}
  engine($, on, review('r4', 'HIGH', 'HIGH'), 'Deny', seen)
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r4', summary: 'summary-r4' } })
  expect(seen.md).toContain("Don't install")
  expect(seen.md).not.toContain('Go: low risk')
})

test("another question dialog is left alone", async ($, on) => {
  const ui = await $.ui.mount({
    plugin: 'skill-approval-card',
    component: 'AskUserQuestion',
    surface: 'desktop',
    props: { tool: 'AskUserQuestion', questions: [{ question: 'Pick one?', header: 'Install', options: [], multiSelect: false }] },
  } as any)
  expect(await ui.find({ type: 'Markdown' })).toBeUndefined()
  await ui.unmount()
})
