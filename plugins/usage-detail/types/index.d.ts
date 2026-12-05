export type Limit = { label: string; percent: number; resetsAt?: number }
export type Snap = { tokens: number | null; window: number; percent: number | null; limits: Limit[] }

declare module 'claude-code' {
  interface PluginState {
    'usage-detail': { snap: Snap }
  }
}
