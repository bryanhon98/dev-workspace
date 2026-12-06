import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const goal = atom({ plugin: 'session-bar', key: 'goal' } as const, '')
const percent = atom({ plugin: 'session-bar', key: 'percent' } as const, 0)
const doing = atom({ plugin: 'session-bar', key: 'doing' } as const, '')
const waiting = atom({ plugin: 'session-bar', key: 'waiting' } as const, '')
const side = atom({ plugin: 'session-bar', key: 'side' } as const, '')
const log = atom({ plugin: 'session-bar', key: 'log' } as const, [] as string[])

type Usage = { tokens: number; window: number; rate: { kind: string; pct: number; resetsAt: string }[] }
const usage = atom({ plugin: 'session-bar', key: 'usage' } as const, null as Usage | null)

const k = (n: number) => (n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1000 ? Math.round(n / 1000) + 'k' : String(n))
const left = (ms: number) => {
  const m = Math.max(0, Math.ceil(ms / 60000))
  const d = Math.floor(m / 1440)
  const h = Math.floor((m % 1440) / 60)
  return d > 0 ? `${d}d ${h}h` : h > 0 ? `${h}h ${m % 60}m` : `${m}m`
}
const expanded = atom({ plugin: 'session-bar', key: 'expanded' } as const, false)
const tick = atom({ plugin: 'session-bar', key: 'tick' } as const, 0)
function snap(u: any): Usage {
  return {
    tokens: u.context.tokens ?? 0,
    window: (() => {
      const raw = u.context.breakdown?.rawMaxTokens
      return raw !== undefined && raw > 0 && raw < u.context.window ? raw : u.context.window
    })(),
    rate: u.rateLimits.map((r: any) => ({ kind: r.kind, pct: r.percentUsed, resetsAt: r.resetsAt ?? '' })),
  }
}
// A real progress ring as SVG: a grey track and a coloured arc that starts at the top.
function ringSvg(pct: number, color: string): string {
  const r = 8
  const c = 2 * Math.PI * r
  const f = Math.max(0, Math.min(100, pct)) / 100
  return (
    '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">' +
    '<circle cx="11" cy="11" r="8" fill="none" stroke="#3f3f46" stroke-width="3"/>' +
    '<circle cx="11" cy="11" r="8" fill="none" stroke="' + color + '" stroke-width="3" stroke-linecap="round" ' +
    'stroke-dasharray="' + (f * c).toFixed(2) + ' ' + c.toFixed(2) + '" transform="rotate(-90 11 11)"/></svg>'
  )
}
// A pill-shaped progress bar as SVG, the same colours as the rings.
function barSvg(pct: number): string {
  const w = 160
  const f = Math.max(0, Math.min(100, pct)) / 100
  const fillW = f === 0 ? 0 : Math.max(8, Math.round(w * f))
  const color = pct >= 100 ? '#3fb950' : '#4a9eff'
  return (
    '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="8" viewBox="0 0 160 8">' +
    '<rect x="0" y="0" width="160" height="8" rx="4" fill="#3f3f46"/>' +
    (fillW > 0 ? '<rect x="0" y="0" width="' + fillW + '" height="8" rx="4" fill="' + color + '"/>' : '') +
    '</svg>'
  )
}
const ringColor = (p: number) => (p >= 95 ? '#e5534b' : p >= 80 ? '#e5a63a' : '#4a9eff')

// A reading can come back thin (no compaction window yet, no rate limits yet, right after a
// reload or a reset). Keep what was known instead of falling back to the 1M model window
// or dropping the 5h and 7d rings.
function merge(prev: Usage | null, u: any): Usage {
  const next = snap(u)
  if (prev === null) return next
  const hasRaw = u.context.breakdown?.rawMaxTokens !== undefined
  const now = Date.now()
  const rate = next.rate.length > 0 ? next.rate : prev.rate.filter(r => r.resetsAt !== '' && Date.parse(r.resetsAt) > now)
  return { tokens: next.tokens, window: hasRaw ? next.window : prev.window, rate }
}

const NAME: Record<string, string> = { five_hour: '5h', seven_day: '7d' }

