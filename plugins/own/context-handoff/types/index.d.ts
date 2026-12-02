export type Level = 'none' | 'nudge' | 'urgent'
export type Phase = 'idle' | 'writing' | 'ready' | 'opened'
export type Usage = { tokens: number; percent: number; window: number }
export type Thresholds = { nudge: number; urgent: number; dismissStreak: number }

declare module 'claude-code' {
  interface PluginState {
    'context-handoff': {
      usage: Shaped<Usage | null>
      phase: Shaped<Phase>
      handoffPath: string | null
      snoozeUntil: number
      isDismissed: boolean
      pendingResume: string | null
    }
  }
}
