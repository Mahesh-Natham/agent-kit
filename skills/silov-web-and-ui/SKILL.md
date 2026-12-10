---
name: silov-web-and-ui
description: Use when building, redesigning, or styling any Silov Solutions web UI, hardware telemetry console, Python PySide6 desktop GUI, interactive mechanism explorer, browser knowledge interface, or PyInstaller Windows .exe package.
metadata:
  category: pattern
  triggers: silov website, telemetry dashboard, evse console, echarts, hardware web ui, knowledge graph ui, pyside6 gui, build exe, redesign ui
---

# Silov Web & UI Craft (Living Skill)

> **Purpose:** Deliver final-level UI on the **first attempt** by asking targeted intake questions upfront, applying proven styles built from real past iterations, and verifying live in the browser/simulator.
> **Continuous Improvement:** Never create a separate UI skill for a new project. When a session produces a new visual style, chart type, or UI fix, add it here as a new **Style** or **Guardrail**.

---

## Step 1: Upfront Intake Questions (Ask Before Coding)
Before writing HTML/CSS/JS, use `ask_question` (or ask concisely) for only what isn't already specified in the prompt/workspace:
1. **Visual Style / Vibe:** Which style fits best?
   - **Style A — Light Industrial Telemetry & Control Console** *(default for hardware/EVSE/BMS/emulators)*
   - **Style B — Interactive Knowledge Graph & Q&A Explorer** *(for wikis, brains, code/doc exploration)*
   - **Style C — Interactive Visual Document / Canvas Studio** *(browser-based WYSIWYG layout editor like SpecFrame)*
   - **Style D — Desktop PySide6 / Qt Hardware Console (Light Theme + `.exe`)** *(USB HID / COM port instrument GUIs)*
   - **Style E — Interactive Mechanism / Anatomy Explorer** *(single-file HTML kinetic/diagram visualizer)*
   - *(New styles added from future sessions go here)*
2. **Hardware / Domain Specs:** Confirm exact system identity before labeling (e.g., `1-PHASE AC CHARGER` vs 3-phase, device IDs, exact telemetry fields).
3. **Hosting & Launch Mode:** Local one-click Desktop app (`.bat` + Desktop `.lnk`), separate Node/Python server (`localhost:<port>`), or embedded/static.
4. **Logo & Branding:** Should we pull the official Silov logo from `https://www.silovsolutions.com` (or use an existing local `logo.png`)?

---

## Step 2: Proven Styles & Exact Execution Blueprints

### Style A: Light Industrial Hardware Telemetry & Control Console
*Distilled from `EV_Charger_Web` (how we went from generic dark "AI slop" -> cramped single-chart -> crisp light-mode Silov console):*
- **Canvas & Palette:** Light, airy canvas (`#f5f7fa`), pure-white elevated cards (`#ffffff`), subtle borders (`#e2e8f0`), generous padding (`28px 32px`), fonts `Plus Jakarta Sans` + `JetBrains Mono`.
  - Brand accents: Silov Navy (`#0f2942`), Emerald (`#059669` / `#ecfdf5`), Azure (`#0284c7` / `#f0f9ff`), Amber (`#d97706`), Red (`#dc2626`).
  - **Never** produce dark neon/cyberpunk "AI slop" or cramped single-card layouts unless explicitly requested.
- **Official Logo & Anti-Overlap Guard:**
  - Always use the real company logo (`https://www.silovsolutions.com/apple-icon-180x180.png` → `public/logo.png`) rather than an invented SVG placeholder.
  - Give `.brand-logo-wrap` and `.brand-logo-img` explicit `44px × 44px` (`object-fit: contain; flex-shrink: 0`) plus a `.brand-divider` so adjacent title/subtitle text never overlaps or hovers over the logo.
- **Multi-Graph Telemetry (Apache ECharts, NOT basic Chart.js):**
  - Use **Apache ECharts (`echarts@5`)** with **light-colored dashed grid lines** (`#e2e8f0` horizontal, `#f1f5f9` vertical).
  - Even when the device exposes only a few metrics (e.g., Voltage, Current, Frequency, Energy), render **both**:
    1. A **Combined Live Telemetry Chart** (all key series together), **and**
    2. **Separate Individual Charts** per parameter for clean inspection.
- **System Log + Controls:** Include a live timestamped **Session & System Log** panel recording connections, relay toggles, and state transitions alongside clean control cards.
- **Tactile Visual Attention Language (Zero Silent Buttons):**
  - Use clear semantic glows & states: active `#004AAC` blue control focus/pulsing Apply halo, `#f59e0b` amber warning glow, `#dc2626` red fault double glow, `#86c59d` green healthy state, frosted grayscale **Lock Veil** on locked panels, **click-to-shake** feedback on blocked actions (never leave a disabled button silently dead), blurred-backdrop safety confirmations for destructive/output-energizing actions, and a non-blocking bottom-right toast stack.