const QUESTION = 'In one sentence, what does "done" look like for this chat?'
const SKIP = 'Skip for now'
const cut = (s: string, n: number) => {
  const t = s.replace(/\s+/g, ' ').trim()
  return t.length > n ? t.slice(0, n - 1) + '…' : t
}

function label(tool: string, input: any): string {
  const raw = String(input?.file_path ?? input?.path ?? '')
  const f = raw.split(/[\\/]/).pop() ?? ''
  switch (tool) {
    case 'Bash':
    case 'PowerShell': return 'Running a command'
    case 'Read': return f ? 'Reading ' + cut(f, 30) : 'Reading a file'
    case 'Edit': case 'MultiEdit': return f ? 'Editing ' + cut(f, 30) : 'Editing a file'
    case 'Write': return f ? 'Writing ' + cut(f, 30) : 'Writing a file'
    case 'Grep': case 'Glob': return 'Searching your files'
    case 'WebFetch': return 'Reading a web page'
    case 'WebSearch': return 'Searching the web'
    case 'Agent': case 'Task': return 'Handing work to a helper'
    default: return 'Using a tool'
  }
}

const JUDGE = (g: string, convo: string, done: number) =>
  `You track progress toward a goal in a chat between a person and an AI coding assistant.

GOAL ("done" in the person's words): ${g}
Progress last reported: ${done}%

RECENT CHAT (oldest first):
${convo}

Reply with JSON only: {"percent": number 0-100, "doing": string, "waiting": string, "sideQuest": string}
- percent: how much of the GOAL is finished. Be honest and a bit conservative; 100 only if the goal is clearly met.
- doing: what the assistant is working on now or just finished. At most 6 words, plain English, a clear summary, e.g. \"Fixing the login button\" or \"Checking the tests pass\". No file paths, no jargon.
- waiting: the one thing the person needs to do or decide next. At most 8 words, a clear summary, e.g. \"Choose design A or B\" or \"Try the new login page\". \"Nothing\" if nothing is needed.
- sideQuest: "" if the latest work serves the goal (including steps needed to reach it). Otherwise a short phrase naming the unrelated work the assistant has drifted onto.`

const SCHEMA = {
  type: 'object',
  properties: {
    percent: { type: 'number' },
    doing: { type: 'string' },
    waiting: { type: 'string' },
    sideQuest: { type: 'string' },
  },
  required: ['percent', 'doing', 'waiting', 'sideQuest'],
  additionalProperties: false,
}

