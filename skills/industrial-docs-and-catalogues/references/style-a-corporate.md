# Style A: Silov corporate / system manual (.docx + PDF, or MkDocs)

Use for installation, O&M and system manuals of Silov hardware (testbeds, microgrids, chargers).

## Structure
1. Cover (no header/footer): real Silov logo, product name, document type, hero photo or render, company block at the bottom.
2. Front matter (roman page numbers): contents with real page numbers (live Word TOC field in .docx), list of figures/tables, safety conventions.
3. Body: numbered chapters, each on a new page; `Figure 3-2` style captions; PPE/LOTO and preventive maintenance schedules where hardware is involved; appendices and glossary.
4. Back cover: contact block.

## Document control (decided rule)
- **Customer copy:** no Doc ID, revision, sign-off table, "uncontrolled when printed" or version wording (Mahesh's global rule for customer documents).
- **Internal / certification copy only, when asked:** Doc ID `DOC-SS-<PRODUCT>-<NN>`, revision table, sign-offs (Design Engineer, Senior Electrical Safety Reviewer, Technical Director), footer `Doc ID · Rev | Section | Page X of Y`.

## Safety callouts (ANSI Z535.6 wording)
DANGER (red), WARNING (orange), CAUTION (amber), NOTICE (blue). Left-bordered box, signal word on its own line, then hazard, consequence, how to avoid.

## Assets
- Real Silov logo from silovsolutions.com or `gui/src/assets/silov_logo.png`-style project copies; never redraw it.
- Optional transparent watermark built from the real logo, body pages only.
- Body text justified in .docx; left-aligned in HTML/PDF (justified HTML gives rivers).
