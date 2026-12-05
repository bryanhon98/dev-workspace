declare module 'claude-code' {
  interface PluginState {
    'help-me-decide': {
      choice: {
        question: string
        options: { name: string; leadsTo: string; pros: string[]; cons: string[] }[]
        recommended: number
        why: string
      } | null
    }
  }
}
