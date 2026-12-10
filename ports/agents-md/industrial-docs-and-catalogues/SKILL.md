---
name: industrial-docs-and-catalogues
description: Use when creating, revising, or automating industrial O&M manuals, white-label OEM device manuals, Silov product manuals, technical datasheets, catalogues, brochures, master product Excel workbooks, or deep-tech feasibility blueprints (.docx, PDF, XLSX, Typst, MkDocs).
metadata:
  category: pattern
  triggers: industrial manual, oem manual, white-label manual, product catalogue, datasheet, brochure, master excel, technical blueprint, python-docx, typst pdf
---

# Industrial Documentation, Manuals & Catalogues Craft (Living Skill)

> **Purpose:** Deliver publication-grade manuals, datasheets, and catalogues on the **first attempt** by confirming branding/style upfront, preserving all prior revision depth, using real visual assets, and verifying rendered `.docx`/`.pdf` output.
> **Continuous Improvement:** Future sessions (catalogues, blueprints, datasheets) merge new layouts and formatting rules into this skill instead of creating separate doc skills.

---

## Step 1: Upfront Intake Questions (Ask Before Drafting)
Ask only what is not already clear from the prompt/files:
1. **Document Style / Mode:**
   - **Style A — Silov Corporate / System Manual** (Silov branding, IIT Delhi TBIU identity, `#004AAC` Deep Royal Blue / Steel & Safety)
   - **Style B — White-Label / OEM Device Manual** (zero company names, zero logos/watermarks, strictly scoped to one device)
   - **Style C — Product Catalogue & Datasheet Brochures** (overview spread + datasheet + brochure pages)
   - **Style D — Desktop App Visual Operating Manual** (HTML → print-ready A4 PDF + searchable Markdown, reproducing live GUI states/swatches)
   - **Style E — Deep-Tech Feasibility & Venture Blueprint** (exhaustive technical/BOM/TCO/EXIM report in `.docx` + `.pdf` + full Markdown)
2. **Source Inputs:** Point to `.md` specs, Excel/CSV product lists, Google Drive folders, CAD renders, software screenshots, or block diagrams?
3. **Deliverable Format:** Editable Word (`.docx`) with live TOC + PDF export, Typst/HTML-to-PDF, and/or MkDocs Material web portal?

---

## Step 2: Proven Styles & Formatting Rules

### Style A: Silov Corporate / System Manual (`.docx` + PDF / MkDocs)
- **Structure (Front → Body → Back):**
  1. **Cover Page (no header/footer):** Banner/AI-clean hero visual, official Silov logo, Doc ID (`DOC-SS-...`), revision, date, role sign-offs (*Design Engineer*, *Senior Electrical Safety Reviewer*, *Technical Director*), classification stamp.
  2. **Front Matter (`i, ii, iii…` Roman numerals):** Document Control (revision table, sign-off matrix, distribution), **real Word live TOC field** (not fake static text), List of Figures/Tables, Safety Conventions (`DANGER / WARNING / CAUTION / NOTICE` ANSI Z535.6 left-bordered callouts).
  3. **Body (`Page X of Y` + 3-part footer `Doc ID · Rev | Section | Page X of Y` + `"Uncontrolled when printed"`):** Numbered chapters, clean section page breaks, **justified (`JUSTIFY`) body paragraphs**, clear heading/title hierarchy, `Figure 1-1` captions, PPE/LOTO & Preventive Maintenance schedules, Appendices/Glossary.
- **Authentic Assets & Watermark:**
  - Always fetch/use the **real Silov website logo** (`https://www.silovsolutions.com`) in headers instead of plain text or generic SVGs.
  - Build a **transparent PNG watermark** from the real Silov logo + name for body pages when requested.
- **Screenshot Cropping & Port Ordering:**
  - When given a software GUI screenshot or hardware photo, **crop into zoomed sub-panels** to explain individual controls/ports clearly (e.g., exact port order on testbed).

