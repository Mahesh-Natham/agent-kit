---
name: resume-handoff
description: Pick up work in a fresh chat from a handoff file in .claude/handoffs/. Use whenever the first message mentions a handoff file, says "resume", "continue from the handoff", "pick up where we left off", or "continue from last session", or attaches a file from .claude/handoffs/. It also records what the handoff missed, so future handoffs get better.
---

# Resume from a handoff

You're the fresh chat. A previous chat wrote a handoff so you can continue without its
history. Trust it, but check it. Code may have changed since it was written, and the
writer may have been wrong.

## Steps

1. **Read** the handoff file named in the message. If none is named, read the newest
   `.claude/handoffs/*.md` (not `LEARNINGS.md`).
2. **Verify cheaply** before acting. Run `git status --short` and check that the files under *Files* exist.
   If *Current state* says something passes or fails and checking is fast (one test or
   one command), check it. Don't re-explore the whole codebase. The handoff exists so you
   don't need to.
3. **Brief the user in 2–4 lines:** what you understood the goal and the next step to be,
   plus anything that doesn't match what you found. If the user added notes after the
   resume prompt, those take priority over the handoff.
4. **Continue** with *Next steps*. If an *Open question* blocks the first step, ask it
   now. Otherwise, get going.

## Make the next handoff better

This is how the system keeps improving on its own, whatever the model or project.

Keep a quiet mental note of **gaps**. A gap is anything you had to rediscover or ask
about that the handoff should have told you, or anything in it that was wrong or
misleading. For example: a decision you couldn't find the reason for, a command you
had to work out, or a failed approach you nearly repeated.

Once you've finished the first real piece of work (or at the end if that comes first),
if there were gaps, update `.claude/handoffs/LEARNINGS.md`:

```markdown
# Handoff lessons
Things fresh chats had to rediscover. The handoff skill reads this before writing.
- Always include <kind of info>: <one-line reason / example>
```

- Write lessons as **general rules** ("include the dev server command and port"), not
  one-off facts ("the port is 5173"). One-off facts belong in the next handoff itself.
- Merge with existing bullets instead of repeating them. Keep the file under about 25 bullets.
  When it's full, drop the least useful lesson.
- No gaps means no edit. Don't add noise.

Mention the update in one line ("Noted 1 lesson for future handoffs") and move on.
