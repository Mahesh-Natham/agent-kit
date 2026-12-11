---
name: refine
description: Turns a vague or under-specified request into a clear, researched build prompt before any work starts, using a cheaper helper model sized to the job (Haiku for medium jobs, Sonnet for big or vague ones) and naming the installed skills the main model should use. Use this whenever the user starts a new project or feature with a short or fuzzy ask like "build me an app for my gym", "make a website for X", "I want a tool that does Y", "create a dashboard for Z", or types /refine, even if they never say "prompt". Do not use it for small, clear, one-step tasks (fix this typo, rename this file, run the tests).
---

# Refine

A vague request costs more than it saves: the main model guesses, builds the wrong thing, and the user spends turns correcting it. This skill spends a little on a cheaper model up front so the expensive model gets a clear brief.

You (the main chat) stay in charge. The helper does the thinking and research; you route, ask the user, and then do the work.

## 1. Size the job (you decide, no extra call)

| Size | Looks like | What to do |
|---|---|---|
| Small | Clear, one step, local: "fix this typo", "rename x to y", "run the tests" | Skip this skill. Just do it. |
| Medium | Clear goal, a few details missing, no technology to choose: "add a dark mode toggle to settings" | Helper on **haiku**, no web search, at most 2 questions |
| Large | New project or app, vague goal, technology choices to make, several parts: "build me an app for my gym" | Helper on **sonnet**, web research, up to 5 questions |

When in doubt between two sizes, pick the smaller one: a medium brief that turns out thin can be re-run as large, but an unneeded large run wastes the most tokens.

The user can force a size: `/refine haiku`, `/refine sonnet`, `/refine opus`, or "skip refine" / "just do it" (then skip).

## 2. Brief the helper

Spawn the `prompt-refiner` agent (from this plugin; it may be listed as `prompt-forge:prompt-refiner`) with `model` set to the size's model. It carries its own instructions and only the tools it needs (read, web search, web fetch), which keeps its fixed cost low. Its prompt is this brief:

```
SIZE: medium | large
USER REQUEST: <their exact words>
ABOUT THE USER AND PROJECT: <3-6 lines you already know: working folder, what they build,
  preferences from CLAUDE.md or memory that affect this job, e.g. "follows phases: core first, polish later">
CANDIDATE SKILLS: <up to 12 lines, "name — what it does", from your own list of available skills,
  only ones that could plausibly help with this request; include skills the user made>
PROJECT FILES: <paths of the files or folders the request is about (existing code, specs, data),
  only if the request concerns existing work; do NOT read them yourself>
LESSONS: <the lines of ~/.claude/prompt-forge/.evolve/lessons.md whose "When ..." could match
  this request, copied as they are; leave this out if none match or the file has no lessons>
```

**Let the helper read the project, not you.** When the request is about existing files, list their paths under PROJECT FILES and stop there. Reading them on the main model costs the most expensive tokens in the whole flow; the helper reads them on Haiku or Sonnet and hands back short facts with file and line pointers, which you then use instead of re-reading. (Big reads you do yourself later are shrunk by the `input-router` mod, if it is on.)

**Always spawn the helper for medium and large jobs; never refine inline.** The cost saving comes from the cheap model doing this work, and the Forge avatar (the `refine-avatar` mod) only appears while a helper runs.

If no `prompt-refiner` agent is listed (the skill was installed on its own, without the plugin), use `general-purpose` instead and put the body of `../../agents/prompt-refiner.md` (everything below its frontmatter) before the brief. It works the same but costs more, because the general agent loads every tool.

Shortlisting skills yourself is cheap because the list is already in your context; the helper then decides which ones actually fit and which part of the job each one covers. Pass only what bears on this job: the helper starts cold and every line you send is read again. The lessons file is the brain (step 5). Paste the matching lessons in rather than asking the helper to read the file: in testing, Haiku skipped the read and the lesson was lost. The file is capped at 40 short lines, so reading it costs little.

## 3. Ask the user, then finish

The helper returns a block with `QUESTIONS` and a `REFINED PROMPT`.

- **No questions:** go to step 4.
- **Questions:** ask them with your question tool (AskUserQuestion), one question per item, using the helper's options and putting its recommended option first. If you have no question tool, ask them in plain text as a short numbered list. Then spawn the helper once more on the same model with `FINALIZE`, the previous `REFINED PROMPT`, and the user's answers. Finalizing needs no web search, so it is quick.

The user may answer "you decide": then the helper's recommended option stands.

## 4. Show it, then do it

Show the user the final prompt (it is short by design) and ask one thing: go ahead, or change something? On a go-ahead, treat the refined prompt as the user's request and start the work, using the skills it names. If they edit it, use their version.

Tell the user in one line which model did the refining, how many rounds and searches it ran, and how many tokens it used (the helper's first line plus the agent's usage report), so they can see what it cost. Keep those figures and the skills the prompt named: step 5 needs them.

## 5. After the build: feed the brain

A refined prompt is a guess about what the build will need. The build shows whether the guess was right, and that is what makes the next prompt better. The brain is `~/.claude/prompt-forge/.evolve/`, run by the user's `self-evolve` scripts in `~/.claude/skills/self-evolve/scripts/` (below, `SE`). If those scripts are missing, skip this step and tell the user once.

**When:** once per refined prompt, when its work is done (the user confirms it works, says it's finished, or drops it), or when the user types `/refine feedback`.

**1. Log the run** (one line, no extra model call):

```
python SE/log_run.py --root ~/.claude/prompt-forge --task "refine: <request, under 80 chars>" --outcome <pass|corrected|fail|abandoned> --note "size=<..> model=<..> rounds=<n> searches=<n> tokens=<n> named=<skills> used=<skills>; gap: <what the prompt missed or got wrong, or none>"
```

- `pass`: built as briefed. `corrected`: the user had to fix something the prompt got wrong or left out. `fail`: the prompt sent the build the wrong way. `abandoned`: dropped.
- The gap is about the *prompt*, not the code: a question that should have been asked, a constraint it left out, a tech choice the user overruled, a named skill that didn't fit, or a needed skill it missed.

**2. Turn repeated gaps into a lesson.** Read `~/.claude/prompt-forge/.evolve/ledger.jsonl`. When the same kind of gap shows in 2 or more runs, propose one lesson and accept it:

```
python SE/gate.py --root ~/.claude/prompt-forge propose --add "When <kind of request>, <do this> (because <what went wrong>)" --evidence R0003,R0007
python SE/gate.py --root ~/.claude/prompt-forge accept --tier evidence
```

If the user states a rule outright ("always ask me about the budget"), that counts on its own: use `--user-stated` instead of `--evidence`. One gap seen once stays in the log only. A single run is an anecdote, and a lesson written from it would steer every future prompt. The gate script enforces this, keeps at most 40 lessons, and refuses near-duplicates.

**3. Tell the user** in one line: what was logged, and whether a lesson was added.

## When it goes wrong

- Helper output missing the `REFINED PROMPT` block: run it once more with the same brief; if it fails again, tell the user and continue with their original request.
- Helper asks more questions than the size allows: ask only the ones marked as changing the plan, and let the rest default.
- The user's request turns out small after all: say so and just do it.