export const register: Register = on => {
  let ignored = ''
  let lastTool = 0 // the tool.call refresh runs at most every 15 s // the side quest the person said to keep going with

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'session-bar', description: 'Set or change what "done" looks like for this chat' })
    if (e.isInteractive && (await read($, goal)) === '') {
      void $.ui
        .ask(QUESTION, { options: [SKIP, 'I will set it later with /session-bar'], header: 'Goal' })
        .then(async a => {
          if (a !== SKIP && !a.startsWith('I will set it')) await update($, goal, () => cut(a, 300))
        })
        .catch(() => {})
    }
    // Once a minute: refresh the figures and redraw so the "resets in" countdowns stay true.
    $.clock.every(60000, async () => {
      try {
        const u = await $.session.usage({ breakdown: 'summary' })
        await update($, usage, prev => merge(prev, u))
      } catch {
        // keep the last reading
      }
      await update($, tick, n => n + 1)
    })
    return next(e)
  })

  on('command.run', { command: 'session-bar' }, async ($, e) => {
    const arg = e.args.trim()
    if (arg === 'clear') {
      await update($, goal, () => '')
      await update($, percent, () => 0)
      await update($, side, () => '')
      return { text: 'Goal cleared.' }
    }
    let text = arg
    if (!text) {
      const now = await read($, goal)
      const a = await $.ui
        .ask(now ? `${QUESTION} (now: "${cut(now, 80)}")` : QUESTION, { options: ['Keep it as it is', SKIP], header: 'Goal' })
        .catch(() => '')
      if (!a || a === 'Keep it as it is' || a === SKIP) return { text: now ? `Goal stays: ${now}` : 'No goal set.' }
      text = a
    }
    await update($, goal, () => cut(text, 300))
    await update($, percent, () => 0)
    await update($, side, () => '')
    await update($, waiting, () => '')
    ignored = ''
    return { text: `Goal set: ${cut(text, 300)}` }
  })

  // The engine pushes a measurement after each turn and when a limit moves a point.
  on('session.measure', async ($, e, next) => {
    try {
      const u = await $.session.usage({ breakdown: 'summary' }) // local estimate, no API call
      await update($, usage, prev => merge(prev, u))
    } catch {
      // keep the last reading
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  on('prompt.submit', async ($, e, next) => {
    if (!e.command && !e.isMeta) {
      await update($, log, l => [...l, 'PERSON: ' + cut(e.text, 700)].slice(-12))
      await update($, doing, () => 'Thinking…')
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  on('tool.call', async ($, e, next) => {
    await update($, doing, () => label(e.tool, e as any))
    const at = await $.clock.now()
    if (at - lastTool > 15000) {
      lastTool = at
      try {
        const u = await $.session.usage({ breakdown: 'summary' }) // local estimate, no API call
        await update($, usage, prev => merge(prev, u))
      } catch {
        // keep the last reading
      }
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  on('turn.complete', async ($, e, next) => {
    const out = await next(e)
    if (e.agentId || e.reason !== 'answer') return out
    await update($, log, l => [...l, 'ASSISTANT: ' + cut(e.answer, 900)].slice(-12))
    const g = await read($, goal)
    if (g === '') {
      await update($, doing, () => '')
      return out
    }
    await update($, doing, () => 'Idle (updating progress…)')
    const convo = (await read($, log)).slice(-8).join('\n')
    const was = await read($, percent)
    const r = await $.model.complete({
      model: 'haiku',
      prompt: JUDGE(g, convo, was),
      effort: 'low',
      maxTokens: 300,
      schema: SCHEMA,
      timeoutMs: 20000,
    } as any)
    let j: { percent?: number; doing?: string; waiting?: string; sideQuest?: string } = {}
    if (r.isAnswered) {
      try {
        j = JSON.parse(r.text.slice(r.text.indexOf('{'), r.text.lastIndexOf('}') + 1))
      } catch {
        j = {}
      }
    }
    if (typeof j.percent === 'number') await update($, percent, () => Math.max(0, Math.min(100, Math.round(j.percent as number))))
    await update($, doing, () => (j.doing ? 'Idle · last: ' + cut(j.doing, 50) : 'Idle'))
    await update($, waiting, () => (j.waiting && !/^nothing\.?$/i.test(j.waiting.trim()) ? cut(j.waiting, 70) : ''))
    const sq = (j.sideQuest ?? '').trim()
    await update($, side, () => sq)
    if (sq && sq !== ignored) {
      const a = await $.ui
        .ask(`Side quest: Claude has drifted onto "${cut(sq, 100)}", which isn't part of your goal ("${cut(g, 100)}"). What now?`, {
          options: ['Keep going', 'Get back on track', 'Make this my new goal'],
          header: 'Side quest',
        })
        .catch(() => '')
      if (a === 'Keep going') {
        ignored = sq
        await update($, side, () => '')
      } else if (a === 'Get back on track') {
        await update($, side, () => '')
        void $.prompt.submit({ text: `Please drop the side quest ("${sq}") and get back to my goal: ${g}` })
      } else if (a === 'Make this my new goal') {
        await update($, goal, () => cut(sq, 300))
        await update($, percent, () => 0)
        await update($, side, () => '')
      }
    }
    return out
  })

  // The ring row at the bottom is the skins mod's own band; ours replaces it.
  on('ui.render', { component: 'AbovePromptList' }, ($, e, next) =>
    next({ ...e, props: { ...e.props, rows: e.props.rows.filter(r => r.plugin !== 'skins') } }),
  ).catch(($, e, next) => next(e))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    const g = await read($, goal)
    const rest = await next(e)
    const nowMs = await $.clock.now()
    const us = await read($, usage)
    // One detail line (context used / total, time left to each reset). The app draws its own
    // rings and Compact button separately, which a mod cannot remove, so this line stays text.
    await read($, tick) // a minute passing redraws the countdowns
    const T = $.ui.resolve(e) as any
    // The terminal draws no Svg (the table still lists it), so it gets symbols and a Progress.
    const Svg = e.surface === 'terminal' ? undefined : T.Svg
    const ring = (pct: number) =>
      Svg ? (
        <Svg source={ringSvg(pct, ringColor(pct))} alt={Math.round(pct) + ' percent'} width={22} height={22} />
      ) : (
        <Text color="cyan">{pct < 12.5 ? '○ ' : pct < 37.5 ? '◔ ' : pct < 62.5 ? '◑ ' : pct < 87.5 ? '◕ ' : '● '}</Text>
      )
    const ctxPct = (us ? us.tokens / Math.max(1, us.window) : 0) * 100
    const usageRow = us ? (
      <Box flexDirection="row" flexWrap="wrap" columnGap={3} rowGap="xs" alignItems="center">
        <Box flexDirection="row" gap={1} flexShrink={0}>
          {ring(ctxPct)}
          <Text>
            <Text weight="bold">{Math.round(ctxPct)}%</Text>
            <Text dimColor> context · {k(us.tokens)} / {k(us.window)}</Text>
          </Text>
        </Box>
        {us.rate.map(r => {
          const t = r.resetsAt ? Date.parse(r.resetsAt) : NaN
          return (
            <Box flexDirection="row" gap={1} flexShrink={0}>
              {ring(r.pct)}
              <Text>
                <Text weight="bold">{Math.round(r.pct)}%</Text>
                <Text dimColor> {NAME[r.kind] ?? r.kind} · {isNaN(t) ? 'reset time unknown' : 'resets in ' + left(t - nowMs)}</Text>
              </Text>
            </Box>
          )
        })}
        <Button
          key="compact"
          variant="secondary"
          onPress={async () => {
            try {
              await $.session.compact()
            } catch {
              $.ui.toast('Compact only works between replies. Try again once Claude has finished.')
            }
          }}
        >
          Compact
        </Button>
      </Box>
    ) : null
    if (g === '')
      return (
        <Box flexDirection="column">
          <Text dimColor>🎯 No goal set. Type /session-bar to say what "done" looks like.</Text>
          {usageRow}
          {rest}
        </Box>
      )
    const pct = await read($, percent)
    const now = await read($, doing)
    const wait = await read($, waiting)
    const sq = await read($, side)
    const isOpen = await read($, expanded)
    const words = g.split(/\s+/)
    const isLong = words.length > 3
    const shown = isLong && !isOpen ? words.slice(0, 3).join(' ') + '…' : g
    const Progress = T.Progress // on the terminal (no Svg) the bar is the standard Progress element
    const goalBar = Svg ? (
      <Svg source={barSvg(pct)} alt={'Goal progress ' + pct + ' percent'} width={160} height={8} />
    ) : Progress ? (
      <Progress label="Goal progress" value={pct} max={100} valueText={pct + '%'} />
    ) : null
    const working = !(now === '' || now.startsWith('Idle'))
    const lastDone = now.startsWith('Idle · last: ') ? now.slice('Idle · last: '.length) : now.startsWith('Idle (') ? 'Updating progress…' : ''
    return (
      <Box flexDirection="column" gap="xs">
        <Box flexDirection="row" flexWrap="wrap" alignItems="center" columnGap={2} rowGap="xs">
          <Text>
            <Text weight="bold">🎯 Goal: </Text>
            <Text>{shown}</Text>
          </Text>
          {isLong ? (
            <Button key="expand" variant="secondary" dimColor onPress={() => update($, expanded, v => !v)}>
              {isOpen ? 'collapse' : 'expand'}
            </Button>
          ) : null}
          {wait ? (
            <Text wrap="truncate-end">
              <Text dimColor>│ </Text>
              <Text color="yellow">⏳ Waiting on you: {wait}</Text>
            </Text>
          ) : (
            <Text dimColor>│ Nothing waiting on you</Text>
          )}
        </Box>
        <Box flexDirection="row" alignItems="center" gap={1}>
          {goalBar}
          <Text weight="bold">{pct}%</Text>
          {working ? <Text wrap="truncate-end">▶ {now}</Text> : <Text dimColor wrap="truncate-end">{lastDone ? '✓ ' + lastDone : '✓ Ready'}</Text>}
        </Box>
        {sq ? <Text color="red">⚠ Side quest: {cut(sq, 100)}</Text> : null}
        {usageRow}
        {rest}
      </Box>
    )
  })
}
