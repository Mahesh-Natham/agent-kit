---
name: cad-and-patent-drawings
description: Use when working with SolidWorks, STEP/IGES/SLDASM CAD files, generating patent drawing sheets, B&W HLR line art, exploded views, or mechanical CAD renders via SolidWorks MCP or Windows COM.
metadata:
  category: workflow
  triggers: solidworks mcp, patent drawings, step assembly, exploded view, hlr line art, cad renders, patent figures
---

# Mechanical CAD, SolidWorks & Patent Drawings Craft (Living Skill)

> **Purpose:** Turn 3D CAD assemblies (`.STEP`, `.SLDASM`, `.SLDPRT`) and patent specs into clean, watermark-free B&W patent line art, formal annotated patent drawing sheets, and color CAD renders on the **first attempt** without falling into SolidWorks COM/orientation traps.
> **Continuous Improvement:** Future mechanical/CAD/mechanism sessions merge new CAD workflows or visualization styles here.

---

## Step 1: Upfront Intake Questions (Ask Before Rendering)
1. **Target Deliverable:**
   - **Mode A — Patent Drawing Package** (Clean B&W HLR line art + Formal A4 Annotated Patent Sheets PDF + Color CAD reference renders)
   - **Mode B — Product / Brochure CAD Renders** (Shaded-with-Edges hero angles & exploded subassemblies)
2. **Coordinate Frame:** Confirm whether the STEP/CAD model uses **Z-up** (common in robotics/ROS CAD) or SolidWorks default **Y-up**.
3. **Reference Alignment:** Is there a patent specification (`.docx`, e.g., Indian Form 2) or older schematic PDF whose **reference numerals (`100`–`422`), figure list, and applicant/agent metadata** must match 1:1?

---

## Step 2: SolidWorks COM / MCP Execution Playbook
*Distilled from SolidWorks 2026 SP03.2 (`SldWorks.Application`) + STEP assembly rendering:*
1. **Check Local Tools First:** Prefer the mounted `solidworks` MCP tools when connected; when batch-rendering `.STEP` assemblies via Python `win32com.client`, inspect local templates (`C:\ProgramData\SOLIDWORKS`) first.
2. **Avoid the Virtual-STEP Blank-Render Trap:**
   - Reopening a saved `.SLDASM` without resolving virtual STEP sub-components produces blank white captures. Render directly from the active imported assembly session or resolve/save components cleanly first.
3. **Fix Z-Up vs. Y-Up Orientation (`Orientation3`):**
   - STEP robotics assemblies (`+X` forward, `+Z` up) appear rotated in SolidWorks' default `Y`-up viewport. Test and verify a packed `Orientation3` matrix on one view *before* running the full batch.
4. **Clean B&W Patent Line Art Without Watermarks:**
   - **Do NOT** export SolidWorks 2D Drawing sheets to PDF if SolidWorks is an Educational license (it stamps watermarks).
   - Instead, render directly from the 3D viewport on a **Plain White** scene using **Hidden-Lines-Removed (`DisplayMode = 2`)** at high resolution (`300 DPI`) for crisp patent line art, and **`DisplayMode = 5` (Shaded-with-Edges)** for matching color CAD renders.
5. **Process Hang & Cleanup Guard:**
   - Headless `SLDWORKS.exe` automation can stall during batch isolation/explosion. Check responsiveness (`Get-Process SLDWORKS`) and terminate hung instances cleanly between retries.

---

## Step 3: Patent Alignment & 3-Tier Output Standard
1. **Parse Spec Numerals & Flag Gaps:** Extract all reference numerals, component names, and applicant/patent-agent metadata from the specification `.docx` before annotating sheets. Flag mismatches against older schematic PDFs and note if *"Brief Description of the Drawings"* is missing from the `.docx`.
2. **Always Deliver 3 Organized Subfolders:**
   - `Patent_Line_Drawings_BW/` — Clean, **unannotated** 300 DPI B&W HLR PNGs (full views, alternate operational poses, isolated subassemblies, exploded views) ready for custom editing.
   - `Patent_Drawing_Sheets/` — Formal A4 annotated sheets (`Sheet_01...png`) + combined multi-page PDF matching the spec numerals.
   - `Reference_Color_CAD_Renders/` — Matching Shaded-with-Edges color PNGs for every view.
3. **Visual Inspection Gate:** Read/inspect rendered PNGs (or verify in parallel) to ensure zero blank/clipped frames and accurate callout leader placement before delivery.
