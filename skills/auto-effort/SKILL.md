---
name: auto-effort
description: Matches this session's reasoning effort to the work, so high effort is not wasted on basic tasks. It drops the session to low for small edits, renames, quick lookups and running commands, and raises it back to high for planning, design, debugging and new builds, using the desktop app's set_session_effort tool. Use this at the start of every task in the Claude desktop app, whenever the kind of work changes (from planning to small edits, or from edits back to something hard), and when the user says things like "this is a waste of effort", "switch to low" or "think harder", even if they never mention effort.
---

# Auto effort

Mahesh runs Opus 5.5 and starts sessions on **high** effort, so the first planning and thinking goes well. Later in the same chat the work often turns into small file edits, and high effort then burns usage for nothing. This skill makes Claude notice that and switch, so he doesn't have to remember.

## How the switch works

- Tool: `mcp__ccd_session_mgmt__set_session_effort` with `session_id: "self"` and `effort: "low"` or `"high"`. It is a deferred tool: load it first with ToolSearch `select:mcp__ccd_session_mgmt__set_session_effort` (do this only when you actually decide to switch).
- It applies from the **next model request**, which includes the next tool-call step in the same turn. So switching at the start of a multi-step task pays off right away. Switching just before a one-line answer saves nothing.
- The app shows Mahesh an **approval prompt** for each change. He chose to approve each one, so every switch costs him a click. That's why switches should be rare and clearly worth it.
- His standing rule in `~/.claude/CLAUDE.md` is his permission to make these changes. Never change the **model**, only the effort.
- If you don't know the current level (for example, early in a chat), check with `mcp__ccd_session_mgmt__get_session` `"self"` (its `effort` field) before switching. After that, remember what you set during the conversation instead of checking again.

## Basic or hard?

**Basic → low.** The path is already clear and the work is mechanical:
- small edits to a file you already understand: change a value, fix a typo, rename, reword a line, add an item that follows an existing pattern
- running a script, test or command and reporting the result
- reading a file or value and answering a factual question about it
- formatting, moving or copying files, updating a list or table
- applying a fix that was already decided earlier in the chat

**Hard → high.** Judgment, design or diagnosis is needed:
- planning a new project, skill, VI, document or feature; choosing an approach or technology
- debugging something whose cause is unknown, or a test that fails for a reason nobody has found
- restructuring a large file, or changing something many other parts depend on
- writing something customer-facing or long that has to be right the first time (a datasheet, manual or paper section)
- anything that has already gone wrong twice at low

When it's unclear, leave the level as it is. A wrong switch costs a click and maybe a weaker answer. A missed switch only costs a little extra usage.

## When to switch

1. At the start of each new request, judge whether it's basic or hard.
2. Switch only when the judgment differs from the current level **and** the work ahead is more than a quick reply (several tool calls or files). Don't flip back and forth inside one task.
3. If a "basic" task turns out to be tricky (an edit breaks something and the cause is unclear), switch back to high before digging in.
4. When you switch, tell Mahesh in one plain line, e.g. "Switching to low effort: these are small edits." That way the approval prompt makes sense to him.

## Examples

- Session on high, request: "change the baud rate in config.py to 115200". This is a single edit, and the switch would only take effect after the edit is done, so just do it. No switch.
- Session on high, request: "now update the units in all six of these VIs' labels the same way". This is mechanical and has many steps, so switch to low first.
- Session on low, request: "the COM test fails with a timeout and I don't know why". The cause is unknown, so switch to high first.
- Session on low, request: "plan the next phase of the rebuild". This is planning, so switch to high.
