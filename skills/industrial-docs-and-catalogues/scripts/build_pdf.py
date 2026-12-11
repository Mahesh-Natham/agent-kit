"""Build an A4 manual PDF from HTML with Edge, then make it look finished.

  python build_pdf.py manual.html --title "PV Array Emulator · User Manual" [--forbid DPS5020 LabVIEW ...]

1. prints the HTML with Edge headless
2. finds the page of every <h1 class="chapter"> and writes the contents (<ol id="toc">), then prints again
3. stamps header (title | chapter) and footer (company | Page X of Y) on every page except the cover
4. checks: underfilled pages, headings stranded at a page bottom, missing images, unreferenced figures, forbidden words
5. writes <name>_pages.png (all pages side by side) for one visual look
Exit code 1 if a check fails.
"""
import argparse, html, os, re, subprocess, sys
import time
import pymupdf as fitz
from PIL import Image

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
COMPANY = "Silov Solutions Pvt. Ltd."
ADDRESS = "TBIU, 2nd Floor, Synergy Building, IIT Delhi, Hauz Khas, New Delhi 110016, India"
CONTACT = "silovsolutions.com  \u00b7  +91-85273-32502  \u00b7  silov.solutions@gmail.com"
RIGHTS = "\u00a9 Silov Solutions Pvt. Ltd. All rights reserved."

def faded(path, alpha=0.07):
    """PNG bytes of the logo at low opacity, for a page watermark."""
    import io
    im = Image.open(path).convert("RGBA"); a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue(), im.size

def edge_print(src, out):
    if os.path.exists(out): os.remove(out)
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={os.environ.get('TEMP', '.')}\\edgepdf",
                    f"--print-to-pdf={out}", "file:///" + os.path.abspath(src).replace("\\", "/")], check=True)
    for _ in range(120):  # Edge's launcher can return before the print finishes
        if os.path.exists(out) and os.path.getsize(out) > 0:
            time.sleep(1); return
        time.sleep(.5)
    sys.exit("Edge produced no PDF (close stray msedge --headless processes and retry)")

def chapters(htm):
    return [html.unescape(re.sub(r"<[^>]+>", " ", m)).split() for m in re.findall(r'<h1 class="chapter"[^>]*>(.*?)</h1>', htm, re.S)]

def chapter_pages(doc, chaps):
    """Page index where each chapter heading (text >= 17 pt) appears, in order."""
    norm = lambda t: "".join(t.split()).lower()
    out, start = [], 1
    for words in chaps:
        key = norm(" ".join(words))
        for i in range(start, doc.page_count):
            big = norm("".join(s["text"] for b in doc[i].get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if s["size"] >= 17))
            if big and (key in big or big in key):
                out.append(i); start = i + 1; break
        else:
            out.append(None)
    return out

def fill_toc(htm, chaps, pages):
    items = "".join(f'<li><span class="no">{html.escape(w[0])}</span><span class="t">{html.escape(" ".join(w[1:]))}</span><span class="pg">{"" if p is None else p+1}</span></li>'
                    for w, p in zip(chaps, pages))
    return re.sub(r'(<ol id="toc"[^>]*>).*?(</ol>)', lambda m: m.group(1) + items + m.group(2), htm, flags=re.S)

def stamp(doc, title, chaps, pages, back=False, wm=None):
    n = doc.page_count
    owner = {}
    cur = ""
    for i in range(n):
        if i in pages: cur = " ".join(chaps[pages.index(i)][1:])
        owner[i] = cur
    for i in range(1, n - 1 if back else n):
        pg = doc[i]; w, h = pg.rect.width, pg.rect.height; m = 48
        pg.insert_text((m, 36), title, fontsize=7.5, color=(0, .29, .67))
        if owner[i]:
            tw = fitz.get_text_length(owner[i], fontsize=7.5)
            pg.insert_text((w - m - tw, 36), owner[i], fontsize=7.5, color=(.46, .51, .58))
        pg.draw_line((m, 41), (w - m, 41), color=(.87, .89, .92), width=.5)
        if wm:  # faded logo centred on the page
            data, (iw, ih) = wm; ww = w * .62; wh = ww * ih / iw
            pg.insert_image(fitz.Rect((w - ww) / 2, (h - wh) / 2, (w + ww) / 2, (h + wh) / 2), stream=data, overlay=True)
        g = (.46, .51, .58); pg.draw_line((m, h - 42), (w - m, h - 42), color=(.87, .89, .92), width=.5)
        pg.insert_text((m, h - 31), COMPANY, fontsize=7.5, color=(0, .29, .67), fontname="hebo")
        pg.insert_text((m + fitz.get_text_length(COMPANY, "hebo", 7.5) + 6, h - 31), ADDRESS, fontsize=7, color=g)
        pg.insert_text((m, h - 21), CONTACT, fontsize=7, color=g)
        t = f"Page {i+1} of {n}"; tw = fitz.get_text_length(t, "hebo", 7.5)
        pg.insert_text((w - m - tw, h - 31), t, fontsize=7.5, color=(0, .29, .67), fontname="hebo")
        tw = fitz.get_text_length(RIGHTS, fontsize=6.5)
        pg.insert_text((w - m - tw, h - 21), RIGHTS, fontsize=6.5, color=g)

