declare module 'claude-code' {
  interface PluginState {
    'stop-looping': {
      stuck: string
      ideas: string[]
    }
  }
}
