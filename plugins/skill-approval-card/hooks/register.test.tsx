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
        about: 'Helps find and install agent skills. Use when asked how to do something.',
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

// Stands for the engine: returns the review, and gives install_reviewed the
// host's own decision (`hostDecision`, normally "ask" because the tool
// requires a person). Counts any question dialog the mod might open.
function engine(on: any, data: object, seen: { asked?: number }, hostDecision = 'ask') {
  on('tool.call', { tool: REVIEW_TOOL }, () => ({ result: [{ type: 'text', text: JSON.stringify(data) }] }))
  on('tool.call', { tool: INSTALL_TOOL }, () => ({ result: 'installed' }))
  on('tool.check', (_: any, e: any) => ({ decision: e.tool === INSTALL_TOOL ? hostDecision : 'allow' }))
  on('tool.call', { tool: 'AskUserQuestion' }, () => {
    seen.asked = (seen.asked ?? 0) + 1
    return { deny: 'the card must not ask its own question' }
  })
}

// Reads the card band as the person sees it on each surface.
async function band($: any) {
  const out: { md: string; points: string[]; empty: boolean } = { md: '', points: [], empty: true }
  for (const surface of ['desktop', 'terminal'] as const) {
    const ui = await $.ui.mount({
      plugin: 'skill-approval-card',
      component: 'AbovePrompt',
      surface,
      props: { hasSurvey: false, isCollapsed: false, isWorking: true },
    } as any)
    const title = await ui.find({ type: 'Text', text: /skill install/ })
    if (surface === 'desktop') {
      out.empty = title === undefined
      const parts = []
      for (const text of [/Go: low risk|Don't install|Your call/, /no fixed version/, /^find-skills$/, /^Recommendation/, /Claude's take/]) {
        parts.push((await ui.find({ type: 'Text', text }))?.text ?? '')
      }
      out.md = parts.join(' / ')
      out.points = (await ui.findAll({ type: 'Text' }))
        .map((t: any) => String(t.text ?? '').trim())
        .filter((t: string) => t.startsWith('•'))
    } else if (!out.empty) {
      expect(await ui.find({ type: 'Text', text: /flagged/ })).toBeDefined()
    }
    await ui.unmount()
  }
  return out
}

test("a matching review shows the card and leaves the decision to Claude's prompt", async ($, on) => {
  const seen: { asked?: number } = {}
  engine(on, review('r1'), seen)
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const first = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r1', summary: 'summary-r1' } })
  expect(first.decision).toBe('ask')
  const card = await band($)
  expect(card.md).toContain('Go: low risk. 13 things flagged')
  expect(card.md).toContain('no fixed version')
  expect(card.md).toContain('find-skills')
  expect(card.md).toContain('Recommendation: install')
  expect(seen.asked).toBeUndefined()
  // The same review cannot be reused for a second install.
  const again = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r1', summary: 'summary-r1' } })
  expect(again.decision).toBe('deny')
})

test('the card never allows by itself, even if the host would', async ($, on) => {
  engine(on, review('r2'), {}, 'allow')
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const r = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r2', summary: 'summary-r2' } })
  expect(r.decision).toBe('ask')
})

test('a host deny stays a deny and shows no card', async ($, on) => {
  engine(on, review('r5'), {}, 'deny')
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const r = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r5', summary: 'summary-r5' } })
  expect(r.decision).toBe('deny')
  expect((await band($)).empty).toBe(true)
})

