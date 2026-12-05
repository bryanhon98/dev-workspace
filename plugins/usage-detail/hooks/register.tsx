import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Snap } from '../types'

const snapAtom = atom({ plugin: 'usage-detail', key: 'snap' } as const, { tokens: null, window: 0, percent: null, limits: [] } as Snap)

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

const tokensOf = (n: number): string => (n >= 1_000_000 ? `${+(n / 1_000_000).toFixed(1)}M` : n >= 1000 ? `${Math.round(n / 1000)}k` : String(n))

// "3:40 PM" when it resets today, else "Dec 9 3:40 PM".
function resetOf(at: number, now: number): string {
  const d = new Date(at)
  const t = new Date(now)
  const h = d.getHours()
  const time = `${h % 12 === 0 ? 12 : h % 12}:${String(d.getMinutes()).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`
  const same = d.getFullYear() === t.getFullYear() && d.getMonth() === t.getMonth() && d.getDate() === t.getDate()

  return same ? time : `${MONTHS[d.getMonth()]} ${d.getDate()} ${time}`
}

const labelOf = (kind: string): string => {
  const k = kind.toLowerCase()

  return k.includes('five') || k.includes('5h') ? '5h' : k.includes('seven') || k.includes('7d') || k.includes('week') ? '7d' : k.replace(/_/g, ' ')
}

async function refresh($: EngineInterface): Promise<void> {
  const usage = await $.session.usage({ breakdown: 'summary' })
  const raw = usage.context.breakdown?.rawMaxTokens
  const window = raw !== undefined && raw > 0 && raw < usage.context.window ? raw : usage.context.window
  const tokens = usage.context.tokens ?? null
  const snap: Snap = {
    tokens,
    window,
    percent: tokens === null ? (usage.context.percent ?? null) : Math.min(100, Math.round((tokens / window) * 100)),
    limits: usage.rateLimits.map(l => {
      const at = l.resetsAt === undefined ? NaN : Date.parse(l.resetsAt)

      return { label: labelOf(l.kind), percent: l.percentUsed, ...(Number.isNaN(at) ? {} : { resetsAt: at }) }
    }),
  }

  if (JSON.stringify(snap) !== JSON.stringify(await read($, snapAtom))) {
    await update($, snapAtom, () => snap)
  }
}

const R = 9
const C = 2 * Math.PI * R

// A ring that fills with the percent: blue, amber from 80 %, red from 95 %.
function ringOf(percent: number): string {
  const p = Math.max(0, Math.min(100, Math.round(percent)))
  const color = p >= 95 ? '#e5534b' : p >= 80 ? '#e5a63a' : '#4a9eff'

  return `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><circle cx="12" cy="12" r="${R}" fill="none" stroke="#888" stroke-opacity=".3" stroke-width="3"/><circle cx="12" cy="12" r="${R}" fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" stroke-dasharray="${(C * p) / 100} ${C}" transform="rotate(-90 12 12)"/></svg>`
}

export const register: Register = on => {
  on('session.measure', async ($, e, next) => {
    await refresh($)

    return next(e)
  })

  on('session.start', async ($, e, next) => {
    await refresh($)

    return next(e)
  })

  // Hide the skins mod's own band; this one replaces it.
  on('ui.render', { component: 'AbovePromptList' }, ($, e, next) => next({ ...e, props: { ...e.props, rows: e.props.rows.filter(r => r.plugin !== 'skins') } }))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const snap = await read($, snapAtom)

    if (e.props.hasSurvey || (snap.percent === null && snap.limits.length === 0)) {
      return next(e)
    }

    const now = await $.clock.now()
    const ui = $.ui.resolve(e)
    const { Box, Text } = ui
    const Svg = 'Svg' in ui ? ui.Svg : undefined
    const meters: { percent: number; text: string; detail: string }[] = []

    if (snap.percent !== null) {
      meters.push({ percent: snap.percent, text: `${snap.percent}%`, detail: ` context` + (snap.tokens === null ? '' : ` · ${tokensOf(snap.tokens)} / ${tokensOf(snap.window)}`) })
    }

    for (const l of snap.limits) {
      meters.push({ percent: l.percent, text: `${Math.round(l.percent)}%`, detail: ` ${l.label}` + (l.resetsAt === undefined ? '' : ` · resets ${resetOf(l.resetsAt, now)}`) })
    }

    return (
      <Box justifyContent="space-around">
        {meters.map(m => (
          <Box key={m.detail}>
            {Svg === undefined ? null : <Svg key="ring" source={ringOf(m.percent)} alt={`${m.percent}%`} width={24} height={24} />}
            <Text bold> {m.text}</Text>
            <Text dimColor>{m.detail}</Text>
          </Box>
        ))}
      </Box>
    )
  })
}
