---
name: industrial-docs-and-catalogues
description: Makes publication-grade Silov documents - user/operating manuals for hardware and desktop apps, O&M and system manuals, white-label OEM manuals, catalogues and brochures, master product workbooks, and deep-tech feasibility blueprints - as A4 PDF, .docx, XLSX or MkDocs. Use whenever Mahesh asks for a manual, user guide, operating instructions, catalogue, brochure, product book or blueprint, or says a document "is not professional", even if he doesn't name a format. For a single-product datasheet use silov-product-datasheet.
---

# Industrial documents, manuals and catalogues

Goal: a document a customer would take for the output of a mature industrial company, on the first delivery. The difference from an amateur document is almost always the same few things: a real page system (running header/footer, page X of Y, contents with page numbers), annotated figures instead of pasted screenshots, task-led writing, and a final page-by-page check.

## 1. Pick the style, then read its file
| Style | For | Read |
|---|---|---|
| A | Silov hardware/system/O&M manual | `references/style-a-corporate.md` |
| B | White-label OEM device manual | `references/style-b-oem.md` |
| C | Catalogue, brochures, master workbook | `references/style-c-catalogue.md` |
| D | Desktop application user manual | `references/style-d-app-manual.md` |
| E | Feasibility / import-substitution blueprint | `references/style-e-blueprint.md` |

Choose from the request and files; ask only if the style, audience (customer vs internal) or format is truly unclear. Default format: HTML → A4 PDF with the template below; add .docx only when asked.

## 2. Build on the template, never a blank page
- `templates/manual-template.html` + `templates/manual.css`: cover, contents, running header with logo and title, footer `Page X of Y`, chapter breaks, figure/table/callout/step styles, safety callouts. Copy both next to the document, replace the placeholders.
- `scripts/annotate.py`: numbered callouts on screenshots and zoomed crops.
- `scripts/build_pdf.py`: prints with Edge, fills the contents page numbers, re-prints, and runs the checks in section 4.

## 3. Writing rules
- Task-led: headings say what the reader does ("Run a test profile"), steps are numbered, one action per step, the expected result in the step.
- Every figure is referenced in the text and has a caption; every table has a header row.
- Plain words, short sentences; units with a space (`49.0 V`); one term per thing throughout.
- Customer documents: no internal part numbers, OEM model strings, "development/planned/version" wording; real Silov logo and company block (Silov Solutions Pvt. Ltd., TBIU, 2nd Floor, Synergy Building, IIT Delhi, Hauz Khas, New Delhi 110016 · silovsolutions.com · +91-85273-32502 · silov.solutions@gmail.com).

## 4. Done means checked (build_pdf.py reports these)
1. No page under 35 % filled except cover, chapter ends and back cover; no heading in the last 15 % of a page.
2. Contents page numbers match the real pages.
3. Every `<img>` loads; every figure number is referenced in the text.
4. Scrub list returns 0 matches (pass `--forbid` words).
5. Then look: render the page overview PNG the script writes and inspect it once; fix anything misaligned.

## 5. Revisions
- Carry forward every spec, table and figure from the previous version unless Mahesh drops it.
- If Mahesh sends a changed diagram, list the changes and the doc edits first and wait for his OK.
- Keep generators in `scripts/`, images in `assets/` or `img/`, outputs in the document folder.
