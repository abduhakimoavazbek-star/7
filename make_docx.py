#!/usr/bin/env python3
# Sof Python yordamida .docx (OOXML) fayl yaratish.
import zipfile, xml.sax.saxutils as sx, os

SRC = "DIPLOM_ISHI.md"
OUT = "DIPLOM_ISHI.docx"

with open(SRC, encoding="utf-8") as f:
    lines = f.read().split("\n")

def esc(s):
    return sx.escape(s)

paras = []
for ln in lines:
    raw = ln.rstrip("\n")
    # Sarlavhalarni aniqlash (heading)
    is_heading = False
    txt = raw
    if raw.strip() and raw.strip()[0].isdigit() and (
        raw.strip().startswith(tuple(f"{i}." for i in range(1,7)))) and (
        raw.isupper() or any(c.isupper() for c in raw)) and "JADVAL" not in raw.upper() and len(raw) < 70 and "..." not in raw:
        # ehtiyot bo'lib faqat bo'lim sarlavhalarini emas, oddiy matnni saqlaymiz
        pass
    # Bo'sh qator
    if raw.strip() == "":
        paras.append(('', False, False))
        continue
    # Asosiy bob sarlavhalari (=== bilan o'ralган)
    paras.append((raw, False, True))  # True => monospace (jadval va matn tekisligi uchun)

# XML body yasash
body_parts = []
for txt, bold, mono in paras:
    if txt == '':
        body_parts.append('<w:p/>')
        continue
    runprops = '<w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:sz w:val="18"/></w:rPr>'
    body_parts.append(
        '<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
        '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % (runprops, esc(txt))
    )

document_xml = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:body>'
    + ''.join(body_parts) +
    '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
    '<w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="708" w:footer="708" w:gutter="0"/>'
    '</w:sectPr>'
    '</w:body></w:document>'
)

content_types = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '</Types>'
)

rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
    '</Relationships>'
)

doc_rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>'
)

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", content_types)
    z.writestr("_rels/.rels", rels)
    z.writestr("word/document.xml", document_xml)
    z.writestr("word/_rels/document.xml.rels", doc_rels)

print("Yaratildi:", OUT, "hajmi:", os.path.getsize(OUT), "bayt")
