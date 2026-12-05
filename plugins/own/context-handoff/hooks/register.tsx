import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Level, Phase, Thresholds, Usage } from '../types'

// ---------------------------------------------------------------------------
// context-handoff: watch the real context fill, offer a handoff to a fresh chat
// at the end of a turn, and open that chat with one Enter.
//
// Thresholds are in absolute tokens, not just percent: answer quality and cost
// track how many tokens are re-read each turn, whatever the window size. A
// percent cap keeps small windows safe. Both adapt to the person over time
// (see `learn*` below), so nothing here needs retuning when models change.
// ---------------------------------------------------------------------------

const PLUGIN = 'context-handoff'
const DIR = '.claude/handoffs'

const DEFAULTS: Thresholds = { nudge: 90_000, urgent: 150_000, dismissStreak: 0 }
const NUDGE_PCT_CAP = 50
const URGENT_PCT_CAP = 75
const SNOOZE_TOKENS = 25_000
const MIN_NUDGE = 40_000

const usage = atom({ plugin: 'context-handoff', key: 'usage' } as const, null, { shape: 'usage-1' })
const phase = atom({ plugin: 'context-handoff', key: 'phase' } as const, 'idle' as Phase, { shape: 'phase-1' })
const handoffPath = atom({ plugin: 'context-handoff', key: 'handoffPath' } as const, null as string | null)
const snoozeUntil = atom({ plugin: 'context-handoff', key: 'snoozeUntil' } as const, 0)
const isDismissed = atom({ plugin: 'context-handoff', key: 'isDismissed' } as const, false)
const pendingResume = atom({ plugin: 'context-handoff', key: 'pendingResume' } as const, null as string | null)

const WRITE_PROMPT =
  'Context is getting large. Use the context-handoff "write-handoff" skill now: ' +
  `write a handoff file under ${DIR}/ so a fresh chat can continue this work. ` +
  'Stop after writing it and tell me the file path.'

const resumePrompt = (path: string) =>
  `Resume from the handoff file @${path} — use the context-handoff "resume-handoff" skill: ` +
  'read it, verify the current state, then continue with its Next steps. '

// --- thresholds, learned per person across sessions ------------------------

async function thresholds($: any): Promise<Thresholds> {
  const held = (await $.store.get('thresholds')) as Thresholds | undefined
  return { ...DEFAULTS, ...(held ?? {}) }
}

function levelOf(u: Usage, t: Thresholds): Level {
  const urgentAt = Math.min(t.urgent, (u.window * URGENT_PCT_CAP) / 100)
  const nudgeAt = Math.min(t.nudge, (u.window * NUDGE_PCT_CAP) / 100)
  if (u.tokens >= urgentAt) return 'urgent'
  if (u.tokens >= nudgeAt) return 'nudge'
  return 'none'
}

// Said "not now" three times in a row at a nudge: nudge later from now on.
async function learnFromDismiss($: any) {
  const t = await thresholds($)
  const streak = t.dismissStreak + 1
  const next =
    streak >= 3
      ? { ...t, nudge: Math.min(t.nudge + 15_000, t.urgent - 20_000), dismissStreak: 0 }
      : { ...t, dismissStreak: streak }
  await $.store.set('thresholds', next)
  if (streak >= 3) $.ui.toast(`Handoff: I'll nudge later now (~${Math.round(next.nudge / 1000)}k tokens).`)
}

// Took the handoff right as the nudge appeared: nudging a little earlier is welcome.
async function learnFromAccept($: any, u: Usage | null) {
  const t = await thresholds($)
  const isPrompt = u !== null && u.tokens < t.nudge + 10_000
  const next = {
    ...t,
    nudge: isPrompt ? Math.max(MIN_NUDGE, t.nudge - 5_000) : t.nudge,
    dismissStreak: 0,
  }
  await $.store.set('thresholds', next)
  const history = ((await $.store.get('history')) as any[] | undefined) ?? []
  await $.store.set('history', [...history, { at: await $.clock.now(), tokens: u?.tokens ?? 0 }].slice(-30))
}

// --- opening the fresh chat -------------------------------------------------

function textOf(result: any): string {
  return (result?.content ?? []).map((c: any) => c?.text ?? '').join('\n')
}

