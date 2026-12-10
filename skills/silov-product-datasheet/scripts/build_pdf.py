"""Check a Silov datasheet HTML for wording that must not ship, print it to an A4 PDF, and make a page preview.

usage: python build_pdf.py <datasheet.html> [--ban WORD ...] [--no-pdf]

- Flags internal/dev wording and part names (the default list plus --ban terms such as the real converter model).
- Prints to <same name>.pdf with headless Chrome or Edge (assets/ beside the HTML must be reachable).
- Writes <same name>_pages.png (all pages side by side) so you can look at the layout,
  and reports the page count. Needs pymupdf and Pillow for the preview.
"""
import io
import os
import re
import subprocess
import sys

DEFAULT_BAN = [
    "development", "in progress", "planned", "preliminary", "draft", "TBD", "TBC", "to be confirmed",
    "prototype", "v2.0", "v1.0", "Rev ", "DPS5020", "DPS50", "CH340", "COM3", "COM5", "Arduino",
    "lorem", "TODO", "FIXME",
]
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def lint(html, extra):
    text = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", html, flags=re.S | re.I)
    hits = []
    for term in DEFAULT_BAN + extra:
        for m in re.finditer(re.escape(term), text, flags=re.I):
            hits.append(f"  '{term}': ...{' '.join(text[max(0, m.start() - 40):m.end() + 40].split())}...")
    return hits


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    src = os.path.abspath(argv[1])
    extra = []
    if "--ban" in argv:
        i = argv.index("--ban") + 1
        while i < len(argv) and not argv[i].startswith("--"):
            extra.append(argv[i])
            i += 1
    html = open(src, encoding="utf-8").read()
    hits = lint(html, extra)
    print("wording check:", "clean" if not hits else f"{len(hits)} hit(s) - review each:")
    print("\n".join(hits))
    if "--no-pdf" in argv:
        return 0

    browser = next((b for b in BROWSERS if os.path.isfile(b)), None)
    if not browser:
        print("no Chrome or Edge found; cannot print the PDF")
        return 1
    # The artifact-style file has no <html>/<body>; wrap it so the browser lays it out like a page.
    tmp = os.path.join(os.path.dirname(src), "_print_tmp.html")
    if "<body" not in html.lower():
        html = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + html + "</body></html>")
    open(tmp, "w", encoding="utf-8").write(html)
    pdf = os.path.splitext(src)[0] + ".pdf"
    url = "file:///" + tmp.replace("\\", "/").replace(" ", "%20")
    try:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", url],
                       capture_output=True, timeout=120)
    finally:
        os.remove(tmp)
    if not os.path.isfile(pdf):
        print("PDF was not written")
        return 1
    print(f"pdf: {pdf} ({os.path.getsize(pdf) // 1024} KB)")

    try:
        import pymupdf
        from PIL import Image
    except ImportError:
        print("pymupdf/Pillow missing: open the PDF to check the pages")
        return 0
    doc = pymupdf.open(pdf)
    ims = [Image.open(io.BytesIO(p.get_pixmap(dpi=55).tobytes("png"))) for p in doc]
    sheet = Image.new("RGB", (sum(i.width for i in ims) + 10 * len(ims), max(i.height for i in ims)), "#888")
    x = 0
    for im in ims:
        sheet.paste(im, (x, 0))
        x += im.width + 10
    preview = os.path.splitext(src)[0] + "_pages.png"
    sheet.save(preview)
    print(f"pages: {len(doc)} | preview: {preview}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
