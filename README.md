# agent-kit

My AI agents, skills, plugins, scheduled routines and memory in one place. Give this repository to Claude Code, Antigravity, Codex / ChatGPT or another agent, and it can rebuild the same setup in a new account.

**Keep this repository private.** It contains personal details and supervisor contacts.

## Contents

- **Skills** (`skills/`)
  - `phd-copilot`: PhD assistant with deadlines, meetings, papers and the tech radar.
  - `self-evolve`: evidence-gated learning loop for coding projects.
  - `silov-web-and-ui`: Silov web consoles, ECharts telemetry, SpecFrame studios, PySide6 light GUIs (`.exe`), and interactive explorers.
  - `premium-web-design`: premium company, product and portfolio websites built from a design system, with scroll and 3D interaction, product films from photos, and a phone/tablet/desktop screenshot check before every review.
  - `embedded-hardware-and-iot`: Offline-first ESP32 WebSocket/UDP bridges, LabVIEW config-driven hardware, STM32 Live Expressions, and Simulink/Simscape twins.
  - `industrial-docs-and-catalogues`: Silov/OEM manuals, catalogues/brochures, Master Excel workbooks, operating manuals, and deep-tech blueprints.
  - `second-brain-and-workspace-ops`: `Silov_Brain` multi-workspace sync/graph UI, `agent-kit` sync, and Notion time-blocked checklists.
  - `cad-and-patent-drawings`: SolidWorks COM/MCP rendering, Z-up alignment, watermark-free B&W HLR patent art, and 3-tier Form 2 drawing packages.
  - `academic-papers-and-submissions`: IEEE journal-first manuscripts, course projects, and in-place formatted `.docx` submissions.
  - `expressive-audio-and-storytelling`: Free local multi-character audio drama and expressive storytelling TTS pipelines.
  - `silov-product-datasheet`: customer-ready Silov product datasheets.
  - `vidsmith-frame`: my video-editing workflow and fixes.
  - LabVIEW: `labview-com-test`, `labview-step-coach`, `legacy-app-rebuild`.
  - Workflow: `auto-effort`, `refine`, `mine-skills`.
- **Third-party skills** (`third-party/skills.json`): skills made by others (the HeyGen HyperFrames video skills). Only their source and version are stored; the installer downloads them.
- **Routines** (`routines/`), all run in the cloud:
  - daily deadline scan to calendar reminders, 09:00 IST;
  - Sunday weekly review email, 09:00 IST;
  - tech-radar news brief, 08:00 and 19:00 IST.
- **My own plugins** (`plugins/own/`, listed in `.claude-plugin/marketplace.json`):
  - `context-handoff`: watches context size, offers a one-click handoff to a fresh chat, and learns from each handoff.
    Install: `/plugin marketplace add Mahesh-Natham/agent-kit`, then `/plugin install context-handoff@agent-kit`.
  - `prompt-forge`: `/refine` turns vague requests into researched build prompts with a cheaper helper model; `/mine-skills` proposes new skills from past chats.
  - `social-media-manager`: content calendar and per-platform drafts, published only after approval.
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