def checks(doc, htm, base, forbid, pages):
    bad = []
    last = doc.page_count - 1
    ends = {p - 1 for p in pages if p}  # page before a chapter start may be short
    for i in range(1, doc.page_count):
        pg = doc[i]; h = pg.rect.height
        boxes = [fitz.Rect(b[:4]) for b in pg.get_text("blocks")] + [fitz.Rect(r["bbox"]) for r in pg.get_image_info()]
        boxes = [r for r in boxes if 50 < r.y0 < h - 45]
        if not boxes: bad.append(f"page {i+1}: empty"); continue
        fill = (max(r.y1 for r in boxes) - 60) / (h - 115)
        if (fill < .35 and i not in ends and i != last) or fill < .15: bad.append(f"page {i+1}: only {fill:.0%} filled")
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                if l["spans"] and l["spans"][0]["size"] >= 11.5 and l["bbox"][1] > h * .85 and b["bbox"][3] > h - 70 - 0:
                    bad.append(f"page {i+1}: heading '{l['spans'][0]['text'][:30]}' at page bottom")
    for src in re.findall(r'<img[^>]+src="([^"]+)"', htm):
        if not src.startswith(("http", "data:")) and not os.path.exists(os.path.join(base, src)):
            bad.append(f"missing image {src}")
    text = "\n".join(p.get_text() for p in doc)
    for f in sorted(set(re.findall(r"Figure (\d+(?:[-.]\d+)?[a-z]?)", text))):
        if len(re.findall(rf"Figure {re.escape(f)}\b", text)) < 2: bad.append(f"Figure {f} never referenced in text")
    for wrd in forbid:
        k = len(re.findall(re.escape(wrd), text, re.I)) + len(re.findall(re.escape(wrd), re.sub(r"<[^>]+>", " ", htm), re.I))
        if k: bad.append(f"forbidden '{wrd}' found {k}x")
    return bad

def overview(pdf, out, cols=6):
    d = fitz.open(pdf)
    ims = [Image.frombytes("RGB", (p.width, p.height), p.samples) for p in (pg.get_pixmap(dpi=30) for pg in d)]
    w, h = ims[0].size; c = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)), "white")
    for i, im in enumerate(ims): c.paste(im, ((i % cols) * w, (i // cols) * h))
    c.save(out)

def main():
    a = argparse.ArgumentParser(); a.add_argument("html"); a.add_argument("--title", required=True)
    a.add_argument("--out"); a.add_argument("--forbid", nargs="*", default=[])
    a.add_argument("--watermark", help="logo image to place faded on every inner page")
    o = a.parse_args()
    src = os.path.abspath(o.html); base = os.path.dirname(src)
    out = os.path.abspath(o.out or os.path.splitext(src)[0] + ".pdf")
    tmp = os.path.splitext(src)[0] + "._build.html"; raw = out + ".raw.pdf"
    htm = open(src, encoding="utf-8").read(); chaps = chapters(htm)
    edge_print(src, raw)
    with fitz.open(raw) as d: pages = chapter_pages(d, chaps)
    htm2 = fill_toc(htm, chaps, pages)
    open(tmp, "w", encoding="utf-8").write(htm2); edge_print(tmp, raw)
    with fitz.open(raw) as d: pages2 = chapter_pages(d, chaps)
    if pages2 != pages:  # contents length changed the flow: one more pass
        htm2 = fill_toc(htm, chaps, pages2); open(tmp, "w", encoding="utf-8").write(htm2); edge_print(tmp, raw); pages = pages2
    doc = fitz.open(raw); stamp(doc, o.title, chaps, pages, back='class="backcover"' in htm, wm=faded(o.watermark) if o.watermark else None)
    bad = checks(doc, htm2, base, o.forbid, pages)
    doc.save(out, garbage=3, deflate=True); doc.close(); os.remove(raw); os.remove(tmp)
    ov = os.path.splitext(out)[0] + "_pages.png"; overview(out, ov)
    print(f"{out}  pages={fitz.open(out).page_count}  overview={ov}")
    print("missing chapter pages:", [" ".join(c) for c, p in zip(chaps, pages) if p is None] or "none")
    print("\n".join("FAIL " + b for b in bad) if bad else "ALL CHECKS PASSED")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
