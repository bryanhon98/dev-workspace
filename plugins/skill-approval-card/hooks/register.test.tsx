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
function engine($: any, on: any, data: object, answer: string | null, seen: { md?: string; asked?: number; points?: string[] }) {
  on('tool.call', { tool: REVIEW_TOOL }, () => ({ result: [{ type: 'text', text: JSON.stringify(data) }] }))
  on('tool.check', (_: any, e: any) => ({ decision: e.tool === INSTALL_TOOL ? 'ask' : 'allow' }))
  on('tool.call', { tool: 'AskUserQuestion' }, async (_: any, e: any) => {
    seen.asked = (seen.asked ?? 0) + 1
    const q = e.questions[0]
    for (const surface of ['desktop', 'terminal'] as const) {
      // The dialog is left as Claude Code draws it; the card is the band above the prompt.
      const band = await $.ui.mount({
        plugin: 'skill-approval-card',
        component: 'AbovePrompt',
        surface,
        props: { hasSurvey: false, isCollapsed: false, isWorking: true },
      } as any)
      expect(await band.find({ type: 'Text', text: /flagged/ })).toBeDefined()
      expect(await band.find({ type: 'Text', text: /skill install/ })).toBeDefined()
      if (surface === 'desktop') {
        // Collect the card's lines that the tests read, as one string.
        const parts = []
        for (const text of [/Go: low risk|Don't install|Your call/, /no fixed version/, /^find-skills$/, /^Recommendation/, /Claude's take/]) {
          parts.push((await band.find({ type: 'Text', text }))?.text ?? '')
        }
        seen.md = parts.join(' / ')
        seen.points = (await band.findAll({ type: 'Text' }))
          .map((t: any) => String(t.text ?? '').trim())
          .filter((t: string) => t.startsWith('•'))
      }
      await band.unmount()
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
  expect(seen.md).toContain('find-skills')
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
  expect(await ui.find({ type: 'Text', text: /skill install/ })).toBeUndefined()
  await ui.unmount()
})

test('the band is empty when no approval is open', async ($, on) => {
  const band = await $.ui.mount({
    plugin: 'skill-approval-card',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: false },
  } as any)
  expect(await band.find({ type: 'Text', text: /skill install/ })).toBeUndefined()
  await band.unmount()
})

test("Claude's note is accepted for a captured review and shown on the card", async ($, on) => {
  const seen: { md?: string } = {}
  engine($, on, review('r9'), 'Deny', seen)
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const noted = await $.tool.call({
    tool: 'mcp__skill-approval-card__explain_review',
    review_id: 'r9',
    notes: { 'find-skills': 'pin the download version' },
  } as any)
  expect(JSON.stringify(noted)).toContain('Notes attached')
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r9', summary: 'summary-r9' } })
  expect(seen.md).toContain("Claude's take: pin the download version")
})

test('each finding is its own point with its risk level', async ($, on) => {
  const data = review('r10', 'MEDIUM', 'HIGH') as any
  data.components[0].groups = [
    { id: 'AS1', severity: 'HIGH', reason: 'long scanner text that gets cut off', count: 2 },
    { id: 'SCAN_REVIEW', severity: 'MEDIUM', reason: 'x', count: 1 },
  ]
  const seen: { points?: string[] } = {}
  engine($, on, data, 'Deny', seen)
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r10', summary: 'summary-r10' } })
  expect(seen.points).toEqual([
    '• High · Reads Claude/Codex settings folders, which can hold keys and personal settings (2 places)',
    "• Medium · One part couldn't be fully checked (often a link outside the skill)",
    '• Medium · Has wording like "don\'t ask the user" (usually: don\'t ask twice)',
  ])
})

test("a note for an unknown review is refused", async ($, on) => {
  const noted = await $.tool.call({
    tool: 'mcp__skill-approval-card__explain_review',
    review_id: 'nope',
    notes: { x: 'y' },
  } as any)
  expect(JSON.stringify(noted)).toContain('Unknown review_id')
})
