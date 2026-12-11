"""Extract readable info from LabVIEW .vi files (RSRC format).
Parses the resource block table, decompresses zlib blocks, and dumps strings.

usage: python -I vi_extract.py <out_dir> <file.vi> [more.vi ...]
Writes one <name>.txt per VI: LabVIEW version (vers), block list, control/indicator labels,
subVI and typedef names (LIvi/LIfp/LIbd), text constants and Formula Node code. It cannot recover wiring."""
import struct, zlib, re, sys, os, json

def parse_rsrc(data):
    if data[:4] != b"RSRC":
        return None
    info_off, info_size, data_off, data_size = struct.unpack(">IIII", data[16:32])
    p = info_off + 32  # skip duplicated header
    _, _, _, list_off, list_size = struct.unpack(">IIIII", data[p:p+20])
    p2 = info_off + list_off
    names_off = p2 + list_size
    nblocks = struct.unpack(">I", data[p2:p2+4])[0] + 1
    blocks = []
    q = p2 + 4
    for _ in range(nblocks):
        ident, count, off = struct.unpack(">4sII", data[q:q+12])
        q += 12
        blocks.append((ident.decode("latin1"), count + 1, off))
    result = []
    for ident, count, off in blocks:
        r = p2 + off
        for i in range(count):
            sid, name_off, _, doff, _ = struct.unpack(">iIIII", data[r:r+20])
            r += 20
            name = ""
            dpos = data_off + doff
            size = struct.unpack(">I", data[dpos:dpos+4])[0]
            payload = data[dpos+4:dpos+4+size]
            result.append((ident, sid, name, payload))
    return result

def strings(buf, minlen=4):
    return [m.decode("latin1") for m in re.findall(rb"[\x20-\x7e]{%d,}" % minlen, buf)]

def try_unzip(payload):
    # compressed heaps: u32 uncompressed size + zlib stream
    for start in (4, 0):
        try:
            return zlib.decompress(payload[start:])
        except Exception:
            pass
    return None

def main(path, outdir):
    data = open(path, "rb").read()
    blocks = parse_rsrc(data)
    base = os.path.splitext(os.path.basename(path))[0]
    out = open(os.path.join(outdir, base + ".txt"), "w", encoding="utf-8")
    out.write(f"FILE: {path}  size={len(data)}\n")
    if blocks is None:
        out.write("Not an RSRC file\n"); return
    out.write("BLOCKS: " + ", ".join(sorted({b[0] for b in blocks})) + "\n")
    for ident, sid, name, payload in blocks:
        if ident == "vers":
            # major(BCD), minor/bugfix, stage, build
            out.write(f"vers: {payload[:4].hex()} {strings(payload,2)}\n")
    for ident, sid, name, payload in blocks:
        raw = try_unzip(payload) if ident in ("FPHb", "BDHb", "FPHx", "BDHx", "LIvi", "LIfp", "LIbd", "DTHP", "VCTP") else None
        buf = raw if raw is not None else payload
        s = strings(buf)
        if not s:
            continue
        out.write(f"\n===== {ident} id={sid} {name} {'(zlib)' if raw else ''} =====\n")
        seen = set()
        for x in s:
            if x not in seen:
                seen.add(x); out.write(x + "\n")
    out.close()

if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    for f in sys.argv[2:]:
        try:
            main(f, outdir)
            print("ok", f)
        except Exception as e:
            print("FAIL", f, e)
