export type Verdict = 'go' | 'your-call' | 'no'

export type CardRow = {
  skill: string
  risk: string
  flagged: string
  /** One plain-language point per scanner finding. */
  meaning: string[]
  claude?: string
}

export type Card = {
  reviewId: string
  verdict: Verdict
  headline: string
  rows: CardRow[]
  recommendation: string
}

declare module 'claude-code' {
  interface PluginState {
    'skill-approval-card': { pending: Card | null }
  }
}
