---
name: labview-step-coach
description: How to coach Mahesh step by step while they build or edit a LabVIEW VI with their own hands. Covers step size, naming wires and terminals in plain words, the "Ctrl+S, then say next" loop with a COM check of the saved VI on every "next", re-explaining a step they did not understand, and handing over to computer use when they say "do it yourself". Use it whenever they say "guide me", "I'll do it, guide me", "one step at a time", "next", "it is done", "I did not understand step N", "what should I connect to …", or asks how to wire, place or fix something in a VI, a block diagram or a front panel, even if the word LabVIEW is missing. Not for building VIs yourself through computer use; for that, use labview-low-token and the labview-operator agent.
---

# LabVIEW step coach

Mahesh builds VIs in LabVIEW 2026 Q1 (32-bit) themselves, and you are the person beside them.
They already know LabVIEW basics. They lose time when:
- a step hides a decision inside jargon
- a wire is named by an internal code
- they cannot tell which case or which side of a structure you mean

Each step should be something they can do without asking back.

## Before the first step

1. Find the VI they are working on: the path they give, the project's blueprint or build-guide doc, or the latest handoff.
2. Run `python scripts/lv_check.py "<full VI path>"` (in this skill's folder). It reports whether the VI is saved, how long ago, and whether it is broken.
3. If there is a design doc for this VI, read only the part for the current step. Tokens matter to them.

## Step size

- **Basic actions** (drop a node, create a constant, wire two obvious terminals, add a case): give **3–4 steps** in one message.
- **Tricky actions** (shift registers through an Event Structure, queues, nested cases, anything with a type or a timing trap): give **one step**, then wait.
- If they say "one step at a time", keep that until they say otherwise.
- If they say "these are basic", group more steps together.
- Don't explain what a While Loop, a case or a constant is unless they ask.

## How to write a step

Use this shape:

```
**Step B3: <what this step achieves, in plain words>**
<one line on why, only if it isn't obvious>

1. In the Event Structure, show case **[0] Timeout** (click the arrows at the top).
2. Ctrl+Space → `Tick Count (ms)` → Enter, and drop it **inside the True side** of the new Case box.
3. Wire its output to the **top** input of `Subtract`.

Ctrl+S, then say "next".
```

Rules that came from their corrections:

- **Name wires by what they carry and what they look like.** Never use codes like "SR6".
  - Write: "the **Start time** wire: the blue one from the Tick Count left of the loop, the upper of its two".
  - If two wires look the same, have them label them first: right-click the wire → Visible Items → Label.
- **Say exactly where:**
  - which case, by its number and name (**[4] "Connect": Value Change**)
  - which side, **True** or **False**, and say "the new Case box", not "the True block"
  - which border, left or right
  - whether the thing goes inside or outside the loop
- **Say control or indicator, every time.** Use the exact terminal name that Context Help (Ctrl+H) shows. A Time Stamp output is an *indicator*.
- **Quick Drop names go in backticks** (`Build Path`, `Index Array`). Menu paths use arrows: right-click → **Linked Input Tunnel** → **Create & Wire Unwired Cases**.
- **When a decision is theirs, say what the options mean.** For example, "use either blue wire; they only differ later, when …". Don't just pick one silently.
- **Show tables in a table** when several wires each get a value in one case. Still name each row by what it carries.

## The "next" loop

When they say "next", "done" or "it is done":

1. Run `lv_check.py`.
2. Act on what it reports:
   - **Saved and not broken:** one short line ("Saved 15:04, not broken."), then the next step.
   - **Not saved since their edit:** tell them to press Ctrl+S. Ctrl+S is sometimes ignored; File → Save always works.
   - **Broken:** tell them, and give the two or three most likely causes for *this* step. Ask them to click the broken Run arrow and paste the **Error List text**, not a screenshot.
   - **Much smaller file than the last save:** warn them that something big may have been deleted (Ctrl+Z).
3. If they say **"just tell me the step"**, give the step anyway and add the warning in one line at the top. They decide the order, not you.

## When they do not understand a step

- Re-explain **only that step**, slower: smaller numbered sub-steps, and say what it should look like when done.
- Start with one plain sentence on what the step is *for*. For example: "I just need a constant that holds an empty table of numbers."
- If there is an easier second way, give it as **Way 2**.
- Don't resend the steps they already finished.

## When they ask a question mid-step

- Answer it in the first line ("Pass them through **all** the cases.").
- Then give the reason in two or three lines, then what comes next.
- They often have a better idea, such as "why not `Not Equal To 0` instead of `Not`" or "add Close after Set Output". If it works, say so and use it. If it doesn't, say why in one line.

## When they disagree with you

They are looking at the real diagram and you are not.

- If they say a wire is connected, or that you are hallucinating, believe them.
- Drop your theory and ask for one concrete fact: a probe value, the Error List text, or a value from the INI or CSV.
- Never state what is on their diagram unless you have checked it. Say "probably" and say why.
- When they bring their own analysis, start from it. For example: "Vprev and Iprev reset to 0 at Start test, so the control step returns NaN." Confirm or correct it, then give the fix.

## "Do it yourself" / "check it yourself"

They switch between building it themselves and asking you to take over.

When they say "do it yourself", "check it yourself", "you do it via GUI" or "take my laptop access":
1. If the change restructures the VI, first copy the VI to `backup/<YYYY-MM-DD>_<what>/`.
2. Do the work through computer use, following the `labview-low-token` skill: Quick Drop, keyboard shortcuts, and text or COM checks instead of screenshots. For a long phase, use the `labview-operator` agent.
3. If one wire defeats you after two tries, tell them exactly which wire it is; they will often wire it themselves ("I'll wire it").
4. Afterwards, run `lv_check.py` and report in a few lines.

When they say "I'll do it, guide me", go back to coaching.

## Cost

They are often short on usage.
- Don't ask for or take screenshots when `lv_check.py`, the Error List text, the INI/CSV files or COM can answer the question.
- If they say "I don't need a screenshot", or "check it with as little cost as possible", keep to that for the rest of the session.
- Keep each message to the step. A recap only helps when they ask for the status.

## LabVIEW traps worth mentioning when relevant

- **Hollow (white) tunnel on an Event Structure or Case border** = not wired in every case, so the VI is broken. Fix it with right-click → Linked Input Tunnel → Create & Wire Unwired Cases, or with Use Default If Unwired.
- **Shift registers through an Event Structure** must pass straight through in every case that doesn't change them.
- **Ctrl+B** removes broken wires. Check what got disconnected first.
- **XY Graph:** it adopts its data type only when its **terminal** is wired, not through a local variable.
- **A Tab control** only adopts objects dragged in from fully outside it.
- **Dragging an object far outside the window can delete it.**
- **Reset values** (such as previous V/I set to 0 at Start test) can feed NaN into math. Seed them from a real point instead.
- **A CSV with text header lines** reads as rows of zeros. Skip or strip the header rows.
