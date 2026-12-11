# Style C: product catalogue, datasheets, brochures

For a single-product datasheet use the `silov-product-datasheet` skill instead.

- Category order: Emulators → DC Microgrid → Electronic Loads → IoT Systems (adjust only if Mahesh says).
- Product names end with the power rating in parentheses: `Solar PV Emulator (1 kW)`. Match names in Mahesh's datasheets exactly.
- Shared elements (QR, contact, client strip) appear once in a catalogue, on every page in standalone brochures.
- Client logo grids use real logos; drop headings like "Key Clientele" if a clean logo strip is wanted.
- Images: every product needs one. Remove AI corner marks (e.g. Gemini star) with OpenCV inpainting; isolate lab photos onto clean backdrops with `rembg`.
- Pinned PDF comments from Mahesh: apply to JSON, HTML, PDF and Excel together.
- Master workbook `SILOV_Master_Product_Catalogue_2026.xlsx`: multi-sheet (Executive Portfolio, Master Catalog, Parametric Technical Specs), `#0A2247` navy, `#F5A623` gold.