### Style B: White-Label / OEM Device Manual
- **Strict Redaction:** Remove **all** occurrences of *Silov Solutions*, *IIT Delhi*, *TBIU*, personal names, logos, and background watermarks.
- Use generic terms (*"Equipment Integrator"*, *"OEM"*), neutral Doc IDs (`DOC-OEM-[DEVICE]-2026`), clean two-column text-only headers (`[Device] | User & Maintenance Manual` / `[Doc ID] | Rev 1.0`), and strictly filter out unrelated cross-subsystem content.

### Style C: Product Catalogue & Datasheet Brochures
- **Logical Sequence & Naming:** Order categories cleanly (e.g., *Emulators → DC Microgrid → Electronic Loads → IoT Systems*), and place **power rating in parentheses at the end** of product names (e.g., `Solar PV Emulator (1 kW)`). Match user-provided datasheet naming exactly.
- **Catalogue vs. Brochure Placement:** Shared elements (e.g., QR/contact/client strip) appear **once** in a unified Catalogue, whereas in standalone Brochures they appear on **every** product brochure.
- **Real Client Logos:** Fetch actual client/partner logos online for logo grids — remove generic headings like `"Key Clientele"` if clean logo-only presentation is requested.
- **Catalogue Visual Asset Pipeline & Master Excel:**
  - **AI Watermark Removal:** Audit product images for corner AI marks (e.g., 4-pointed Gemini stars) and clean them (OpenCV inpainting) before rendering PDFs.
  - **Studio Background Isolation (`rembg`):** Extract raw lab photos onto clean studio backdrops; generate/curate clean reference imagery for any missing products so **100% of products** have visuals.
  - **Pinned PDF Feedback Sync:** When Mahesh leaves pinned comments on PDF pages (e.g., `5-DOF not 3-DOF`, alignment fixes), update JSON, HTML, PDF, and Excel together.
  - **Master Portfolio Excel (`SILOV_Master_Product_Catalogue_2026.xlsx`):** Consolidate legacy + new products into Silov-branded multi-sheet workbooks (`#0A2247` Deep Navy, `#F5A623` Warm Gold: Executive Portfolio, Master Catalog, Parametric Technical Specs, etc.).

### Style D: Desktop App Visual Operating Manual (`OM-...`)
*Distilled from `PV_Emulator_Operating_Manual` (HTML + A4 PDF + `10_User_Operating_Manual.md`):*
- **Explain the Full Single-GUI User Experience:** Document startup/auto-launch, safety caps & watchdogs, every tab/page, CSV log schemas, INI settings, keyboard shortcuts, and error codes strictly from verified source files.
- **Live HTML/CSS UI Swatches:** Reproduce the application's actual visual attention language directly inside the HTML/PDF manual (glowing borders, pulsing Apply ring, frosted lock veil, blurred modal dialogs, toast popups, status dots) so operators recognize every cue immediately.
- **Internal OEM String Scrubbing Gate:** Even in Silov-branded operating manuals, scrub internal third-party PSU/OEM model strings (e.g., `DPS5020`, benchtop vendor names) and verify `0` matches across HTML, PDF, and Markdown outputs.

### Style E: Deep-Tech Technical Feasibility & Import-Substitution Blueprint
*Distilled from `Project Vantara-CNC`:*
- Parallelize market/EXIM/technical research, then deliver **both `.docx` and `.pdf` + complete Markdown** covering architecture, formulas, BOM tables, TCO modeling, regulatory/policy citations, and validation sprints without omitting technical depth.

---

## Step 3: Critical Process Guardrails & QA
1. **Visual-Diff Gate on Updated Diagrams:** When Mahesh uploads a modified block diagram/schematic for review, **analyze and list all changes + proposed doc updates FIRST, and wait for approval before editing the document.**
2. **Zero-Regression Revisions:** When producing `v2`/`v3`, strictly carry forward **all** detailed specs, text, and images from `v1` — never accidentally drop earlier detail when enhancing visuals.
3. **Clean Folder Segregation:** Keep `scripts/`, `assets/`, and `documents/` (`.docx`/`.pdf` outputs) in separate subfolders — never mix `.py` generators into final document folders.
4. **Post-Build Verification (Mandatory):** Re-open generated `.docx` (validate XML/Word compatibility so it never errors on open) and visually inspect rendered PDF pages for alignment, typography, heading contrast, and page breaks.
