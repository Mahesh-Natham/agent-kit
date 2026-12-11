# Style D: desktop application user manual (HTML → A4 PDF)

Use for software manuals (PV Emulator GUI and similar). Uses `templates/manual-template.html`, `scripts/annotate.py`, `scripts/build_pdf.py`.

## 1. Gather facts (no guessing)
Read the app's source, settings files, and any existing draft only as a fact source. Every limit, file name, column and message in the manual must match the running app. Write task-led: what the user wants to do, then the steps.

## 2. Capture screenshots properly
- One fixed window size for all shots (1600×900 client area is a good default); same theme; same demo data.
- Set up a realistic state before each shot: connected, setup applied, output running, a test with data. Empty screens look unfinished.
- Capture the app window only (not the desktop). Trim any automation border (computer-use draws ~5 px orange) and check the corners.
- Never show internal part numbers, OEM model strings or debug text in a shot; change the state or crop instead.
- Name files by page/state: `operate-running.png`, `profiles-test-running.png`.

## 3. Annotate, don't just paste
- Overview of each page: full screenshot with numbered callouts (circles 1..n) placed by `scripts/annotate.py`, followed by a key table `No. | Item | What it does`.
- Small controls (switches, status lights, toolbars): a zoomed crop (`annotate.py --crop`) next to the text that explains them.
- At most one full-page screenshot per page of the manual; size figures so text and figure share the page.

## 4. Structure (customer manual)
Cover · Contents (with page numbers) · Safety · About the product · Installation · First start · The window at a glance (annotated) · Quick start · One chapter per page/feature · Data and files · Troubleshooting (symptom → cause → remedy table) · Technical data · Contact.

## 5. Visual language
- Reproduce the app's own cues where they help recognition (green/amber/red status, the lock veil, the Apply highlight) as small inline swatches, using the app's real colours.
- Brand colour `#004AAC` for headings and table heads only; body text near-black; one accent.

## 6. Scrub gate
Before delivering, grep the HTML and the PDF text for: OEM model strings (e.g. `DPS5020`), `LabVIEW` where it isn't a required install, VI names, internal codes, "development", "planned", "TODO", "v2". Must be 0 matches except install requirements.
