import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

type Choice = {
  question: string
  options: { name: string; leadsTo: string; pros: string[]; cons: string[] }[]
  recommended: number
  why: string
}
const choice = atom({ plugin: 'help-me-decide', key: 'choice' } as const, null as Choice | null)

const PANE = 'help-me-decide'
const KEY = 'enabled'
const cut = (s: string, n: number) => {
  const t = String(s ?? '').replace(/\s+/g, ' ').trim()
  return t.length > n ? t.slice(0, n - 1) + '…' : t
}

const SCHEMA = {
  type: 'object',
  properties: {
    isChoice: { type: 'boolean' },
    question: { type: 'string' },
    options: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          name: { type: 'string' },
          leadsTo: { type: 'string' },
          pros: { type: 'array', items: { type: 'string' } },
          cons: { type: 'array', items: { type: 'string' } },
        },
        required: ['name', 'leadsTo', 'pros', 'cons'],
        additionalProperties: false,
      },
    },
    recommended: { type: 'number' },
    why: { type: 'string' },
  },
  required: ['isChoice', 'question', 'options', 'recommended', 'why'],
  additionalProperties: false,
}

const JUDGE = (text: string) => `Below is the END of a reply from an AI assistant to a person.

Decide: does the reply END by asking the person to choose between two or more options (A or B, which approach, which of these, etc.)? A question that is not a choice among options (a yes/no go-ahead, a request for information) is NOT a choice.

If it is a choice, fill in every option the assistant offered (2 to 4), in the assistant's own order, in plain everyday words:
- name: short, under 6 words
- leadsTo: what picking it will lead to, one sentence
- pros: 2 short points (under 12 words each)
- cons: 1 to 2 short points
Also: recommended = the 0-based index of the option the assistant recommends (if it names none, the one you judge best), why = one plain sentence for that pick.
If it is not a choice, reply {"isChoice": false, "question": "", "options": [], "recommended": 0, "why": ""}.
Reply with JSON only.

REPLY:
${text}`

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'help-me-decide', description: 'Turn the option-cards side pane on or off' })
    return next(e)
  })

  on('command.run', { command: 'help-me-decide' }, async $ => {
    const was = (await $.store.get(KEY)) !== false
    await $.store.set(KEY, !was)
    if (was) {
      await update($, choice, () => null)
      await $.ui.close({ id: PANE })
    }
    return { text: was ? 'help-me-decide is OFF.' : 'help-me-decide is ON: when Claude asks you to choose, the options show up as cards in a side pane.' }
  })

  on('prompt.submit', async ($, e, next) => {
    // Typing your own answer instead of pressing a card clears the cards.
    if (!e.command && !e.isMeta && (await read($, choice)) !== null) {
      await update($, choice, () => null)
      await $.ui.close({ id: PANE })
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  on('turn.complete', async ($, e, next) => {
    const out = await next(e)
    if (e.agentId || e.reason !== 'answer') return out
    if ((await $.store.get(KEY)) === false) return out
    const tail = e.answer.slice(-2500)
    if (!tail.includes('?')) return out // cheap check first: no question, no model call
    const r = await $.model.complete({
      model: 'haiku',
      effort: 'low',
      maxTokens: 900,
      timeoutMs: 15000,
      schema: SCHEMA,
      prompt: JUDGE(tail),
    } as any)
    if (!r.isAnswered) return out
    let j: any
    try {
      j = JSON.parse(r.text.slice(r.text.indexOf('{'), r.text.lastIndexOf('}') + 1))
    } catch {
      return out
    }
    if (!j?.isChoice || !Array.isArray(j.options) || j.options.length < 2) return out
    const options = j.options.slice(0, 4).map((o: any) => ({
      name: cut(o.name, 50),
      leadsTo: cut(o.leadsTo, 160),
      pros: (o.pros ?? []).slice(0, 3).map((x: string) => cut(x, 90)),
      cons: (o.cons ?? []).slice(0, 2).map((x: string) => cut(x, 90)),
    }))
    const rec = Math.max(0, Math.min(options.length - 1, Math.round(Number(j.recommended) || 0)))
    await update($, choice, () => ({ question: cut(j.question, 160), options, recommended: rec, why: cut(j.why, 200) }))
    const opened = await $.ui.open({ id: PANE, title: 'Help me decide' })
    if (!opened.isPlaced) $.ui.toast('Claude asked you to choose, but there is no room for the side pane here.')
    return out
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const c = await read($, choice)
    if (c === null) return <Text dimColor>No decision waiting.</Text>
    return (
      <Box flexDirection="column" gap={1}>
        <Text weight="bold">{c.question || 'Pick one'}</Text>
        {c.options.map((o, i) => {
          const isPick = i === c.recommended
          return (
            <Box flexDirection="column" borderStyle="round" borderColor={isPick ? 'green' : undefined} paddingX={1}>
              <Text>
                <Text weight="bold">{i + 1}. {o.name}</Text>
                {isPick ? <Text color="green" weight="bold">  ★ Claude recommends this</Text> : null}
              </Text>
              <Text>→ {o.leadsTo}</Text>
              {o.pros.map(p => (
                <Text color="green">+ {p}</Text>
              ))}
              {o.cons.map(p => (
                <Text color="red">− {p}</Text>
              ))}
              {isPick ? <Text dimColor>Why: {c.why}</Text> : null}
              <Button
                key={'pick' + i}
                hotkey={String(i + 1)}
                variant={isPick ? 'primary' : 'secondary'}
                onPress={async () => {
                  const text = `I choose option ${i + 1}: ${o.name}.`
                  await update($, choice, () => null)
                  await $.ui.close({ id: PANE })
                  void $.prompt.submit({ text })
                }}
              >
                Pick this one
              </Button>
            </Box>
          )
        })}
      </Box>
    )
  })
}
