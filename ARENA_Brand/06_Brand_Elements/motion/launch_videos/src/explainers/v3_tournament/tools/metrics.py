"""Display-type metrics for video 3: Archivo at wdth 125, wght 800 (public/fonts/Archivo.ttf), shaped by HarfBuzz.

    python3 -I src/explainers/v3_tournament/tools/metrics.py

Writes ../metrics.json: per character its advance and ink bounds (in em), the kerning between each pair (only the
non-zero ones), and the cap height. type.tsx uses it to set huge words to an exact ink width without measuring in
the browser, so a justified line's left and right ink edges sit on the margins whatever the size.
"""
import json
from pathlib import Path

import uharfbuzz as hb

HERE = Path(__file__).resolve().parent
FONT = HERE.parents[3] / 'public' / 'fonts' / 'Archivo.ttf'
CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789–-?·:\' '

blob = hb.Blob.from_file_path(str(FONT))
face = hb.Face(blob)
font = hb.Font(face)
font.set_variations({'wdth': 125, 'wght': 800})
U = face.upem


def shape(s):
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf, {'kern': True, 'liga': False})
    return buf


glyphs = {}
for c in CHARS:
    b = shape(c)
    g, p = b.glyph_infos[0].codepoint, b.glyph_positions[0]
    ext = font.get_glyph_extents(g)
    adv = p.x_advance / U
    if ext is None or ext.width == 0:
        glyphs[c] = {'adv': round(adv, 5), 'l': 0, 'r': 0}
    else:
        glyphs[c] = {'adv': round(adv, 5), 'l': round(ext.x_bearing / U, 5), 'r': round(adv - (ext.x_bearing + ext.width) / U, 5)}
kern = {}
for a in CHARS:
    for c in CHARS:
        b = shape(a + c)
        k = sum(p.x_advance for p in b.glyph_positions) / U - glyphs[a]['adv'] - glyphs[c]['adv']
        if abs(k) > 1e-4:
            kern[a + c] = round(k, 5)
cap = font.get_glyph_extents(font.get_nominal_glyph(ord('H'))).y_bearing / U
out = {'font': 'Archivo wdth 125 wght 800', 'cap': round(cap, 5), 'glyphs': glyphs, 'kern': kern}
(HERE.parent / 'metrics.json').write_text(json.dumps(out, ensure_ascii=False) + '\n')
print(f"cap {cap:.3f} em, {len(glyphs)} glyphs, {len(kern)} kerning pairs")
