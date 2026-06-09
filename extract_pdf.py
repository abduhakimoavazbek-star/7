#!/usr/bin/env python3
import sys, re, zlib

def extract(path):
    data = open(path, 'rb').read()
    # find all stream...endstream
    texts = []
    # streams
    for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream', data, re.DOTALL):
        raw = m.group(1)
        try:
            dec = zlib.decompress(raw)
        except Exception:
            dec = raw
        # extract text operators
        # find (..) Tj  and [..] TJ
        chunk = []
        for tm in re.finditer(rb'\((?:[^()\\]|\\.)*\)', dec):
            s = tm.group(0)[1:-1]
            chunk.append(s)
        if chunk:
            texts.append(b' '.join(chunk))
    out = b'\n'.join(texts)
    return out

if __name__ == '__main__':
    path = sys.argv[1]
    out = extract(path)
    # decode best effort
    try:
        sys.stdout.buffer.write(out)
    except Exception:
        print(out)
