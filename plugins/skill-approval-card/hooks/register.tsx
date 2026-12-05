import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Card, CardRow, Verdict } from '../types'

// The approval card for dev-workspace skill installs.
//
// Security model:
// - The card is built only from the real result of the skill_security
//   review_skill tool (captured here), never from text the model writes.
// - The decision is the person's answer in Claude's own question dialog
//   ($.ui.ask). The mod draws the plain-language table above that dialog.
//   Only the exact answer "Allow all" allows; anything else is a deny.
// - An install_reviewed call is allowed once per review_id, and only when its
//   summary is the one the scanner returned.
// - Anything unexpected (no matching review, changed summary, a second
//   request while one is open, a dismissed dialog, an error) is a deny.
// - Claude's notes are labeled as Claude's opinion and can never turn a
//   high-risk scanner result into "Go".

const REVIEW_TOOL = 'mcp__skill_security__review_skill'
const INSTALL_TOOL = 'mcp__skill_security__install_reviewed'
const ALLOW = 'Allow all'  // installs every listed skill together, or none
const DENY = 'Deny'
const HEADER = 'Install'

const pending = atom({ plugin: 'skill-approval-card', key: 'pending' } as const, null)

type Issue = { id?: string; severity?: string }
type Group = { id?: string; severity?: string; reason?: string; count?: number }
type Risk = {
  severity?: string
  recommendation?: string
  max_issue_severity?: string
  coverage_percent?: number
  is_complete?: boolean
  coverage_gaps?: Array<{ fatal?: boolean }>
}
type Component = { name: string; evidence?: { issues?: Issue[]; risk?: Risk }; groups?: Group[]; features?: string[] }
type Review = { review_id: string; summary: string; install_eligible?: boolean; components: Component[] }

// What each scanner finding means, in plain words.
const PLAIN: Record<string, string> = {
  LP3: "Can change files but doesn't declare it up front",
  EA2: "Has wording like \"don't ask the user\" (usually: don't ask twice)",
  RP1: 'Mentions a download command with no fixed version',
  SCAN_REVIEW: "One part couldn't be fully checked (often a link outside the skill)",
}

const RISK_WORD: Record<string, string> = { LOW: 'Low', MEDIUM: 'Medium', HIGH: 'High', CRITICAL: 'Critical' }
const RANK: Record<Verdict, number> = { go: 0, 'your-call': 1, no: 2 }

function parseReview(value: unknown, depth = 0): Review | null {
  if (depth > 4 || value === null || value === undefined) return null
  if (typeof value === 'string') {
    try {
      return parseReview(JSON.parse(value), depth + 1)
    } catch {
      return null
    }
  }
  if (Array.isArray(value)) {
    for (const item of value) {
      const found = parseReview(item, depth + 1)
      if (found) return found
    }
    return null
  }
  if (typeof value === 'object') {
    const v = value as Record<string, unknown>
    if (typeof v.review_id === 'string' && typeof v.summary === 'string' && Array.isArray(v.components)) {
      return v as unknown as Review
    }
    for (const key of ['text', 'content', 'structuredContent', 'result']) {
      const found = parseReview(v[key], depth + 1)
      if (found) return found
    }
  }
  return null
}

function verdictOf(c: Component): Verdict {
  const r = c.evidence?.risk ?? {}
  const sev = (r.severity ?? '').toUpperCase()
  const max = (r.max_issue_severity ?? '').toUpperCase()
  const rec = (r.recommendation ?? '').toUpperCase()
  if (['HIGH', 'CRITICAL'].includes(sev) || ['HIGH', 'CRITICAL'].includes(max) ||
      rec === 'DO_NOT_INSTALL' || r.is_complete === false) {
    return 'no'
  }
  const fatalGap = (r.coverage_gaps ?? []).some(g => g.fatal)
  if (sev === 'LOW' && rec === 'SAFE' && ['', 'LOW', 'MEDIUM'].includes(max) &&
      r.coverage_percent === 100 && !fatalGap) {
    return 'go'
  }
  return 'your-call'
}

function buildCard(review: Review, notes: Record<string, string>): Card {
  let verdict: Verdict = review.install_eligible === false ? 'no' : 'go'
  let flaggedTotal = 0
  const rows: CardRow[] = review.components.map(c => {
    const v = verdictOf(c)
    if (RANK[v] > RANK[verdict]) verdict = v
    const groups = c.groups ?? []
    const count = groups.reduce((n, g) => n + (g.count ?? 1), 0)
    flaggedTotal += count
    const max = (c.evidence?.risk?.max_issue_severity ?? 'LOW').toUpperCase()
    return {
      skill: c.name,
      risk: RISK_WORD[max] ?? max,
      flagged: count === 0 ? 'Nothing' : String(count),
      meaning: groups.length === 0 ? 'No findings'
        : groups.map(g => (g.id && PLAIN[g.id]) || g.reason || g.id || 'Finding').join('; '),
      claude: notes[c.name],
    }
  })
  const headline = verdict === 'go'
    ? `✅ Go: low risk. ${flaggedTotal} thing${flaggedTotal === 1 ? '' : 's'} flagged, none high-risk.`
    : verdict === 'no'
      ? "⛔ Don't install: the scanner found high-risk or unchecked parts."
      : '⚠️ Your call: something here needs a look before you decide.'
  const recommendation = verdict === 'go'
    ? 'Recommendation: install. Nothing high-risk was found; the flagged items are cautions to be aware of.'
    : verdict === 'no'
      ? "Recommendation: don't install unless you have checked the high-risk parts yourself."
      : 'Recommendation: read the flagged items first, and install only if you trust the source.'
  return { reviewId: review.review_id, verdict, headline, rows, recommendation }
}

