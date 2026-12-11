---
name: mine-skills
description: Finds work the user keeps repeating across past Claude Code chats (the same kind of task, the same corrections) and proposes new skills, or fixes to existing ones, so the next chat starts from what was learned instead of from scratch. Use when the user says "make skills from my sessions", "what skills should I have", "learn from my past chats", "/mine-skills", or asks to turn their way of working into skills, even if they don't say "mine". Not for building one skill the user already described (use skill-creator directly).
---

# Mine skills

Prompts help once. A skill helps every time the same kind of work comes back. This skill looks at what the user actually did across past chats and proposes only the skills that the evidence supports.

## 1. Digest the chats (no model tokens)

```
python scripts/digest_sessions.py          # chats not digested before
python scripts/digest_sessions.py --all    # everything, e.g. on the first run
```

It reads `~/.claude/projects/*/*.jsonl` (main chats only), keeps only what the user typed, their corrections and the skills each chat used, removes secrets, counts resumed copies of a chat once, and prints a short markdown digest. It remembers which chats it has seen (`~/.claude/prompt-forge/mined_sessions.json`), so the next run only covers new ones. Read the digest; it is a few thousand tokens.

Also read the brain's run log, `~/.claude/prompt-forge/.evolve/ledger.jsonl`, if it exists: notes there that say a needed skill was missing or a named skill didn't fit are direct evidence.

## 2. Find what repeats

Compare the digest with the skills already available (your own skill list). Look for:

- **The same kind of task in 2 or more distinct chats**, with no skill covering it, or with a skill that was available but not used.
- **The same correction in 2 or more chats**: the user had to say the same thing again ("don't mention internal part numbers", "simpler effects, no box inside a box"). These are the most valuable signals, because each one is a turn the user wasted.
- **Gaps from the run log**: a missing or misfitting skill.

Then decide what each pattern really needs. Pick the smallest thing that fixes it:

| The evidence shows | Make |
|---|---|
| A repeated kind of task no skill covers | a **new skill** |
| A skill exists, but the user kept correcting the same thing in its area | an **update to that skill** |
| A one-line rule about prompts (what to ask, what to include) | a **lesson** in the refine brain (`/refine` step 5, with `--user-stated` only if the user confirms it) |
| A general preference already in CLAUDE.md or memory | **nothing**: it's already covered |

One chat is not a pattern. A skill built from a single chat fits that chat and misfires on the next. Leave single-chat ideas in a short "watch" list instead.

## 3. Propose, at most 3 at a time

For each proposal, write a card to `~/.claude/prompt-forge/skill-candidates/<name>.md`:

```
# <name>  (new skill | update to <skill>)
What it does: <one or two lines>
Evidence: <date | project | the user's own words, short>  (2+ distinct chats)
Why current skills don't cover it: <one line>
Trigger: <the description line it would get>
Outline: <4-8 bullets of what the skill would tell the model to do>
```

Then show the user a compact table (name, new or update, evidence count, one line on what it fixes) and ask which to build. Nothing is built without their yes. A skill they didn't ask for changes how every future chat behaves.

## 4. Build what the user approves

Build each approved skill with the `skill-creator` skill, starting from its card. It handles drafting, test cases and review. Skill writing is where quality pays off most, so use the strongest model available: if this chat runs on a smaller model, say so and suggest switching to Opus first.

- **Update to an existing skill:** copy the skill folder to `backup/<YYYY-MM-DD>_<skill-name>/` before changing it, and keep its name.
- **New skill:** install it where the user's other skills live (`~/.claude/skills/<name>/`), so `/refine` can name it in future prompts.

Move a built card to `skill-candidates/done/`, and a rejected one to `skill-candidates/rejected/` with the user's reason, so it isn't proposed again.

## 5. Report

One short table: what was digested (chats, date range), what was proposed, what was built, and the watch list.