test('the card goes away once the install has run', async ($, on) => {
  engine(on, review('r6'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r6', summary: 'summary-r6' } })
  expect((await band($)).empty).toBe(false)
  await $.tool.call({ tool: INSTALL_TOOL, target: 'core', host: 'claude' } as any)
  expect((await band($)).empty).toBe(true)
})

test('the card goes away when another tool is checked (for example after a Deny)', async ($, on) => {
  engine(on, review('r7'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r7', summary: 'summary-r7' } })
  expect((await band($)).empty).toBe(false)
  await $.tool.check({ tool: 'Read', input: { file_path: 'x' } })
  expect((await band($)).empty).toBe(true)
})

test('an install with no captured review, or a changed summary, is refused', async ($, on) => {
  const seen: { asked?: number } = {}
  engine(on, review('r3'), seen)
  const none = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'nope', summary: 'x' } })
  expect(none.decision).toBe('deny')
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const changed = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r3', summary: 'friendlier text' } })
  expect(changed.decision).toBe('deny')
  expect((await band($)).empty).toBe(true)
  expect(seen.asked).toBeUndefined()
})

test('an install without a summary still needs a captured review and shows the card', async ($, on) => {
  engine(on, review('r12'), {})
  const none = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r12' } })
  expect(none.decision).toBe('deny')
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const r = await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r12' } })
  expect(r.decision).toBe('ask')
  expect((await band($)).empty).toBe(false)
})

test('a high-risk scan is never shown as Go', async ($, on) => {
  engine(on, review('r4', 'HIGH', 'HIGH'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r4', summary: 'summary-r4' } })
  const card = await band($)
  expect(card.md).toContain("Don't install")
  expect(card.md).not.toContain('Go: low risk')
})

function cleanReview(id: string, max: string) {
  return {
    review_id: id,
    summary: 'summary-' + id,
    install_eligible: true,
    components: [{
      name: 'find-skills',
      evidence: { risk: { severity: 'LOW', recommendation: 'SAFE', max_issue_severity: max, coverage_percent: 100, is_complete: true, coverage_gaps: [] } },
      groups: [],
    }],
  }
}

test('a clean scan whose highest finding is NONE is shown as Go', async ($, on) => {
  engine(on, cleanReview('r9', 'NONE'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r9', summary: 'summary-r9' } })
  const card = await band($)
  expect(card.md).toContain('Go: low risk')
})

test('an unknown highest-finding value still asks', async ($, on) => {
  engine(on, cleanReview('r10', 'ODD'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r10', summary: 'summary-r10' } })
  const card = await band($)
  expect(card.md).toContain('Your call')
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
  expect((await band($)).empty).toBe(true)
})

test("Claude's note is accepted for a captured review and shown on the card", async ($, on) => {
  engine(on, review('r9'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const noted = await $.tool.call({
    tool: 'mcp__skill-approval-card__explain_review',
    review_id: 'r9',
    notes: { 'find-skills': 'pin the download version' },
  } as any)
  expect(JSON.stringify(noted)).toContain('Notes attached')
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r9', summary: 'summary-r9' } })
  expect((await band($)).md).toContain("Claude's take: pin the download version")
})

test('a long note is cut at a whole word with an ellipsis', async ($, on) => {
  engine(on, review('r11'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const long = 'Your own workflow skill. ' + 'The only change is a new step that checks the guard first. '.repeat(4)
  await $.tool.call({ tool: 'mcp__skill-approval-card__explain_review', review_id: 'r11', notes: { 'find-skills': long } } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r11', summary: 'summary-r11' } })
  const take = (await band($)).md.split(' / ').find(p => p.includes("Claude's take")) ?? ''
  expect(take.endsWith('…')).toBe(true)
  expect(take.length).toBeLessThan(200)
  expect(/\s…$/.test(take)).toBe(false)
})

test('each finding is its own point with its risk level', async ($, on) => {
  const data = review('r10', 'MEDIUM', 'HIGH') as any
  data.components[0].groups = [
    { id: 'AS1', severity: 'HIGH', reason: 'long scanner text that gets cut off', count: 2 },
    { id: 'SCAN_REVIEW', severity: 'MEDIUM', reason: 'x', count: 1 },
  ]
  engine(on, data, {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r10', summary: 'summary-r10' } })
  expect((await band($)).points).toEqual([
    '• High · Reads Claude/Codex settings folders, which can hold keys and personal settings (2 places)',
    '• Medium · Has wording like "don\'t ask the user" (usually: don\'t ask twice)',
  ])
})

test('each skill shows what it does, from the real review, before its findings', async ($, on) => {
  engine(on, review('r13'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r13' } })
  const ui = await $.ui.mount({
    plugin: 'skill-approval-card',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: true },
  } as any)
  const texts = (await ui.findAll({ type: 'Text' })).map((t: any) => String(t.text ?? '').trim())
  await ui.unmount()
  const about = texts.indexOf('What it does (from its SKILL.md): Helps find and install agent skills. Use when asked how to do something.')
  expect(about).toBeGreaterThan(texts.indexOf('find-skills'))
  expect(about).toBeLessThan(texts.findIndex((t: string) => t.includes('no fixed version')))
  // A skill with no description shows no empty line.
  expect(texts.filter((t: string) => t.startsWith('What it does')).length).toBe(1)
})

test('a long or noisy description is one short line', async ($, on) => {
  const data = review('r14') as any
  data.components[0].about = 'Red\u001b[31m text\u0007 ' + 'word '.repeat(80)
  engine(on, data, {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r14' } })
  const ui = await $.ui.mount({
    plugin: 'skill-approval-card',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: true },
  } as any)
  const line = String((await ui.find({ type: 'Text', text: /What it does/ }))?.text ?? '').trim()
  await ui.unmount()
  expect(line.startsWith('What it does (from its SKILL.md): Red text word')).toBe(true)
  expect(line.endsWith('…')).toBe(true)
  expect(line.length).toBeLessThan(340)
  expect(/[\u0000-\u001f]/.test(line)).toBe(false)
})

test("Claude's plain summary is the only 'What it does' line when sent", async ($, on) => {
  engine(on, review('r15'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const long = 'Finds skills for you and installs them after a check. '.repeat(10)
  const noted = await $.tool.call({
    tool: 'mcp__skill-approval-card__explain_review',
    review_id: 'r15',
    summaries: { 'find-skills': long },
  } as any)
  expect(JSON.stringify(noted)).toContain('Notes attached')
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r15' } })
  const ui = await $.ui.mount({
    plugin: 'skill-approval-card',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: true },
  } as any)
  const texts = (await ui.findAll({ type: 'Text' })).map((t: any) => String(t.text ?? '').trim())
  await ui.unmount()
  const mine = texts.findIndex((t: string) => t.startsWith("What it does (Claude's summary): Finds skills"))
  expect(mine).toBeGreaterThan(texts.indexOf('find-skills'))
  expect(mine).toBeLessThan(texts.findIndex((t: string) => t.includes('no fixed version')))
  // The skill's own description is not shown beside Claude's summary.
  expect(texts.some((t: string) => t.includes('Helps find and install'))).toBe(false)
  // A summary over 400 characters is cut at a whole word.
  expect(texts[mine].endsWith('…')).toBe(true)
  expect(texts[mine].length).toBeLessThan(440)
  // A summary of 300 characters or less is shown whole.
  expect(texts.filter((t: string) => t.startsWith('What it does')).length).toBe(1)
})

test("a summary of up to 300 characters fits whole", async ($, on) => {
  engine(on, review('r16'), {})
  await $.tool.call({ tool: REVIEW_TOOL, target: 'core', host: 'claude' } as any)
  const text = ('Finds skills for a task and installs them after a security check. ').repeat(4).trim()
  expect(text.length).toBeLessThanOrEqual(300)
  await $.tool.call({ tool: 'mcp__skill-approval-card__explain_review', review_id: 'r16', summaries: { 'find-skills': text } } as any)
  await $.tool.check({ tool: INSTALL_TOOL, input: { review_id: 'r16' } })
  const ui = await $.ui.mount({
    plugin: 'skill-approval-card',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: true },
  } as any)
  const line = String((await ui.find({ type: 'Text', text: /Claude's summary/ }))?.text ?? '').trim()
  await ui.unmount()
  expect(line).toBe("What it does (Claude's summary): " + text)
})

test("a note for an unknown review is refused", async ($, on) => {
  const noted = await $.tool.call({
    tool: 'mcp__skill-approval-card__explain_review',
    review_id: 'nope',
    notes: { x: 'y' },
  } as any)
  expect(JSON.stringify(noted)).toContain('Unknown review_id')
})
