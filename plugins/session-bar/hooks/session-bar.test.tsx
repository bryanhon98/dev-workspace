import { expect, test } from 'claude-code/testing'

const SEED: Record<string, unknown> = {
  goal: 'Ship the login page',
  percent: 40,
  doing: 'Editing app.py',
  waiting: 'Pick a colour',
  side: '',
  log: [],
  tick: 0,
  usage: {
    tokens: 249000,
    window: 400000,
    rate: [
      { kind: 'five_hour', pct: 74, resetsAt: '2099-01-01T10:00:00Z' },
      { kind: 'seven_day', pct: 15, resetsAt: '2099-01-06T10:00:00Z' },
    ],
  },
}

const BAND = {
  plugin: 'session-bar',
  component: 'AbovePrompt',
  surface: 'desktop',
  props: { hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 10, bodyColumns: 100, scroll: { offset: 0, bodyRows: 10 }, view: {} },
} as any

test('with a goal set, the bar shows goal, progress, usage rings and Compact', async ($, on) => {
  on('clock.now', () => ({ value: Date.parse('2098-12-31T00:00:00Z') }))
  on('state.get', (_: any, e: any) => ({ value: { value: SEED[e.key], version: 1 } }))
  on('ui.render', ($: any, e: any) => { const { Text } = $.ui.resolve(e); return <Text>engine row</Text> })
  const ui = await $.ui.mount(BAND)
  const all = (await ui.findAll({ type: 'Text' })).map((t: any) => t.text).join(' | ')
  expect(all).toMatch(/Ship the login…/)
  expect(all).toMatch(/40%/)
  expect(all).toMatch(/Editing app\.py/)
  expect(all).toMatch(/Pick a colour/)
  expect(all).toMatch(/62%/)
  expect(all).toMatch(/249k \/ 400k/)
  expect(all).toMatch(/74%/)
  expect(all).toMatch(/resets in/)
  expect(await ui.find({ type: 'Button', key: 'compact' })).toBeTruthy()
  expect(await ui.find({ type: 'Svg' })).toBeTruthy()
  await ui.unmount()
})

test('pressing Compact compacts the conversation', async ($, on) => {
  let compacted = 0
  on('ui.toast', () => ({ value: undefined }) as any)
  on('clock.now', () => ({ value: Date.parse('2098-12-31T00:00:00Z') }))
  on('state.get', (_: any, e: any) => ({ value: { value: SEED[e.key], version: 1 } }))
  on('ui.render', ($: any, e: any) => { const { Text } = $.ui.resolve(e); return <Text>engine row</Text> })
  on('session.compact', () => { compacted += 1; return { skip: 'test' } as any })
  const ui = await $.ui.mount(BAND)
  await ui.press({ key: 'compact' } as any)
  expect(compacted).toBe(1)
  await ui.unmount()
})

test('a long goal shows 3 words with an expand button, and expands', async ($, on) => {
  const long = 'one two three four five six seven eight nine ten eleven twelve thirteen'
  const seed: Record<string, unknown> = { ...SEED, goal: long }
  let open = false
  on('clock.now', () => ({ value: Date.parse('2098-12-31T00:00:00Z') }))
  on('state.get', (_: any, e: any) => ({ value: { value: e.key === 'expanded' ? open : seed[e.key], version: 1 } }))
  on('state.set', (_: any, e: any) => { if (e.key === 'expanded') open = e.value; return { value: { isSet: true, version: 2 } } as any })
  on('ui.render', ($: any, e: any) => { const { Text } = $.ui.resolve(e); return <Text>engine row</Text> })
  const ui = await $.ui.mount(BAND)
  const text = async () => (await ui.findAll({ type: 'Text' })).map((t: any) => t.text).join(' | ')
  expect(await text()).toMatch(/one two three…/)
  expect(await text()).not.toMatch(/four/)
  expect(await ui.find({ type: 'Button', key: 'expand' })).toBeTruthy()
  await ui.unmount()
})

test('desktop draws 3 rings and a goal bar (4 Svgs); the terminal draws no Svg and does not throw', async ($, on) => {
  on('clock.now', () => ({ value: Date.parse('2098-12-31T00:00:00Z') }))
  on('state.get', (_: any, e: any) => ({ value: { value: SEED[e.key], version: 1 } }))
  on('ui.render', ($: any, e: any) => { const { Text } = $.ui.resolve(e); return <Text>engine row</Text> })
  const desk = await $.ui.mount(BAND)
  expect((await desk.findAll({ type: 'Svg' })).length).toBeGreaterThanOrEqual(4)
  await desk.unmount()
  const term = await $.ui.mount({ ...BAND, surface: 'terminal' })
  // The terminal draws no Svg: the rings become symbols and the bar a Progress element.
  expect((await term.findAll({ type: 'Svg' })).length).toBe(0)
  expect((await term.findAll({ type: 'Text' })).map((t: any) => t.text).join(' | ')).toMatch(/Ship the login…/)
  await term.unmount()
})
