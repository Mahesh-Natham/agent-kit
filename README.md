# agent-kit

My AI agents, skills, plugins, scheduled routines and memory in one place. Give this repository to Claude Code, Antigravity, Codex / ChatGPT or another agent, and it can rebuild the same setup in a new account.

**Keep this repository private.** It contains personal details and supervisor contacts.

## Contents

- **prompt-forge plugin** (`plugins/own/prompt-forge/`): `refine` (turns a vague ask into a clear build prompt with a cheaper helper model), `mine-skills` (finds repeated work in past chats and proposes skills), the `prompt-refiner` helper agent, and the `refine-avatar` mod (a row above the prompt while the helper works). Install: `claude plugin marketplace add <path>/plugins/own/prompt-forge`, then `claude plugin install refine-avatar@prompt-forge-local --scope user`; copy `skills/*` to `~/.claude/skills/` and `agents/*` to `~/.claude/agents/`.
- **Skills** (`skills/`)
  - `phd-copilot`: PhD assistant with deadlines, meetings, papers and the tech radar.
  - `self-evolve`: evidence-gated learning loop for coding projects.
  - `auto-effort`: switches the session's effort to low for basic edits and back to high for planning or hard bugs (on by a rule in the global CLAUDE.md).
  - `labview-com-test`: tests and debugs LabVIEW VIs from Python over COM, without screenshots.
  - `labview-step-coach`: coaches a hands-on LabVIEW VI build step by step, checking each saved step over COM.
  - `legacy-app-rebuild`: plans an industrial rebuild of an old instrument-control app (especially LabVIEW).
  - `silov-product-datasheet`: customer-ready Silov product datasheets with the real logo and company details.
  - `silov-web-and-ui`: Silov web consoles, ECharts telemetry, SpecFrame studios, PySide6 light GUIs (`.exe`), and interactive explorers.
  - `embedded-hardware-and-iot`: Offline-first ESP32 WebSocket/UDP bridges, LabVIEW config-driven hardware, STM32 Live Expressions, and Simulink/Simscape twins.
  - `industrial-docs-and-catalogues`: Silov/OEM manuals, catalogues/brochures, Master Excel workbooks, operating manuals, and deep-tech blueprints.
  - `second-brain-and-workspace-ops`: `Silov_Brain` multi-workspace sync/graph UI, `agent-kit` sync, and Notion time-blocked checklists.
  - `cad-and-patent-drawings`: SolidWorks COM/MCP rendering, Z-up alignment, watermark-free B&W HLR patent art, and 3-tier Form 2 drawing packages.
  - `academic-papers-and-submissions`: IEEE journal-first manuscripts, course projects, and in-place formatted `.docx` submissions.
  - `expressive-audio-and-storytelling`: Free local multi-character audio drama and expressive storytelling TTS pipelines.
- **Routines** (`routines/`), all run in the cloud:
  - daily deadline scan to calendar reminders, 09:00 IST;
  - Sunday weekly review email, 09:00 IST;
  - tech-radar news brief, 08:00 and 19:00 IST.
- **My own plugins** (`plugins/own/`, listed in `.claude-plugin/marketplace.json`):
  - `context-handoff`: watches context size, offers a one-click handoff to a fresh chat, and learns from each handoff.
    Install: `/plugin marketplace add Mahesh-Natham/agent-kit`, then `/plugin install context-handoff@agent-kit`.
- **Plugins** (`plugins/`): ponytail, taste-skill, skins, reflect-mod, the token-saving mods and others. Local-only marketplaces are copied into `plugins/vendor/`.
- **Memory** (`memory/`): who I am, my projects and how I like to work.
- **Ports** (`ports/agents-md/`): versions for tools that use `AGENTS.md` (Antigravity).

## Use on a new machine or account

Tell the agent:

> Read AGENTS.md in this repository and set everything up for me. Ask before overwriting anything.

To do it by hand in Claude Code on Windows, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

Then connect Gmail, Google Calendar and Google Sheets in the new account, and ask Claude to recreate the routines from `routines/`.

## Keep it up to date

After adding a skill, plugin or routine on this machine:
1. Run `powershell -ExecutionPolicy Bypass -File scripts\sync.ps1`. It refreshes skills, plugins and memory, and runs a secret check.
2. Ask Claude to "export my routines into agent-kit/routines".
3. Commit and push.
