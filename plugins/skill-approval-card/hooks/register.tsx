import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Card, CardRow, Verdict } from '../types'

// The approval card for dev-workspace skill installs.
//
// Security model:
// - The card is built only from the real result of the skill_security
//   review_skill tool (captured here), never from text the model writes.
// - The card only shows the review. The decision is Claude's own permission
//   prompt ("Allow once" / "Deny"), which install_reviewed always requires
//   (requiresUserInteraction). This mod never answers "allow": it passes the
//   host's "ask" on, and turns an "allow" into an "ask".
// - An install_reviewed call goes ahead to that prompt once per review_id that
//   this card captured. Claude leaves the long summary out so the prompt stays
//   short; if a summary is passed, it must be the one the scanner returned.
// - Anything unexpected (no matching review, changed summary, an error) is a deny.
// - Claude's notes are labeled as Claude's opinion and can never turn a
//   high-risk scanner result into "Go".
// - "What it does" is Claude's plain-English summary (from explain_review),
//   labeled as Claude's. Only when Claude sent none, the card shows the
//   description from the skill's own SKILL.md instead, which the review
//   server reads from the reviewed files.

const REVIEW_TOOL = 'mcp__skill_security__review_skill'
const INSTALL_TOOL = 'mcp__skill_security__install_reviewed'
const NOTE_LIMIT = 160
// Claude is asked for 300 characters at most; this leaves room before a cut.
const CLAUDE_ABOUT_LIMIT = 400
const ABOUT_LIMIT = 300
// Keep in step with ABOUT_LABEL in scripts/native_approval_mcp.py.
const ABOUT_LABEL = 'What it does (from its SKILL.md): '
const CLAUDE_ABOUT_LABEL = "What it does (Claude's summary): "
// Cut text at a whole word, with "…" when it was longer.
const cut = (s: string, limit: number) =>
  s.length <= limit ? s : s.slice(0, limit).replace(/\s+\S*$/, '').replace(/[\s,;:]+$/, '') + '…'
