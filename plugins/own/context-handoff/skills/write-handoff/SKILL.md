---
name: write-handoff
description: Write a handoff file so a brand-new chat can continue the current work without the old conversation. Use whenever the context-handoff mod asks for a handoff, the user runs /context-handoff, or the user says things like "context is getting long", "let's start a fresh chat", "summarize for a new session", "wrap up so I can continue later", "save where we are", or is about to stop for the day mid-task. Prefer this over a loose chat summary any time the work will continue somewhere else.
---

# Handoff

The goal: a fresh Claude, with no memory of this chat, reads one file and keeps working
as if it had been here all along — in a few thousand tokens instead of the whole chat.

A fresh agent can re-read code, run tests and `git diff` by itself. What it **cannot**
recover is what only lives in this conversation: the intent, the decisions and their
reasons, what was tried and failed, the user's preferences, and what's half-done.
Spend the words there. Don't spend them on things the files already say.

## Steps

1. **Read lessons first.** If `.claude/handoffs/LEARNINGS.md` exists, read it. It lists
   what past fresh chats had to rediscover, so this handoff should cover those things.
2. **Check the real state** instead of relying on memory: `git status --short`,
   `git diff --stat`, and the last test/build result if there was one. Done means proven
   done. Anything unverified goes under *In progress*.
3. **Write** `.claude/handoffs/YYYY-MM-DD-HHMM-<short-slug>.md` using the template below.
   Create the folder if needed. If it's a git repo and `.claude/handoffs/` isn't
   ignored yet, add it to `.git/info/exclude`. Handoffs can include private details, and
   that file stays on this machine without changing anything the user commits.
4. **Run a cold-read check.** Re-read the file as a stranger would. Could you do the first
   Next step without asking anything? Is every "it", "the bug", or "that approach"
   pinned to a concrete name, path or message? Fix any gaps.
5. **Stop.** Reply with just the file path and one line saying what's next. Don't
   continue the task in this chat. The point is to continue in the fresh one.

## Template

```markdown
# Handoff: <task in a few words>
_Written <date time> · from a chat of ~<N>k tokens_

## Goal
What the user ultimately wants and why, in 1–3 sentences. Include the definition of done.

## Current state
- Done (verified): …
- In progress: … (exactly where it stopped: file, function, step)
- Not started: …

## Decisions (and why)
- Chose X over Y because … (constraints the user stated go here too)

## Tried and failed — don't repeat
- Tried <approach> → failed because <reason / exact error>.

## Key facts
Exact strings a summary would blur: error messages, commands that work, versions,
URLs, IDs, config values. Copy these verbatim.

## Files
- `path/to/file.ts` — what it is / what changed (pointers, not pasted code)

## User preferences
How they like to work: style, things they said no to, how much to ask vs. just do.

## Open questions
Things that need the user's input. Mark which ones block progress.

## Next steps
1. The very next concrete action. It should be specific enough to start right away.
2. …
3. …
```

## Guidance

- **Use pointers over content.** Link `src/auth/session.ts:120`; don't paste it. Paste only
  what's hard to re-find: an error message, a one-off command, a snippet from a web page.
- **Compress dead ends to one line each.** The lesson matters, not the story.
- **Keep it short.** Aim for 300–900 words. Cut sections that don't apply instead of
  writing "N/A". A long handoff brings back the very problem it exists to fix.
- **Be honest about uncertainty.** "I believe X but didn't verify" is far more useful than a
  confident guess the next chat will build on.
- If several unrelated threads happened in this chat, focus on the one that will
  continue, and list the rest in a few lines under *Open questions*.
