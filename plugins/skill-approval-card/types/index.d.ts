export type Verdict = 'go' | 'your-call' | 'no'

export type CardRow = {
  skill: string
  risk: string
  flagged: string
  /** What the skill does: the description from its own SKILL.md, read by the review server. */
  about?: string
  /** Claude's own short summary of what the skill does, labeled as Claude's. */
  claudeAbout?: string
  /** One plain-language point per scanner finding. */
  meaning: string[]
  claude?: string
  /** Scan coverage and file count. */
  scan: string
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