async function openFreshChat($: any, prompt: string) {
  const path = await read($, handoffPath)
  if (path) await $.store.set(`consumed:${path}`, true)

  // 1) Desktop app: a new session in the same folder, focused.
  try {
    const started = await $.mcp.call('ccd_session', 'start_session', {
      title: `Continue: ${(path ?? 'handoff').split('/').pop()?.replace(/\.md$/, '')}`,
      prompt,
      initiation: 'user_asked',
      target: 'local',
    })
    const text = textOf(started)
    const id = text.match(/session_[A-Za-z0-9_-]+/)?.[0] ?? text.match(/"session_id"\s*:\s*"([^"]+)"/)?.[1]
    if (!started.isError && id) {
      await $.mcp.call('ccd_window', 'open_session_in', { session_id: id, target: 'focus' }).catch(() => undefined)
      await update($, phase, () => 'opened' as Phase)
      $.ui.toast('Fresh chat opened from the handoff.')
      return
    }
    if (!started.isError && /task_/.test(text)) {
      await update($, phase, () => 'opened' as Phase)
      $.ui.toast('A "Continue" card is waiting — press Start on it.')
      return
    }
  } catch {
    // not in the desktop app, or the tool is not offered here: fall through
  }

  // 2) Anywhere else: clear this chat and send the prompt as its first message.
  try {
    await $.command.run({ command: 'clear' })
    await update($, phase, () => 'idle' as Phase)
    await update($, handoffPath, () => null)
    await $.prompt.submit({ text: prompt })
    return
  } catch {
    // 3) Last resort: put the prompt on the clipboard.
    await $.ui.copy({ text: prompt }).catch(() => undefined)
    $.ui.toast('Copied the resume prompt. Open a new chat in this folder and paste it.')
  }
}

// --- writing the handoff ---------------------------------------------------

let writingSince = 0

async function startWriting($: any) {
  writingSince = await $.clock.now()
  await update($, handoffPath, () => null)
  await update($, phase, () => 'writing' as Phase)
  await $.prompt.submit({ text: WRITE_PROMPT })
}

async function newestSince($: any, since: number): Promise<string | null> {
  try {
    if (!(await $.fs.exists(DIR))) return null
    const files = (await $.fs.list(DIR)).filter(
      (f: any) => f.kind === 'file' && f.name.endsWith('.md') && f.name !== 'LEARNINGS.md' && f.mtimeMs >= since - 5_000,
    )
    const newest = [...files].sort((a: any, b: any) => b.mtimeMs - a.mtimeMs)[0]
    return newest ? `${DIR}/${newest.name}` : null
  } catch {
    return null
  }
}

