import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Done, Entry, Phase, Run } from '../types'
import { forgeSvg } from './avatar'

const runs = atom({ plugin: 'refine-avatar', key: 'runs' } as const, {} as Record<string, Run>, { shape: 'runs-2' })
const history = atom({ plugin: 'refine-avatar', key: 'history' } as const, [] as Done[], { shape: 'history-1' })
const PANE = 'forge-activity'
const openPane = ($: { ui: { open(a: { id: string; title: string }): Promise<unknown> } }) => $.ui.open({ id: PANE, title: 'Forge · what the helper is doing' })
const frame = atom({ plugin: 'refine-avatar', key: 'frame' } as const, 0)

// The little helper walks while it searches, blinks while it reads, and taps its dots while it thinks.
const FRAMES: Record<Phase, string[]> = {
  thinking: ['(o.o)   ', '(o.o).  ', '(o.o).. ', '(-.-)...'],
  searching: ['🔍(o.o)   ', ' 🔍(o.o)  ', '  🔍(o.o) ', '   🔍(o.o)', '  🔍(o.o) ', ' 🔍(o.o)  '],
  reading: ['(o.o)📄', '(o.o)📄', '(-.o)📄', '(o.o)📄'],
}
const LABEL: Record<Phase, string> = { thinking: 'thinking it through', searching: 'searching the web', reading: 'reading a page' }
const PHASE_OF: Record<string, Phase> = { WebSearch: 'searching', WebFetch: 'reading', Read: 'reading' }

const modelName = (m: string) =>
  /opus/i.test(m) ? 'Opus' : /sonnet/i.test(m) ? 'Sonnet' : /haiku/i.test(m) ? 'Haiku' : m || 'Helper'
// The dedicated helper, or the general helper running the refiner brief (the skill's fallback)
const isRefiner = (type: string, prompt = '') =>
  /(^|:)prompt-refiner$/.test(type) || (/^\s*(SIZE|FINALIZE)\b/.test(prompt) && /USER REQUEST:|REFINED PROMPT/.test(prompt))

