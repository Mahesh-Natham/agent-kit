---
name: silov-product-datasheet
description: Makes an industrial, customer-ready product datasheet for a Silov Solutions product (PV emulator, power electronics, hydrogen, test rigs or any other Silov hardware or software). It has the real Silov logo, watermark and IIT Delhi company details, numbered spec sections, a min/typ/max electrical table, charts drawn from real data, a Modbus register map and an A4 PDF. Use it whenever Mahesh asks for a datasheet, spec sheet, product sheet, technical leaflet or "one-pager" for a product, or asks to make a product document "look professional / industrial", even when they don't say "datasheet". Also use it when turning a project's design docs into something a customer can read. Not for internal design specs, user manuals or website catalogues.
---

# Silov product datasheet

A Silov datasheet is what a customer reads to decide whether to buy, so it must read like a finished industrial product. It is not a project report.

Every rule below comes from Mahesh's corrections on the first PV Array Emulator datasheet. The approved result is in `assets/example_pv_emulator_datasheet.html`. Start from it: copy it, keep its CSS and structure, and replace the content.

## 1. Gather the facts before writing

- Read the project's design spec, config/INI files, code constants and any measurement notes.
- Use real numbers. Where the project has a model (such as a PV curve model), **compute** the chart data from it. Don't sketch curves by hand.
- Keep a short list of facts you could not find, such as the AC input range or a model code. Don't invent them: write the cell neutrally ("AC mains, single phase") and ask about the gaps at the end.

## 2. What must never appear

These make a product look unfinished or reveal the bill of materials:

- **Internal part names.** No converter, chip or module model numbers (DPS5020, CH340, Arduino …). Use generic names instead: "programmable DC power stage", "SMPS", "USB · Modbus RTU interface", "PC control software".
- **Development wording.** No "development", "in progress", "planned", "preliminary", "prototype" or "TBD". No development-status section at all.
- **Version numbers** of the software or product (v2.0, Rev B). The document has a doc number and an issue month, nothing else.
- **Bench details.** No COM port numbers, lab measurements labelled "measured today", or folder or file names.
- **Dev tools in the product description.** Runtime requirements a customer must install (such as the LabVIEW Run-Time Engine or NI-VISA) belong only in **System requirements**.

## 3. Branding and fixed details

- **Logo strip** at the top: `assets/silov_logo.png` (white background, so it stays readable in dark mode). Put the contact details on the right.
- **Watermark:** `assets/silov_watermark.png`, faint and repeating down the sheet (`.sheet::before` in the example).
- **Company details,** in the footer and the contact block:
  - Silov Solutions Pvt. Ltd.
  - Technology Business Incubation Unit (TBIU), 2nd Floor, Synergy Building, Indian Institute of Technology Delhi, Hauz Khas, New Delhi 110016, India
  - silovsolutions.com · +91-85273-32502 · silov.solutions@gmail.com
  - Other addresses on file: support@silovsolutions.com, tech@silovsolutions.com. Use one of these if Mahesh asks.
- **Footer line:** "Specifications subject to change without notice."
- **Doc number:** `DS-<product short code>-01`, plus "Issue <Mon YYYY>".
- **Model codes:** follow the existing scheme. `SM-SPV001-5020` is the 50 V / 20 A model and `SM-SPV002-10020` the 100 V / 20 A one: series, number, then volts and amps. For a new product family, ask Mahesh for the prefix rather than inventing one.
- More logo variants, if needed: `F:\SilovSolutions\HydrogenSystemSetup\Doc\Manuals\assets`.

## 4. Structure

Keep the look of the example:
- a dark title band with a yellow rule
- condensed uppercase section headings numbered 01, 02 …
- mono tabular numbers
- a two-column grid

Typical sections, adapted to the product:

1. **Key figures:** 4 tiles, such as the ratings, the maximum output, resolution and "Custom".
2. **Features** and **Applications**, plus a functional **block diagram** in inline SVG with generic blocks.
3. **Models and ratings** table, including a "custom / on request" row.
4. **Electrical characteristics:** Parameter, Symbol, Min, Typ, Max, Unit, Conditions.
5. **Typical characteristics:** charts from real data, with a caption under each figure stating the conditions.
6. The technical sections for this product, such as the model, control, protection, communication, test profiles and logging.
7. **Modbus register map** (or the product's protocol table): address, register, access, scale. Add this note: *"The register map may change between hardware and firmware revisions; contact Silov Solutions for the map that matches your unit."*
8. **System requirements**, if there is PC software.
9. **Footer** with the address.

Fill empty columns with useful content. A half-empty column looks unfinished; Mahesh pointed this out and wanted the register map placed there.

## 5. Output

1. Write `docs/<Product>_Datasheet.html` in the product's project, with an `assets/` folder beside it holding the logo and watermark. Keep the example's print CSS: `@page A4`, `zoom:.76`, a forced two-column grid in print, `break-inside:avoid` on tables and figures, and a `.pb` class to start a section on a new page.
2. Publish it as a private artifact (with the assets) so Mahesh can view it in the browser.
3. Run `python scripts/build_pdf.py <html> --ban <real part names of this product>`. The script:
   - prints any banned wording it finds. Fix every hit that is real; a hit inside a genuine word, such as "planned maintenance", can stay.
   - prints the PDF with headless Chrome or Edge
   - writes a `_pages.png` preview and reports the page count
4. Look at the preview yourself:
   - Aim for 2–3 pages.
   - No table or figure split across pages. If the layout collapses to one column (many pages), the print grid rule is missing.
   - Move a section to a new page with class `pb` if it splits.
5. Send the PDF with SendUserFile. Then report in a few lines:
   - what is on each page
   - which facts are still missing, as **one question** at the end
