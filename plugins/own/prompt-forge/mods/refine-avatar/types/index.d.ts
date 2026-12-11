export type Phase = 'thinking' | 'searching' | 'reading'
export type Entry = { at: number; kind: 'start' | 'search' | 'read' | 'file' | 'done'; text: string; ms?: number }
export type Run = { model: string; phase: Phase; searches: number; startedAt: number; finalizing: boolean; task: string; log: Entry[] }
export type Done = Run & { endedAt: number; status: string; result: string }

declare module 'claude-code' {
  interface PluginState {
    'refine-avatar': { runs: Record<string, Run>; frame: number; history: Done[] }
  }
}
