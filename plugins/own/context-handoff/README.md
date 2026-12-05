# context-handoff

Long chats get slow, expensive, and forgetful, because every turn re-sends the whole history.
This plugin watches the **real** context size, offers a handoff to a fresh chat at the
end of a turn, and opens that chat for you with one Enter. It also learns over time.

## What you see
1. **Nudge** (yellow, ~90k tokens or 50%): `Context 95k (48%). Good moment for a fresh chat?`
   with the buttons **Write handoff**, **Later** (snooze +25k) and **Not this chat**.
2. **Urgent** (red, ~150k tokens or 75%): the same, but harder to ignore.
3. **Write handoff**: Claude writes `.claude/handoffs/<date>-<slug>.md` (goal, decisions and why,
   dead ends, exact errors and commands, files, next steps), then runs a cold-read check on it.
4. **Handoff ready**: a text box holds the resume prompt. Add your own notes at the end and
   press **Enter**. A fresh chat opens in the same project folder with that prompt.
   - In the Claude desktop app: a new session opens and gets focus.
   - Elsewhere: this chat is cleared and the prompt is sent as the first message.
   - If neither works: the prompt is copied to your clipboard.
5. Opening a new chat by hand within 48h shows **Resume from it** for the latest unused handoff.

## How it improves itself
- **Timing:** dismiss the nudge 3 times in a row and it nudges ~15k later. Accept it as soon as it
  shows and it nudges ~5k earlier. These settings are stored per user, across projects.
- **Quality:** the fresh chat writes down what the handoff missed in
  `.claude/handoffs/LEARNINGS.md` as general rules. The next handoff reads that file first.
- Thresholds use absolute tokens with a percent cap, so they stay sensible when models or
  window sizes change.

## Commands
- `/context-handoff`: write a handoff now.
- `/context-stats`: current thresholds, handoffs taken, and the dismiss streak.

Handoff files are added to `.git/info/exclude` (local only), so they're never committed by accident.