const shortNote = (s: string) => cut(s, NOTE_LIMIT)
// One line, no control codes.
const oneLine = (s: string) =>
  s.replace(/\x1b\[[0-9;?]*[ -/]*[@-~]/g, '').replace(/[\x00-\x1f\x7f]+/g, ' ').replace(/\s+/g, ' ').trim()
const textOf = (v: unknown, limit: number) =>
  typeof v === 'string' && oneLine(v) ? cut(oneLine(v), limit) : undefined

const pending = atom({ plugin: 'skill-approval-card', key: 'pending' } as const, null)

type Notes = { takes: Record<string, string>; summaries: Record<string, string> }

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
type Component = {
  name: string
  about?: string
  evidence?: { issues?: Issue[]; risk?: Risk }
  groups?: Group[]
  features?: string[]
  file_count?: number
  top_findings?: Array<{ id?: string; at?: string }>
}
type Review = { review_id: string; summary: string; install_eligible?: boolean; components: Component[] }

// What each scanner finding means, in plain words.
const PLAIN: Record<string, string> = {
  LP3: "Can change files but doesn't declare it up front",
  EA2: "Has wording like \"don't ask the user\" (usually: don't ask twice)",
  RP1: 'Mentions a download command with no fixed version',
  AS1: 'Reads Claude/Codex settings folders, which can hold keys and personal settings',
  SCAN_REVIEW: "One part couldn't be fully checked (often a link outside the skill)",
  TM1: 'Runs commands with risky options, such as rm -f or --force',
  AE1: "A file it points to couldn't be fully checked",
  AR2: 'Has wording about leaving out warnings',
  EA1: 'Can use any tool, with no stated limits',
  AS2: 'Reads MCP config files, which can hold login tokens',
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
  if (sev === 'LOW' && rec === 'SAFE' && ['', 'NONE', 'LOW', 'MEDIUM'].includes(max) &&
      r.coverage_percent === 100 && !fatalGap) {
    return 'go'
  }
  return 'your-call'
}

function buildCard(review: Review, notes: Notes): Card {
  let verdict: Verdict = review.install_eligible === false ? 'no' : 'go'
  let flaggedTotal = 0
  const rows: CardRow[] = review.components.map(c => {
    const v = verdictOf(c)
    if (RANK[v] > RANK[verdict]) verdict = v
    const r = c.evidence?.risk
    const complete = r?.is_complete !== false && r?.coverage_percent === 100 && !r?.coverage_gaps?.length
    const all = c.groups ?? []
    const real = all.filter(g => g.id !== 'SCAN_REVIEW')
    // On a complete scan, SCAN_REVIEW only repeats the verdict.
    const groups = complete && real.length ? real : all
    const count = groups.reduce((n, g) => n + (g.count ?? 1), 0)
    flaggedTotal += count
    const max = (c.evidence?.risk?.max_issue_severity ?? 'LOW').toUpperCase()
    return {
      skill: c.name,
      risk: RISK_WORD[max] ?? max,
      flagged: count === 0 ? 'Nothing' : String(count),
      about: textOf(c.about, ABOUT_LIMIT),
      claudeAbout: notes.summaries[c.name],
      // One point per finding: its risk level, plain meaning, and how often.
      meaning: groups.length === 0 ? ['No findings']
        : groups.map(g => {
            const sev = RISK_WORD[(g.severity ?? '').toUpperCase()]
            const text = (g.id && PLAIN[g.id]) || g.reason || g.id || 'Finding'
            const at = c.top_findings?.find(f => f.id === g.id)?.at
            const where = [(g.count ?? 1) > 1 ? `${g.count} places` : '', at ?? ''].filter(Boolean).join(', ')
            return `${sev ? sev + ' · ' : ''}${text}${where ? ` (${where})` : ''}`
          }),
      claude: notes.takes[c.name],
      scan: `Coverage ${c.evidence?.risk?.coverage_percent ?? '?'}% · ${c.file_count ?? '?'} file(s)`,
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

// Look borrowed from the context-bar mod: a rounded box, an accent "◆ title"
// on the left, a colored pill on the right, then one entry per skill.
const ACCENT = '#d97757'
const VERDICT_COLOR: Record<Verdict, string> = { go: 'green', 'your-call': 'yellow', no: 'red' }
const VERDICT_PILL: Record<Verdict, string> = { go: ' GO ', 'your-call': ' YOUR CALL ', no: " DON'T INSTALL " }
const riskColor = (risk: string) =>
  risk === 'Low' ? 'green' : risk === 'Medium' ? 'yellow' : risk === 'High' || risk === 'Critical' ? 'red' : 'gray'
// The pill already shows the verdict, so the headline drops its leading emoji.
const plainHeadline = (card: Card) => card.headline.replace(/^[^A-Za-z]+/, '')
const flaggedText = (r: CardRow) => (r.flagged === 'Nothing' ? 'nothing flagged' : `${r.flagged} flagged`)
const TERMINAL_ROWS = 6 // keep the terminal band short

export const register: Register = on => {
  const reviews = new Map<string, Review>()
  const notes = new Map<string, Notes>()

  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: 'explain_review',
      description:
        'Attach Claude\'s words per skill to a skill_security review before calling install_reviewed. ' +
        '`summaries`: what each skill does, in 1-2 plain-English sentences (up to 300 characters), ' +
        'written after reading its SKILL.md. `notes`: a take on the findings, under 100 characters. ' +
        'Both are shown on the approval card labeled as Claude\'s. ' +
        'Neither can change the scanner verdict.',
      inputSchema: {
        type: 'object',
        properties: {
          review_id: { type: 'string' },
          summaries: { type: 'object', additionalProperties: { type: 'string' } },
          notes: { type: 'object', additionalProperties: { type: 'string' } },
        },
        required: ['review_id'],
      },
      isDeferred: false,
    })
    return next(e)
  })

  on('tool.run', { tool: 'mcp__skill-approval-card__explain_review' }, async ($, e) => {
    // A registered tool's arguments sit on the event itself, beside `tool`.
    const input = e as unknown as {
      review_id?: string
      notes?: Record<string, unknown>
      summaries?: Record<string, unknown>
    }
    const id = String(input.review_id ?? '')
    if (!reviews.has(id)) return { deny: 'Unknown review_id: run review_skill first.' }
    const kept: Notes = notes.get(id) ?? { takes: {}, summaries: {} }
    for (const [k, v] of Object.entries(input.notes ?? {})) {
      const text = textOf(String(v), Infinity)
      if (text) kept.takes[k] = shortNote(text)
    }
    for (const [k, v] of Object.entries(input.summaries ?? {})) {
      const text = textOf(v, CLAUDE_ABOUT_LIMIT)
      if (text) kept.summaries[k] = text
    }
    notes.set(id, kept)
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
    if (!review || (input.summary !== undefined && review.summary !== input.summary)) {
      return { decision: 'deny', reason: 'No matching security review was shown on the approval card. Run review_skill again.' }
    }
    // Used once: a second install needs a fresh review.
    reviews.delete(review.review_id)
    const card = buildCard(review, notes.get(review.review_id) ?? { takes: {}, summaries: {} })
    notes.delete(review.review_id)
    // Show the card while Claude's own prompt asks the person.
    await update($, pending, () => card)
    return core.decision === 'ask'
      ? core
      : { decision: 'ask', reason: 'Install the reviewed skill? The findings are on the card above.' }
  }).catch(async ($, e, next) => {
    await update($, pending, () => null)
    return { decision: 'deny', reason: 'The approval card failed, so the install was refused.' }
  })

  // The card stays up only while the person decides: it goes when the install
  // finishes, when any other tool is checked, or when the person types again.
  on('tool.call', { tool: INSTALL_TOOL }, async ($, e, next) => {
    try {
      return await next(e)
    } finally {
      await update($, pending, () => null)
    }
  })
  on('tool.check', async ($, e, next) => {
    if (e.tool !== INSTALL_TOOL && (await read($, pending)) !== null) await update($, pending, () => null)
    return next(e)
  })
  on('prompt.submit', async ($, e, next) => {
    if ((await read($, pending)) !== null) await update($, pending, () => null)
    return next(e)
  })

  // The full card is a band above the prompt, stacked on top of other mods'
  // bands such as the context bar. It shows only while an approval is open.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const rest = await next(e)
    const card = await read($, pending)
    if (card === null) return rest
    const { Box, Text } = $.ui.resolve(e)
    return stackOnTop(rest, cardTree(Box, Text, card, e.surface === 'terminal'))
  })

  // While an approval is open, move this card's row to the top of the band,
  // so other mods' rows (the context/usage bar) sit below it.
  on('ui.render', { component: 'AbovePromptList' }, async ($, e, next) => {
    if ((await read($, pending)) === null) return next(e)
    const rows = e.props.rows
    const mine = rows.filter(r => r.plugin === 'skill-approval-card')
    if (mine.length === 0) return next(e)
    const others = rows.filter(r => r.plugin !== 'skill-approval-card')
    return next({ ...e, props: { ...e.props, rows: [...mine, ...others] } })
  })
}

