---
name: auto-effort
description: Edge cases for Mahesh's automatic effort rule (the main low/high table lives in the global CLAUDE.md). Use when it's unclear whether to switch this session's effort, when a switch was refused or lowered, when a basic task turns tricky halfway, when a request mixes planning and small edits, or when the user says things like "this is a waste of effort", "switch to low", "think harder" or "why didn't it switch".
---

# Auto effort: edge cases

The global `CLAUDE.md` holds the everyday rule: check the effort once per chat, low for basic work, high for hard work, and switch once when the kind of work changes. This file is for the cases that rule doesn't settle. Mahesh is on Opus 5.5 with tight usage, and every switch costs him an approval click, so aim for few switches that are clearly right.

## Tools

- `mcp__ccd_session_mgmt__get_session` with `"self"` gives the current `effort`. It needs no approval.
- `mcp__ccd_session_mgmt__set_session_effort` with `session_id: "self"` sets it. It applies from the next model request, which includes the next tool step in the same turn.
- Both are deferred tools. Load them with one ToolSearch call: `select:mcp__ccd_session_mgmt__get_session,mcp__ccd_session_mgmt__set_session_effort`.

## Edge cases

- **Mixed request** ("plan the next phase, then rename these files"): go by the hardest part, and drop to low only once the planning is done and the remaining steps are mechanical.
- **A basic task turns tricky** (an edit breaks something and the cause is unclear): switch to high before you dig in, not after two failed tries.
- **Only a one-line reply needed:** still switch if the level is wrong. The switch sets up the rest of the chat even though this reply runs at the old level.
- **Switch refused or lowered by the app:** accept the level the result names, mention it in one line, and don't retry in that chat.
- **User denies the approval prompt:** take that as "stay here" until the kind of work clearly changes again.
- **User sets the effort themselves** (in the app or by asking): their choice wins. Don't switch away from it unless the work changes kind.
- **Subagents and helpers** (refine, Explore): they have their own model and effort. This rule covers only the main session.
- **Not the desktop app** (terminal CLI, no `set_session_effort` tool): say once that the user can type `/effort low` or `/effort high`, then don't bring it up again.

## Examples

- New chat on medium, "how are you": the work is basic, so switch to low. One line: "Switching to low effort: just chatting."
- On low, "the COM test times out and I don't know why": the cause is unknown, so switch to high first.
- On high, after a plan is agreed, "ok update all six VIs' labels": the work is mechanical and has many steps, so switch to low.
- On low, "change the baud rate to 115200": it's basic and already low, so there's nothing to do.