### Style B: Single-Command Interactive Knowledge Graph & Q&A UI
*Distilled from `Silov_Brain` (how we went from CLI/Obsidian-only -> single-command browser visualizer + chat):*
- **One-Command Launch:** Expose a single CLI/script entry point (e.g., `--port 8765 --open`) serving `http://127.0.0.1:<port>`.
- **Split Workspace Layout:**
  - **Interactive Graph / Explorer:** Pan, zoom, drag nodes, keyword filter, click any node to inspect full Markdown + `[[wikilinks]]` / source citations.
  - **Ask / Q&A Interface:** Natural-language question input panel backed by local search/index API (`/api/graph`, `/api/ask`) returning cited answers.

### Style C: Interactive Visual Document / Canvas Studio (`SpecFrame` Style)
*Distilled from how Mahesh wanted live browser editing instead of slow text-only PDF feedback:*
- **High-Craft, Compact, Zero-Slop UI:** Crisp minimal toolbar with all core tools immediately visible (never hide primary editing actions behind nested "Insert" menus). Prefer fast, lightweight stacks (e.g., Rust + clean web UI).
- **100% Editable Surface (Zero Locked Blocks):** Every visible element — body text, table titles/top bars, headers, footers, badges, cards — must be directly editable.
- **Full Spatial & Media Controls:**
  - Add, swap, **and remove** images inside boxes cleanly.
  - Font, color, text size, border, rounded corners, and shape controls.
  - Drag + **arrow-key nudging**, **Ctrl+C / Ctrl+X / Ctrl+V**, **Group / Ungroup**, **Grid + reliable Snap-to-Grid**, plus **Collage** & multi-template presets.
- **Security Default:** Local servers that read/write workspace files or assets must bind to `127.0.0.1` (not `0.0.0.0` unauthenticated) and validate paths.

### Style D: Desktop PySide6 / Qt Hardware Console (Light Theme + `.exe`)
*Distilled from `DC Electronic Load Console` (rough v1 -> dark-theme rejection -> light-mode PySide6 + PyInstaller `.exe` + white-labeling):*
- **Preserve Original Before Redesigning:** Always archive the original working folder (e.g., `*-v1-original/`) before refactoring UI modules.
- **Light, Lightweight, Zero-Overflow Qt Styling:** Never default to dark glass/neon when Mahesh asks for *"lightweight, user-friendly, interactive"* — use clean light cards, bounded card heights, and **visually inspect captured window screenshots** for border overflows, text collisions, and 1080p fit.
- **Full Connection Menu & OEM De-Branding:**
  - Include a proper top **Connection** menu bar (`Connection Settings...`, `Connect via USB HID (Auto-Detect)`, dynamic `Connect via COM Port` enumeration).
  - When asked to strip third-party brand names (e.g., `aTorch`), scrub them from **UI labels, About boxes, help HTML, warning dialogs, AND HID device-detection strings** (use generic `"electronic load"`).
  - When removing UI sections (e.g., bottom *Test Automation*), keep signal/panel objects initialized in memory if needed so runtime slots never break.
- **Interactive Desktop Launch & `.exe` Packaging:**
  - If running a Python GUI from a background terminal isn't visible on Mahesh's screen, launch inside the active Windows desktop session (`WinSta0\Default` / scheduled task or `.bat`) and confirm if a standalone **PyInstaller `.exe`** (bundling Python, PySide6/PyQtGraph, `hidapi`/`pyserial`, icons & assets) is desired.

### Style E: Interactive Mechanism / System Anatomy Explorer
*Distilled from `Adjustable Laptop Table Mechanism Design`:*
- When asked to explain an internal mechanical system interactively, build a self-contained HTML explorer (`index.html`) with live **drag sliders**, **lock/release toggles**, and **animated vector cross-sections** alongside a concise comparison of mechanism variants.

---

## Step 3: Verification & Delivery (Do Not Skip)
1. **Live Simulation Smoke Test:** For hardware consoles, run a short Node/Python WebSocket simulator streaming realistic state transitions (`STATE_B` → `STATE_C`) to verify KPIs, combined + individual charts, and live event logs actually update. For web APIs, verify `/api/graph` and `/api/ask` return `200 OK`.
2. **One-Click Desktop Launcher (for local Windows tools):** Create a `.bat` launcher (starts server minimized, waits 2s, opens `http://localhost:<port>`) and a Desktop `.lnk` shortcut via `WScript.Shell` when requested for daily operator use.
3. **Portability Notes:** If copying to another laptop, explicitly note to skip `node_modules/` / `.venv/` and run `npm install` / `pip install`.