function questionFor(card: Card): string {
  const names = card.rows.map(r => r.skill).join(', ')
  return `Install ${names}?`
}

const cellText = (s: string) => s.replace(/\|/g, '/').replace(/\s+/g, ' ')

function markdownOf(card: Card): string {
  const showClaude = card.rows.some(r => r.claude)
  const head = ['Skill', 'Risk', 'Flagged', 'What it means'].concat(showClaude ? ["Claude's take"] : [])
  const lines = [
    `**${card.headline}**`,
    '',
    `| ${head.join(' | ')} |`,
    `| ${head.map(() => '---').join(' | ')} |`,
    ...card.rows.map(r => {
      const cells = [r.skill, r.risk, r.flagged, r.meaning].concat(showClaude ? [r.claude ?? ''] : [])
      return `| ${cells.map(cellText).join(' | ')} |`
    }),
    '',
    `**${card.recommendation}**`,
  ]
  return lines.join('\n')
}

export const register: Register = on => {
  const reviews = new Map<string, Review>()
  const notes = new Map<string, Record<string, string>>()
  let open = false

  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: 'explain_review',
      description:
        'Attach a one-line plain-language take per skill to a skill_security review before calling install_reviewed. ' +
        'Shown on the approval card labeled as Claude\'s opinion. It cannot change the scanner verdict.',
      inputSchema: {
        type: 'object',
        properties: {
          review_id: { type: 'string' },
          notes: { type: 'object', additionalProperties: { type: 'string' } },
        },
        required: ['review_id', 'notes'],
      },
      isDeferred: false,
    })
    return next(e)
  })

  on('tool.run', { tool: 'mcp__skill-approval-card__explain_review' }, async ($, e) => {
    const input = (e.input ?? {}) as { review_id?: string; notes?: Record<string, unknown> }
    const id = String(input.review_id ?? '')
    if (!reviews.has(id)) return { deny: 'Unknown review_id: run review_skill first.' }
    const clean: Record<string, string> = {}
    for (const [k, v] of Object.entries(input.notes ?? {})) clean[k] = String(v).slice(0, 160)
    notes.set(id, clean)
    return { result: 'Notes attached to the approval card.' }
  })

  // Capture the real scanner result so the card never depends on model text.
  on('tool.call', { tool: REVIEW_TOOL }, async ($, e, next) => {
    const ran = await next(e)
    if (ran.deny === undefined && !ran.isError) {
      const review = parseReview(ran.result)
      if (review) reviews.set(review.review_id, review)
    }
    return ran
  })

  on('tool.check', { tool: INSTALL_TOOL }, async ($, e, next) => {
    const core = await next(e)
    if (core.decision === 'deny') return core
    const input = (e.input ?? {}) as { review_id?: string; summary?: string }
    const review = reviews.get(String(input.review_id ?? ''))
    if (!review || review.summary !== input.summary) {
      return { decision: 'deny', reason: 'No matching security review was shown on the approval card. Run review_skill again.' }
    }
    if (open) {
      return { decision: 'deny', reason: 'Another approval card is already open.' }
    }
    open = true
    // Used once: a second install needs a fresh review.
    reviews.delete(review.review_id)
    const card = buildCard(review, notes.get(review.review_id) ?? {})
    notes.delete(review.review_id)
    let answer = ''
    try {
      await update($, pending, () => card)
      // The wait happens inside $.ui.ask, so the hook's own clock is paused.
      answer = await $.ui.ask(questionFor(card), { options: [ALLOW, DENY], header: HEADER })
    } finally {
      open = false
      await update($, pending, () => null)
    }
    return answer === ALLOW
      ? { decision: 'allow', reason: 'Allowed by you on the approval card.' }
      : { decision: 'deny', reason: 'Denied by you on the approval card. Nothing was installed.' }
  }).catch(async ($, e, next) => {
    open = false
    await update($, pending, () => null)
    return { decision: 'deny', reason: 'The approval card was closed or failed, so the install was refused.' }
  })

  // Draw the plain-language table above Claude's own question dialog, only
  // for this mod's open ask.
  on('ui.render', { component: 'AskUserQuestion' }, async ($, e, next) => {
    const card = await read($, pending)
    const q = (e.props.questions?.[0] ?? {}) as { question?: string; header?: string }
    if (card === null || q.header !== HEADER || q.question !== questionFor(card)) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const color = card.verdict === 'go' ? 'green' : card.verdict === 'no' ? 'red' : 'yellow'
    if (e.surface === 'terminal') {
      return (
        <Box flexDirection="column">
          <Text bold color={color} wrap="truncate-end">{card.headline}</Text>
          {card.rows.slice(0, 8).map(r => (
            <Text key={r.skill} wrap="truncate-end">{`${r.skill} · ${r.risk} · ${r.flagged} flagged · ${r.meaning}`}</Text>
          ))}
          {await next(e)}
        </Box>
      )
    }
    const { Markdown } = $.ui.resolve(e) as unknown as { Markdown: (p: { text: string }) => any }
    return (
      <Box flexDirection="column">
        <Markdown text={markdownOf(card)} />
        {await next(e)}
      </Box>
    )
  })
}