// The context-bar style card: rounded box, "◆ skill install" with the verdict
// pill on the right, one entry per skill (what it does, then its findings),
// then the recommendation.
function cardTree(Box: any, Text: any, card: Card, terminal: boolean) {
  const color = VERDICT_COLOR[card.verdict]
  const total = card.rows.reduce((n, r) => n + (r.flagged === 'Nothing' ? 0 : Number(r.flagged) || 0), 0)
  const shown = terminal ? card.rows.slice(0, TERMINAL_ROWS) : card.rows
  const more = card.rows.length - shown.length
  return (
    <Box flexDirection="column" borderStyle="round" borderColor="inactive" paddingX={1}>
      <Box flexDirection="row" justifyContent="space-between">
        <Text wrap="truncate-end">
          <Text color={ACCENT}>{'◆ '}</Text>
          <Text bold>skill install</Text>
        </Text>
        <Text wrap="truncate-start">
          <Text dimColor>{`${card.rows.length} skill${card.rows.length === 1 ? '' : 's'} · ${total} flagged `}</Text>
          <Text bold color="black" backgroundColor={color}>{VERDICT_PILL[card.verdict]}</Text>
        </Text>
      </Box>
      <Text bold color={color} wrap="wrap">{plainHeadline(card)}</Text>
      {shown.map(r => (
        <Box key={r.skill} flexDirection="column">
          <Text wrap="truncate-end">
            <Text color={riskColor(r.risk)}>{'■ '}</Text>
            <Text bold>{r.skill}</Text>
            <Text dimColor>{'   '}</Text>
            <Text color={riskColor(r.risk)}>{r.risk}</Text>
            <Text dimColor>{` · ${flaggedText(r)}`}</Text>
          </Text>
          {r.claudeAbout
            ? <Text wrap="wrap">{`  ${CLAUDE_ABOUT_LABEL}${r.claudeAbout}`}</Text>
            : r.about && <Text wrap="wrap">{`  ${ABOUT_LABEL}${r.about}`}</Text>}
          {(Array.isArray(r.meaning) ? r.meaning : [r.meaning]).map((point, i) => (
            <Text key={`p${i}`} dimColor wrap="wrap">{`  • ${point}`}</Text>
          ))}
          <Text dimColor>{`  ${r.scan}`}</Text>
          {r.claude && <Text dimColor italic wrap="wrap">{`  Claude's take: ${r.claude}`}</Text>}
        </Box>
      ))}
      {more > 0 && <Text dimColor>{`+ ${more} more`}</Text>}
      <Text bold wrap="wrap">{card.recommendation}</Text>
    </Box>
  )
}

// Band stacking that other band mods understand: one column keyed "bands",
// each band in a Box keyed "band:<name>". This card always goes first (top).
function stackOnTop(rest: any, mine: any) {
  const own = { type: 'Box', props: { key: 'band:skill-approval-card', flexDirection: 'column' }, children: [mine] }
  const others = !rest ? [] : rest.type === 'Box' && rest.props?.key === 'bands' ? rest.children ?? [] : [rest]
  return { type: 'Box', props: { key: 'bands', flexDirection: 'column' }, children: [own, ...others] }
}
