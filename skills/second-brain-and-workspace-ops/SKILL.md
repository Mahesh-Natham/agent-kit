---
name: second-brain-and-workspace-ops
description: Use when building, updating, querying, or syncing Mahesh's company Second Brain (Silov_Brain), harvesting knowledge across Antigravity/Claude/Codex/Google Drive, syncing skills/plugins via Mahesh-Natham/agent-kit, or managing Mahesh's Notion To-Do lists and time-blocked schedules.
metadata:
  category: workflow
  triggers: second brain, silov_brain, knowledge base, sync ai workspaces, agent-kit, youtube plugins, handover wiki, notion todo, reminder checklist
---

# Second Brain, Cross-Workspace Memory & Portable Setup (Living Skill)

> **Purpose:** Capture how Mahesh organizes persistent company knowledge (`Silov_Brain`) and portable AI setups (`agent-kit`), ensuring comprehensive source sweeps, zero data leaks, single-command visual/Q&A usability, and continuous multi-workspace updates.
> **Continuous Improvement:** Update this skill whenever new sync adapters, eval checks, or workspace conventions emerge.

---

## Step 1: Upfront Intake Questions (Ask Before Building/Syncing)
1. **Target Scope:** Company/Project Knowledge Brain (e.g., `Silov_Brain`), Personal Portable Setup (`Mahesh-Natham/agent-kit`), **or** Personal Notion / Calendar To-Do Planning?
2. **Source Sweep Breadth:** Which sources should be mined?
   - Antigravity sessions (`~/.gemini/antigravity/brain/*/transcript.jsonl` + artifacts)
   - Claude Code (`~/.claude/projects/`), Codex (`~/.codex/session_index.jsonl`)
   - Local project drives (`f:\SilovSolutions\`) & Google Drive (`G:\My Drive\01_SILOV\`, `00_AGENT_CORE\`)
   - External GitHub/YouTube references?
3. **Human Interaction Interface:** Markdown/Obsidian vault only, CLI/MCP tools, **or** single-command Browser Knowledge Graph + Q&A Web UI?

---

## Step 2: Mode A — Hybrid Company Second Brain Blueprint (`Silov_Brain`)
*Distilled from how `Silov_Brain` evolved from scattered workspaces into a handover-ready system:*
1. **Sweep Everything — Miss Nothing:**
   - Inspect local project folders, Google Drive (`01_SILOV`, `00_AGENT_CORE`), Antigravity transcripts/artifacts, Claude Code `.jsonl` logs, Codex indexes, and key PDFs/master data scripts (`silov_master_data.py`).
2. **Hybrid Zero-Bloat Architecture:**
   - **Karpathy LLM Wiki + Obsidian Markdown (`wiki/`):** One page per real-world entity (products, clients, tenders, engineering, decisions, SOPs), YAML frontmatter, `[[wikilinks]]`, `INDEX.md`, and `log.md`.
   - **Provenance & Temporal Truth Rules:**
     - Cite facts with `^src:<id>` pointing to original files/chats.
     - **Never delete changed facts** — strike them through with `(until <date>)` and append the updated fact so history stays intact.
     - Mark unverified leads `status: draft`.
   - **Multi-AI Entrypoints:** Keep `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, and `.mcp.json` at the repo root so Antigravity, Claude Code, and Codex all follow the exact same Search → Read → Log Decision loop.
   - **Local Query + Continuous Sync + Quality Gates:**
     - SQLite FTS5 search + graph traversal + MCP server + `sync` script pulling new workspace sessions.
     - Quality gates: `lint` (0 broken links/errors), `eval` (meets `min_score` without lowering thresholds), and `pytest`.
3. **Single-Command Browser Visualizer & Q&A UI:**
   - Mahesh prefers a **one-line command** (e.g., `--port 8765 --open`) launching a local web address (`http://127.0.0.1:8765`) with:
     - Interactive pan/zoom Knowledge Graph + node Markdown inspector, AND
     - Natural-language **Ask Brain Q&A** panel.
4. **Privacy, Auth & GitHub Guardrails (Non-Negotiable):**
   - **Always create/keep company brain repos PRIVATE** (`gh repo create ... --private`). Never push Silov content or personal docs publicly.
   - Never commit `.raw/`, `imports/`, credentials, or personal files.
   - Local MCP/web servers that mutate workspace files must bind to `127.0.0.1` (or require explicit auth if exposed) and enforce path-traversal checks.
   - If `git push` fails/hangs waiting for credentials on Windows, run `gh auth setup-git` first so Git uses `gh` keyring credentials.
   - When executing large multi-part builds fast, parallelize cleanly (`/swarm` or parallel subagents) without sacrificing verification.

---

## Step 3: Mode B — Portable `agent-kit` & Video/Plugin Sync
*Distilled from `Mahesh-Natham/agent-kit` setup workflows:*
1. When given a YouTube link with instructions (e.g., tools/plugins to install), extract exact plugin/tool names from page metadata/search. *(If given a bare YouTube URL with no instructions, ask concisely whether Mahesh wants a summary, transcript/key takeaways, or plugin extraction to `agent-kit`.)*
2. Check Antigravity Marketplace (`search_marketplace`) and surface `<plugin-card catalog-id="<id>"></plugin-card>` for available plugins; search GitHub for missing ones and distinguish Antigravity-compatible plugins from external editor extensions.
3. Sync to private repo `Mahesh-Natham/agent-kit` following its `AGENTS.md` layout (`skills/`, `ports/agents-md/`, `plugins/plugins.json`, `memory/`), commit, and push.
4. Note that Mahesh's local Antigravity custom skills live in `C:\Users\Mahesh\.gemini\config\skills\` (with `agent-kit` as the cross-laptop backup), and in unfamiliar multi-file workspaces, consider running `graphify` and checking mounted skills before diving into edits.

---

## Step 4: Mode C — Notion Checklists & Time-Blocked Scheduling
*Distilled from Mahesh's Notion `To Do List` workflow (`Asia/Kolkata` / IST):*
1. **Upfront Clarifications:**
   - Ask whether existing items on the target page/database should be cleared (list them explicitly and **wait for confirmation before trashing anything**).
   - Ask alert preference: **Notion native `@date`/`time` tags** vs. **Google Calendar / Notion Calendar events** (push alerts on phone & PC) vs. **both**.
2. **Checklist & Time-Blocking Structure:**
   - Target Mahesh's `To Do List` page (`Mahesh Natham’s Space`) unless another page is specified, always using **`Asia/Kolkata` (IST)**.
   - Expand recurring micro-habits (e.g., *"Drink water every 2 hours"*) into **timed sub-checkboxes** (`08:00`, `10:00`, `12:00`, `14:00`, `16:00`, `18:00`, `20:00`) instead of a single checkbox.
   - Sequence tasks realistically across the day (urgent engineering/calls/admin in morning slots, deep research/personal tasks in evening slots) with native Notion `<date>` tags.
3. **Notification Honesty Guardrail:**
   - Notion's MCP `<date>` tag sets `start`, `start-time`, and `time-zone` but cannot toggle Notion's `Remind` bell flag automatically. Always state this upfront and provide exact 1-click steps (or offer `gcalendar` / Notion Calendar events if automatic push notifications are desired).
