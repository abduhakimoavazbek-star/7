#!/usr/bin/env python3
import sys, re, zlib, struct, os

def write_png(fn, raw, w, h, bpc, cs):
    # color type: 0 gray, 2 rgb
    if cs == 'rgb':
        ct = 2; nch = 3
    else:
        ct = 0; nch = 1
    rowbytes = (w * nch * bpc + 7) // 8
    # add filter byte 0 per row
    out = bytearray()
    for y in range(h):
        out.append(0)
        out += raw[y*rowbytes:(y+1)*rowbytes]
    def chunk(typ, d):
        c = typ + d
        return struct.pack('>I', len(d)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack('>IIBBBBB', w, h, bpc, ct, 0, 0, 0)
    png = sig + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(out))) + chunk(b'IEND', b'')
    open(fn, 'wb').write(png)

def main():
    path = sys.argv[1]
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    data = open(path, 'rb').read()
    obj_pat = re.compile(rb'(\d+)\s+(\d+)\s+obj(.*?)endobj', re.DOTALL)
    count = 0
    for m in re.finditer(obj_pat, data):
        num = int(m.group(1))
        body = m.group(3)
        if b'/Image' not in body:
            continue
        sm = re.search(rb'stream\r?\n(.*?)\r?\nendstream', body, re.DOTALL)
        if not sm:
            continue
        raw = sm.group(1)
        dict_part = body[:sm.start()]
        wm = re.search(rb'/Width\s+(\d+)', dict_part)
        hm = re.search(rb'/Height\s+(\d+)', dict_part)
        w = int(wm.group(1)) if wm else 0
        h = int(hm.group(1)) if hm else 0
        bpc_m = re.search(rb'/BitsPerComponent\s+(\d+)', dict_part)
        bpc = int(bpc_m.group(1)) if bpc_m else 8
        is_jpeg = b'DCTDecode' in dict_part
        is_flate = b'FlateDecode' in dict_part
        cs = 'gray'
        if b'/DeviceRGB' in dict_part or b'/RGB' in dict_part:
            cs = 'rgb'
        if is_jpeg:
            fn = os.path.join(outdir, f'obj{num}.jpg')
            open(fn, 'wb').write(raw)
            print(f'obj {num}: JPEG {w}x{h} -> {fn}')
            count += 1
        elif is_flate:
            try:
                dec = zlib.decompress(raw)
            except Exception as e:
                print(f'obj {num}: flate fail {e}'); continue
            fn = os.path.join(outdir, f'obj{num}.png')
            try:
                write_png(fn, dec, w, h, bpc, cs)
                print(f'obj {num}: FLATE {w}x{h} bpc={bpc} cs={cs} declen={len(dec)} expected={(w*(3 if cs=="rgb" else 1)*bpc+7)//8*h} -> {fn}')
            except Exception as e:
                print(f'obj {num}: png fail {e}')
            count += 1
    print('total images:', count)

main()
