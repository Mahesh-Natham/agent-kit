---
name: legacy-app-rebuild
description: Plans the rebuild of an old instrument-control or test application (especially LabVIEW) as a professional, industrial version. Covers reading the old VIs and project directly, an analysis of what it does and why its EXE fails on other PCs, a design spec with a dated Decisions table, phase 1 (rebuild what exists) before phase 2 extras, the prepared config and error files, and step-by-step milestone build guides. Use it when Mahesh says an old app is "not professional", "not industrial", "works on my PC but not after building the exe", "make a new version from scratch", "rebuild / modernise / v2", or hands over an old LabVIEW project, VIs or screenshots of a block diagram. Also use it for planning any hardware-control software rebuild (Modbus/serial power supplies, converters, test rigs), even outside LabVIEW.
---

# Legacy instrument app → professional rebuild

This is how the PV Emulator v1 (LabVIEW 2018, one big flat sequence) became v2 (LabVIEW 2026, queued loops, installer). Mahesh liked this order. Each stage ends with a short message and a decision for them, so they steer before effort is spent.

## Stage 1: Set up folders, never touch the old files

- Create `OldVersion_v1\` (move every old file and hidden state folder there, unchanged) and `<Product>_v2\` with `docs\ src\ config\ tools\ tests\`.
- Number the docs in the order they're made: `00_OldVersion_Analysis.md`, `01_Design_Spec_v2.md`, `02_M0_Build_Guide.md` …

## Stage 2: Read the old version directly

- `.lvproj` is XML: read it for build specs, main VI, paths, missing files.
- Binary VIs: `python -I scripts/vi_extract.py <scratch_dir> OldVersion_v1/*.vi`. It gives the LabVIEW version, control and indicator labels, subVI and typedef names, string constants and Formula Node code. It **cannot** give wiring.
- For the logic, ask for **screenshots in parts**: the front panel, then each block-diagram region, every case of every Case Structure, zoomed so labels are readable. Say exactly this up front, so the user doesn't send one blurry full image.
- For the device, search the web for its register map or protocol. Flag any scaling doubt (for example ×100 vs ×1000) with a one-minute bench test the user can do ("set 1.00 A, read register 0x0001").

Write `00_OldVersion_Analysis.md`:
1. File map: which VI is the real main and which are old copies
2. Features the old version has (this is the phase 1 checklist)
3. Problems:
   - **3.1 Why the EXE fails on other PCs** (put this first). Common causes:
     - no installer, so the Run-Time Engine and drivers (NI-VISA …) are missing or the wrong bitness
     - absolute paths
     - a missing main VI in the build spec
     - Express VIs or XNodes
     - huge default data saved in VIs
   - 3.2 Architecture and quality: one loop doing everything, locals everywhere, popups inside the control loop, no error handling, no safe shutdown, hard-coded serial settings, no logging, spelling mistakes in the UI
4. What the block diagram does, plus the bugs and risks seen in it
5. The device protocol map
6. What is still needed from the team: a short numbered list

## Stage 3: Ask only what blocks the design

Ask in one numbered list: the device and protocol, ratings, bitness of the LabVIEW install, and any unknowns. Accept "assume example values, we'll replace them later". Put example values in the INI with a comment, and record them in the Decisions table.

## Stage 4: Design spec (`01_Design_Spec_v2.md`)

Start with **0. Decisions (date)**: a table of every answer the user gave, updated each time they decide something. Then these sections:

Goals & non-goals · Feature list with **delivery phases** · Architecture (loops, communication between loops, state machine) · Domain model (equations, performance budget) · Hardware layer · Control algorithm · Test sequencer and profile file format · Results · Logging · UI · Configuration · Errors · Project structure · Coding standards · Build & deployment · Verification (acceptance tests) · Build order (milestones M0…) · Open items.

Phase order: **Phase 1 = rebuild everything v1 does on the new foundation; Phase 2 = extras.** Mahesh asked for this explicitly ("first we should make the whole system that we already have, later we will implement extra things").

What "professional / industrial" means here:
- **Loops:** separate loops (UI events · app logic/state machine · control · logger, plus TCP/UI link later). They talk through queues, notifiers and user events, never local variables.
- **Control loop:** no dialogs in it. Heavy calculations (such as the full curve) run only when the inputs change, never every tick.
- **State machine:** Disconnected → Idle → Running → Fault. The output goes OFF on fault, exit and communication loss.
- **Protection:**
  - Clamp every setpoint to the device limits.
  - Raise a communication fault after N failed transactions.
  - Set the device's own OVP/OCP as a hardware backup.
- **Hardware abstraction:** an abstract source with a real driver and a **simulated** child, so the UI and tests run without hardware. Mahesh may postpone the simulator; that's fine.
- **Settings:** an INI with a comment on every key (in ProgramData when installed, relative paths during development). Remember the last session values in a separate file.
- **Errors:** a custom error-code file (5000–5099 range) with readable text, copied to `user.lib\errors` during development.
- **Logging:** one CSV per test run, with a header row.
- **Build:** no Express VIs or XNodes. An installer that includes the Run-Time Engine and drivers of the same bitness. A clean-PC test. Acceptance tests should include pulling the cable while running.

## Stage 5: Prepare what can be written as text

Write the INI files, the error-code file, the test profile CSVs (with `#` comment headers), the folder tree and, where possible, the `.lvproj`. Then the user only builds what needs the LabVIEW editor.

## Stage 6: Milestone build guides (`0N_M<k>_Build_Guide.md`)

Each guide has:
- **Goal** in two lines, then an **Already prepared** table (file → purpose), then **You build** (counts of VIs and typedefs) and **Estimated time**.
- **Step 0: Before you start.** Version and bitness check, LabVIEW options, required palettes and packages.
- Numbered steps with exact VI, typedef and control names, data types, default values, **control or indicator** for every item, and connector pane positions.
- Test VIs at the end, and **Send back for review**: what to save and what to report.

While the user builds, coach them live with the `labview-step-coach` skill. Check the finished VIs with `labview-com-test`.

## Stage 7: UI/UX plan and mockup

- List what's wrong with the old front panel: misspellings, cryptic labels, Kelvin, empty charts, mixed controls, 3D frames.
- Propose a layout: an always-visible status bar with a big OUTPUT ON/OFF, side tabs (Live / Setup / Tests / Device / Logs), one large main graph, and a flat style in Silov blue with the real logo.
- Offer a clickable mockup as a private artifact. Build the structure in an early milestone and do the visual polish last.

## Keeping it on track

- Keep a `labview-blueprint.md` (or a `## Progress` section) with what is done, what is open and quirks learned. Handoffs and fresh sessions start from it.
- When asked for status, give the compact milestone table (Milestone | Done | Left), not a recap.
- Before restructuring a working VI, copy it to `backup/<date>_<what>/`.