// --- hooks ------------------------------------------------------------------

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    // Each name on its own: one refused name (another mod already owns it)
    // must not take the rest of startup down with it.
    for (const spec of [
      { name: 'context-handoff', description: 'Write a handoff now, then open a fresh chat from it with one Enter' },
      { name: 'context-stats', description: 'Show context-handoff thresholds and what it has learned' },
    ]) {
      try {
        await $.command.register(spec)
      } catch (err) {
        $.ui.log(`context-handoff: /${spec.name} not added (${String(err).slice(0, 120)})`)
      }
    }

    // A fresh session with a recent unused handoff: offer to resume from it.
    try {
      if ((await $.session.turns()) === 0 && (await $.fs.exists(DIR))) {
        const entries = (await $.fs.list(DIR)).filter(
          f => f.kind === 'file' && f.name.endsWith('.md') && f.name !== 'LEARNINGS.md',
        )
        const newest = [...entries].sort((a, b) => b.mtimeMs - a.mtimeMs)[0]
        const now = await $.clock.now()
        if (newest && now - newest.mtimeMs < 48 * 3600_000) {
          const path = `${DIR}/${newest.name}`
          if (!(await $.store.get(`consumed:${path}`))) await update($, pendingResume, () => path)
        }
      }
    } catch {
      // no folder, or unreadable: nothing to offer
    }

    return next(e)
  }).catch(($, e, next) => next(e))

  on('command.run', { command: 'context-handoff' }, async $ => {
    await learnFromAccept($, await read($, usage))
    await startWriting($)
    return { text: 'Writing a handoff…' }
  })

  on('command.run', { command: 'context-stats' }, async $ => {
    const t = await thresholds($)
    const u = await read($, usage)
    const history = ((await $.store.get('history')) as any[] | undefined) ?? []
    const k = (n: number) => `${Math.round(n / 1000)}k`
    return {
      text: [
        `Now: ${u ? `${k(u.tokens)} tokens (${u.percent}% of ${k(u.window)})` : 'no reading yet'}`,
        `Nudge at ${k(t.nudge)} (or ${NUDGE_PCT_CAP}%), urgent at ${k(t.urgent)} (or ${URGENT_PCT_CAP}%)`,
        `Handoffs taken: ${history.length}${history.length ? `, avg at ${k(history.reduce((s, h) => s + h.tokens, 0) / history.length)}` : ''}`,
        `Dismiss streak: ${t.dismissStreak}/3`,
      ].join('\n'),
    }
  })

  // A handoff file written by the model: remember it.
  on('tool.call', { tool: 'Write' }, async ($, e, next) => {
    const ran = await next(e)
    const p = String(e.file_path ?? '')
    if (!ran.deny && !ran.isError && p.includes(`${DIR}/`) && p.endsWith('.md') && !p.endsWith('LEARNINGS.md')) {
      const rel = p.slice(p.indexOf(DIR))
      await update($, handoffPath, () => rel)
    }
    return ran
  }).catch(($, e, next) => next(e))

  // Natural break: measure only once a turn has finished, never mid-work.
  on('turn.complete', async ($, e, next) => {
    const done = await next(e)
    if ((e as any).agentId !== undefined) return done

    const { context } = await $.session.usage()
    if (context.tokens !== undefined && context.window > 0) {
      const u: Usage = { tokens: context.tokens, percent: context.percent ?? 0, window: context.window }
      await update($, usage, () => u)
      $.ui.status(`ctx ${Math.round(u.tokens / 1000)}k · ${u.percent}%`)
    }

    // The handoff turn ended: find its file even if it was not written with
    // the Write tool, and never leave the row stuck on "Writing…".
    if ((await read($, phase)) === 'writing') {
      const found = (await read($, handoffPath)) ?? (await newestSince($, writingSince))
      if (found) {
        await update($, handoffPath, () => found)
        await update($, phase, () => 'ready' as Phase)
      } else {
        await update($, phase, () => 'idle' as Phase)
        $.ui.toast('No handoff file was written. Try /context-handoff again.')
      }
    }

    return done
  }).catch(($, e, next) => next(e))

  // The row above the prompt.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if ((e.props as any).isCollapsed) return next(e)
    if ((e.props as any).hasSurvey) return next(e)
    const { Box, Button, Input, Text } = $.ui.resolve(e)

    // 1) Fresh chat with a waiting handoff.
    const resume = await read($, pendingResume)
    if (resume) {
      return (
        <Box flexDirection="row" gap={1}>
          <Text>Recent handoff found: {resume.split('/').pop()}</Text>
          <Button
            key="resume"
            label="Resume from it"
            onPress={async () => {
              await $.store.set(`consumed:${resume}`, true)
              await update($, pendingResume, () => null)
              await $.prompt.fill({ text: resumePrompt(resume), mode: 'replace' })
            }}
          />
          <Button key="resume-skip" label="Ignore" onPress={() => update($, pendingResume, () => null)} />
        </Box>
      )
    }

    const p = await read($, phase)
    const path = await read($, handoffPath)

    // 3) Handoff written: edit the prompt, press Enter, a fresh chat opens.
    if (p === 'ready' && path) {
      return (
        <Box flexDirection="column">
          <Text bold>Handoff ready → {path}</Text>
          <Text dimColor>Add anything at the end, then press Enter to open a fresh chat with it.</Text>
          <Input
            key="resume-prompt"
            value={resumePrompt(path)}
            rows={3}
            autoFocus
            submitLabel="open fresh chat"
            onSubmit={value => openFreshChat($, value)}
          />
          <Box flexDirection="row" gap={1}>
            <Button key="copy" label="Copy prompt" onPress={() => $.ui.copy({ text: resumePrompt(path) })} />
            <Button key="stay" label="Stay here" onPress={() => update($, phase, () => 'idle' as Phase)} />
          </Box>
        </Box>
      )
    }

    if (p === 'writing') return <Text dimColor>Writing handoff…</Text>
    if (p === 'opened') return next(e)

    // 2) Nudge / urgent.
    const u = await read($, usage)
    if (!u) return next(e)
    const level = levelOf(u, await thresholds($))
    if (level === 'none') return next(e)
    if (level === 'nudge' && ((await read($, isDismissed)) || u.tokens < (await read($, snoozeUntil)))) return next(e)

    const k = Math.round(u.tokens / 1000)
    return (
      <Box flexDirection="row" gap={1}>
        <Text color={level === 'urgent' ? 'red' : 'yellow'}>
          {level === 'urgent'
            ? `Context ${k}k (${u.percent}%): quality and cost are suffering — hand off now.`
            : `Context ${k}k (${u.percent}%). Good moment for a fresh chat?`}
        </Text>
        <Button
          key="write"
          label="Write handoff"
          onPress={async () => {
            await learnFromAccept($, u)
            await startWriting($)
          }}
        />
        <Button key="snooze" label="Later" onPress={() => update($, snoozeUntil, () => u.tokens + SNOOZE_TOKENS)} />
        {level === 'nudge' && (
          <Button
            key="dismiss"
            label="Not this chat"
            onPress={async () => {
              await update($, isDismissed, () => true)
              await learnFromDismiss($)
            }}
          />
        )}
      </Box>
    )
  }).catch(($, e, next) => next(e))
}
