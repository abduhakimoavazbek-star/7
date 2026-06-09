#!/usr/bin/env python3
import sys, re, zlib

path = sys.argv[1]
data = open(path, 'rb').read()

# Count object types
print("File size:", len(data))
print("Num 'stream' tokens:", data.count(b'stream'))
print("Num 'BT' raw:", data.count(b'BT'))
print("Num '/Image':", data.count(b'/Image'))
print("Num '/Subtype /Image':", len(re.findall(rb'/Subtype\s*/Image', data)))
print("Num '/Font':", data.count(b'/Font'))
print("Num '/ToUnicode':", data.count(b'/ToUnicode'))
print("Num 'DCTDecode' (jpeg):", data.count(b'DCTDecode'))
print("Num 'FlateDecode':", data.count(b'FlateDecode'))
print("Num 'CCITTFax':", data.count(b'CCITTFax'))
print("Num '/Type /Page':", len(re.findall(rb'/Type\s*/Page[^s]', data)))

# Try to find content streams with BT and decode
found_text = 0
for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream', data, re.DOTALL):
    raw = m.group(1)
    try:
        dec = zlib.decompress(raw)
    except Exception:
        continue
    if b'BT' in dec and (b'Tj' in dec or b'TJ' in dec):
        found_text += 1
        if found_text <= 2:
            # print sample of operators
            ops = re.findall(rb'\((?:[^()\\]|\\.)*\)\s*Tj|\[(?:[^\[\]]*)\]\s*TJ', dec)
            print("--- content stream sample ---")
            print(dec[:500])
print("Content streams with text ops:", found_text)
