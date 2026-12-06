declare module 'claude-code' {
  interface PluginState {
    'session-bar': {
      goal: string
      percent: number
      doing: string
      waiting: string
      side: string
      log: string[]
      tick: number
      expanded: boolean
      usage: { tokens: number; window: number; rate: { kind: string; pct: number; resetsAt: string }[] } | null
    }
  }
}
