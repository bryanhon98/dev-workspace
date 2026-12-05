import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const stuck = atom({ plugin: 'stop-looping', key: 'stuck' } as const, '')
const ideas = atom({ plugin: 'stop-looping', key: 'ideas' } as const, [] as string[])

const KEY = 'enabled'
const SKIP = ['tool', 'tool_use_id', 'agentId', 'consent', 'ref', 'metadataSource', 'description', 'timeout', 'run_in_background']
const cut = (s: string, n: number) => {
  const t = s.replace(/\s+/g, ' ').trim()
  return t.length > n ? t.slice(0, n - 1) + '…' : t
}

function signature(e: Record<string, any>): string {
  const keep: Record<string, any> = {}
  for (const k of Object.keys(e).sort()) if (!SKIP.includes(k)) keep[k] = e[k]
  return e.tool + ' ' + JSON.stringify(keep).replace(/\s+/g, ' ')
}

function describe(e: Record<string, any>): string {
  const what = e.command ?? e.file_path ?? e.path ?? e.url ?? e.pattern ?? e.query ?? ''
  return cut(`${e.tool}${what ? ': ' + what : ''}`, 120)
}

export const register: Register = on => {
  const fails = new Map<string, number>() // same call -> times it failed in a row
  const last = new Map<string, string>() // same call -> its last error text

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'stop-looping', description: 'Turn the "stop Claude going in circles" guard on or off' })
    return next(e)
  })

  on('command.run', { command: 'stop-looping' }, async $ => {
    const was = (await $.store.get(KEY)) !== false
    await $.store.set(KEY, !was)
    if (was) {
      fails.clear()
      await update($, stuck, () => '')
    }
    return { text: was ? 'stop-looping is OFF.' : 'stop-looping is ON: a call that fails twice will not be allowed a third time.' }
  })

  // A new message from you gives Claude a clean slate.
  on('prompt.submit', async ($, e, next) => {
    if (!e.command && !e.isMeta) {
      fails.clear()
      last.clear()
      await update($, stuck, () => '')
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  on('tool.call', async ($, e, next) => {
    if ((await $.store.get(KEY)) === false) return next(e)
    const sig = signature(e as any)
    const n = fails.get(sig) ?? 0
    if (n >= 2) {
      return {
        deny: `stop-looping: this exact call already failed ${n} times (${describe(e as any)}). Do NOT try it a third time. Read the error, then take a different approach, or ask the user what to do.`,
      }
    }
    const ran = await next(e)
    const failed = ran.deny === undefined && ran.isError === true
    if (!failed) {
      fails.delete(sig)
      return ran
    }
    const count = n + 1
    fails.set(sig, count)
    const err = cut(String((ran as any).text ?? ''), 400)
    last.set(sig, err)
    if (count === 2) {
      const what = describe(e as any)
      let said = `Claude tried "${what}" twice and it failed both times.`
      let tips = [
        'Read the error message closely: it usually names the real cause (a wrong path, a missing program, no permission).',
        'Ask Claude to try a smaller, different step first, or tell it how you would do this by hand.',
      ]
      const r = await $.model.complete({
        model: 'haiku',
        effort: 'low',
        maxTokens: 300,
        timeoutMs: 6000,
        prompt: `An AI assistant tried the same tool call twice and it failed both times.\nCall: ${what}\nError: ${err}\n\nReply with JSON only: {"stuck": string, "ideas": [string, string]}\n- stuck: what it is stuck on, one plain sentence, no jargon.\n- ideas: two different, concrete things the person could do or tell the assistant to get unstuck (not "try again"). Each under 20 words.`,
      } as any)
      if (r.isAnswered) {
        try {
          const j = JSON.parse(r.text.slice(r.text.indexOf('{'), r.text.lastIndexOf('}') + 1))
          if (typeof j.stuck === 'string' && j.stuck) said = j.stuck
          if (Array.isArray(j.ideas) && j.ideas.length >= 2) tips = [String(j.ideas[0]), String(j.ideas[1])]
        } catch {
          // keep the plain fallback
        }
      }
      await update($, stuck, () => cut(said, 200))
      await update($, ideas, () => tips.map(t => cut(t, 160)))
    }
    return ran
  }).catch(($, e, next) => next(e))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) return next(e)
    const s = await read($, stuck)
    if (s === '') return next(e)
    const t = await read($, ideas)
    const { Box, Text } = $.ui.resolve(e)
    const rest = await next(e)
    return (
      <Box flexDirection="column">
        <Text>
          <Text color="red" weight="bold">⟳ Going in circles: </Text>
          <Text>{s}</Text>
        </Text>
        <Text dimColor>  Stopped it from trying a third time. Two other ways out:</Text>
        {t.map((x, i) => (
          <Text>
            <Text color="yellow">  {i + 1}. </Text>
            <Text>{x}</Text>
          </Text>
        ))}
        {rest}
      </Box>
    )
  })
}
