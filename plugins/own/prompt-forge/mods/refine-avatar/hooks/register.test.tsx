import { expect, test } from 'claude-code/testing'

const BAND = { plugin: 'refine-avatar', component: 'AbovePrompt', props: { hasSurvey: false } } as const

test('the helper row follows a refiner run and clears when it reports', async ($, on) => {
  // Nothing sits beneath the plugin: these hooks stand for the engine.
  on('agent.spawn', (_, e) => ({ model: 'claude-sonnet-5-5', agentId: e.subagentType === 'prompt-refiner' ? 'a1' : 'b1' }))
  on('tool.call', () => ({ result: {} }))
  on('agent.report', (_, e) => ({ text: e.text }))
  on('clock.now', () => ({ value: 1000 }))
  on('clock.every', () => ({ value: undefined }))
  on('ui.toast', () => ({ value: undefined }))
  on('ui.open', () => ({ value: { isPlaced: true } }))

  await $.agent.spawn({ prompt: 'SIZE: large', subagentType: 'general-purpose' })
  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...BAND, surface } as never)
    expect(await ui.find({ type: 'Text', text: /Sonnet/ })).toBeUndefined() // other helpers get no row
    await ui.unmount()
  }

  await $.agent.spawn({ prompt: 'SIZE: large', subagentType: 'prompt-refiner' })
  await $.tool.call({ tool: 'WebSearch', query: 'flutter vs expo', agentId: 'a1' } as never)
  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...BAND, surface } as never)
    const row = await ui.find({ type: 'Text', text: /thinking it through/ })
    expect(row?.text).toContain('thinking it through · 1 search')
    expect(await ui.find({ type: 'Text', text: /Sonnet/ })).toBeDefined()
    await ui.unmount()
  }

  const PANE = { plugin: 'refine-avatar', component: 'Pane', requestId: 'forge-activity', props: { title: 'Forge', isFocused: false, bodyColumns: 80, placement: 'dock', scroll: { offset: 0, bodyRows: 20 }, view: {} } } as const
  const pane = await $.ui.mount({ ...PANE, surface: 'desktop' } as never)
  expect(await pane.find({ type: 'Text', text: /Searched: "flutter vs expo"/ })).toBeDefined()
  await pane.unmount()

  await $.agent.report({ agentId: 'a1', subagentType: 'prompt-refiner', status: 'completed', text: 'QUESTIONS:\n1. Who? | options: A\nREFINED PROMPT:\n<<<\nBuild it well\n>>>' } as never)
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' } as never)
  expect(await ui.find({ type: 'Text', text: /Sonnet/ })).toBeUndefined()
  await ui.unmount()
  const after = await $.ui.mount({ ...PANE, surface: 'desktop' } as never)
  expect(await after.find({ type: 'Text', text: /Prompt ready: 3 words, 1 question for you/ })).toBeDefined()
  await after.unmount()
})