export const register: Register = on => {
  const tracked = new Set<string>() // agent ids of live refiner runs; a reload forgets them, and the row clears at the next report
  let tick: { cancel(): void } | undefined

  on('agent.spawn', async ($, e, next) => {
    const started = await next(e)
    const id = started.agentId
    if (!isRefiner(e.subagentType, e.prompt) || !id) return started

    tracked.add(id)
    const run: Run = {
      model: modelName(started.model),
      phase: 'thinking',
      searches: 0,
      startedAt: await $.clock.now(),
      finalizing: e.prompt.trimStart().startsWith('FINALIZE'),
      task: (/USER REQUEST:\s*(.+)/.exec(e.prompt)?.[1] ?? e.description ?? 'refine').slice(0, 120),
      log: [],
    }
    run.log = [{ at: run.startedAt, kind: 'start', text: `Started on ${run.model}${run.finalizing ? ' to fold in your answers' : ''}` }]
    await update($, runs, all => ({ ...all, [id]: run }))
    tick ??= $.clock.every(400, () => update($, frame, f => (f + 1) % 1200))

    return started
  })

  for (const tool of Object.keys(PHASE_OF)) {
    on('tool.call', { tool }, async ($, e, next) => {
      const id = e.agentId
      if (!id || !tracked.has(id)) return next(e)

      const detail = (e as { query?: string; url?: string; file_path?: string })
      const kind: Entry['kind'] = tool === 'WebSearch' ? 'search' : tool === 'WebFetch' ? 'read' : 'file'
      const text = tool === 'WebSearch' ? `Searched: "${detail.query ?? ''}"` : tool === 'WebFetch' ? `Read page: ${detail.url ?? ''}` : `Read file: ${detail.file_path ?? ''}`
      const at = await $.clock.now()
      const index = { n: -1 }
      await update($, runs, all => {
        const r = all[id]
        if (!r) return all
        index.n = r.log.length
        return { ...all, [id]: { ...r, phase: PHASE_OF[tool], searches: r.searches + (tool === 'WebSearch' ? 1 : 0), log: [...r.log, { at, kind, text }] } }
      })
      const result = await next(e)
      const ms = (await $.clock.now()) - at
      await update($, runs, all => {
        const r = all[id]
        if (!r) return all
        const log = r.log.map((x, i) => (i === index.n ? { ...x, ms } : x))
        return { ...all, [id]: { ...r, phase: 'thinking', log } }
      })
      return result
    })
  }

  on('agent.report', async ($, e, next) => {
    if (tracked.delete(e.agentId)) {
      let done: Run | undefined
      await update($, runs, all => {
        done = all[e.agentId]
        const rest = { ...all }
        delete rest[e.agentId]
        return rest
      })
      if (done) {
        const endedAt = await $.clock.now()
        const questions = (/QUESTIONS:\s*([\s\S]*?)REFINED PROMPT:/.exec(e.text)?.[1] ?? '').split('\n').filter(l => /^\s*\d+\./.test(l)).length
        const words = (/<<<([\s\S]*?)>>>/.exec(e.text)?.[1] ?? '').split(/\s+/).filter(Boolean).length
        const result = e.status === 'completed' ? `Prompt ready: ${words} words, ${questions} question${questions === 1 ? '' : 's'} for you` : `Helper ${e.status}`
        const finished: Done = { ...done, endedAt, status: e.status, result, log: [...done.log, { at: endedAt, kind: 'done', text: result }] }
        await update($, history, h => [finished, ...h].slice(0, 5))
        const seconds = Math.round((endedAt - done.startedAt) / 1000)
        const word = e.status === 'completed' ? 'ready' : e.status
        $.ui.toast(`Prompt ${word} · ${done.model} · ${done.searches} searches · ${seconds}s`)
      }
      if (tracked.size === 0) {
        tick?.cancel()
        tick = undefined
      }
    }

    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const live = Object.values(await read($, runs))
    if (live.length === 0 || e.props.hasSurvey) return next(e)

    const f = await read($, frame)
    const now = await $.clock.now()
    const { Box, Text } = $.ui.resolve(e)
    const line = (r: Run) => {
      const doing = r.finalizing ? 'finalizing the prompt' : LABEL[r.phase]
      const searches = r.searches ? ` · ${r.searches} search${r.searches > 1 ? 'es' : ''}` : ''
      return { doing: `${doing}${searches}`, secs: `${Math.round((now - r.startedAt) / 1000)}s` }
    }

    if (e.surface === 'desktop') {
      const { Svg, Button } = $.ui.resolve(e)
      return (
        <Box flexDirection="column">
          {live.map((r, i) => {
            const pose = r.finalizing ? 'finalizing' : r.phase
            const { doing, secs } = line(r)
            return (
              <Box key={`${i}-${pose}`} flexDirection="row" alignItems="center" gap={1}>
                <Svg key={pose} source={forgeSvg(pose)} alt={`Forge is ${doing}`} width={108} height={68} />
                <Box flexDirection="column">
                  <Text bold>Forge · refining with {r.model}</Text>
                  <Text>{doing}</Text>
                  <Text dimColor>{secs}</Text>
                </Box>
                <Button key={`forge-${i}`} label="See what it's doing" variant="secondary" onPress={() => openPane($)} />
              </Box>
            )
          })}
        </Box>
      )
    }

    return (
      <Box flexDirection="column">
        {live.map((r, i) => {
          const frames = FRAMES[r.phase]
          const { doing, secs } = line(r)
          return (
            <Box key={String(i)}>
              <Text color="cyan">{frames[f % frames.length]} </Text>
              <Text>
                {r.model} · {doing}
              </Text>
              <Text dimColor> · {secs}</Text>
            </Box>
          )
        })}
      </Box>
    )
  })
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'forge', description: 'Show what the /refine helper is doing, live' })
    return next(e)
  })

  on('command.run', { command: 'forge' }, async $ => {
    await openPane($)
    return { text: 'Forge activity pane opened.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const live = Object.values(await read($, runs))
    const past = await read($, history)
    await read($, frame) // redraw with the ticker so running times move
    const now = await $.clock.now()
    const secs = (ms: number) => `${(ms / 1000).toFixed(1)}s`
    const icon: Record<Entry['kind'], string> = { start: '▶', search: '🔍', read: '📄', file: '📁', done: '✔' }
    const block = (r: Run | Done, isLive: boolean, k: string) => (
      <Box key={k} flexDirection="column" marginBottom={1}>
        <Text bold>{isLive ? '● Working' : 'Finished'} · {r.model} · {r.task}</Text>
        {r.log.map((x, i) => (
          <Text key={String(i)} dimColor={!isLive}>
            {'  '}+{secs(x.at - r.startedAt)} {icon[x.kind]} {x.text}{x.ms !== undefined ? ` (${secs(x.ms)})` : isLive && x.kind !== 'start' && x.kind !== 'done' ? ' …' : ''}
          </Text>
        ))}
        {isLive && <Text color="cyan">{'  '}now: {(r as Run).finalizing ? 'finalizing the prompt' : LABEL[(r as Run).phase]} · {secs(now - r.startedAt)}</Text>}
      </Box>
    )
    return (
      <Box flexDirection="column">
        {live.length === 0 && past.length === 0 && <Text dimColor>No /refine runs yet in this chat.</Text>}
        {live.map((r, i) => block(r, true, `l${i}`))}
        {past.map((r, i) => block(r, false, `h${i}`))}
      </Box>
    )
  })
}
