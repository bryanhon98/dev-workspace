export type Proposal = {
  id: string
  /** A rule for CLAUDE.md, or null when this is only a note. */
  rule: string | null
  /** A note for the second brain, or null when this is only a rule. */
  noteTitle: string | null
  noteBody: string | null
  /** One plain sentence: what was caught and why it goes where it goes. */
  why: string
  /** The person's own words that it came from. */
  source: string
  /** An existing CLAUDE.md line the new rule contradicts. */
  conflict: { line: number; existing: string } | null
  isEditing: boolean
}

export type Setup = {
  step: 'ask' | 'pick' | 'path' | 'done'
  kind: 'vault' | 'folder'
  error: string | null
  vaults: string[]
}

/** Where notes go. `dir` is the folder the markdown files are written into. */
export type Config = {
  dir: string
  label: string
  kind: 'vault' | 'folder' | 'default'
}

export type LedgerEntry = {
  at: string
  rule: string | null
  replaced: string | null
  note: { title: string; path: string } | null
  source: string
}

declare module 'claude-code' {
  interface PluginState {
    'remember-this': {
      queue: Shaped<Proposal[]>
      setup: Shaped<Setup>
      flash: string | null
    }
  }
}
