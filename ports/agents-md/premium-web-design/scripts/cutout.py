"""Remove backgrounds from product photos so they share one stage.

Usage: python3 -I cutout.py <in-dir> <out-dir> [model, default isnet-general-use]
Needs: python3 -m pip install "rembg[cpu]" pillow
Writes a transparent PNG per input image (png, jpg, jpeg, webp). Check every mask by eye.
"""
import sys, os

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    model = sys.argv[3] if len(sys.argv) > 3 else "isnet-general-use"
    from rembg import remove, new_session
    from PIL import Image
    os.makedirs(dst, exist_ok=True)
    session = new_session(model)
    for name in sorted(os.listdir(src)):
        stem, ext = os.path.splitext(name)
        if ext.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        im = Image.open(os.path.join(src, name)).convert("RGB")
        out = remove(im, session=session, post_process_mask=True)
        out.save(os.path.join(dst, stem + ".png"))
        print(stem, out.getbbox())

if __name__ == "__main__":
    main()
