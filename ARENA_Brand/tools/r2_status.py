"""R2 status system: per-status SVG/PNG (light + dark), Full colour options, colour-blindness simulations, sheet.

    python3 r2_status.py
"""
import os
import sys

import resvg_py
from coloraide import Color

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_tokens as T  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "06_Brand_Elements", "status_system")
os.makedirs(OUT, exist_ok=True)


def cvd(hexc, kind):
    if kind == "normal":
        return hexc
    return Color(hexc).filter(kind).convert("srgb").fit("srgb").to_string(hex=True)


def recolour(svg, kind):
    import re
    return re.sub(r'#[0-9A-Fa-f]{6}', lambda m: cvd(m.group(0), kind), svg)


def png(svg, path, w):
    open(path, "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w)))


# per-status files
for key, label, fill, g, outline, meaning in T.STATUS:
    for bgname, bg in (("light", T.CHALK), ("dark", T.BLACK)):
        inner = T.badge(key, 96).replace('width="96" height="96" ', "")
        s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 36 36" width="144" height="144">'
             f'<rect x="-6" y="-6" width="36" height="36" fill="{bg}"/>{inner[inner.index(">")+1:inner.rindex("</svg>")]}</svg>')
        open(os.path.join(OUT, f"status-{key}-{bgname}.svg"), "w").write(s)
        png(s, os.path.join(OUT, f"status-{key}-{bgname}.png"), 288)


def row(y, bg, fg, kind="normal", full=T.FULL):
    parts = [f'<rect x="0" y="{y}" width="1500" height="150" fill="{bg}"/>']
    for i, (key, label, fill, g, outline, meaning) in enumerate(T.STATUS):
        x = 40 + i * 240
        b = T.badge(key, 64)
        if key == "full":
            b = b.replace(T.FULL, full)
        b = b.replace('<svg ', f'<svg x="{x}" y="{y+28}" ', 1)
        parts.append(b)
        parts.append(f'<text x="{x+80}" y="{y+56}" font-family="Inter Tight, Inter, sans-serif" font-size="22" font-weight="600" fill="{fg}">{label}</text>'
                     f'<text x="{x+80}" y="{y+84}" font-family="Inter Tight, Inter, sans-serif" font-size="14" fill="{fg}" opacity=".7">{meaning}</text>')
    return "".join(parts)


sheet = ['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="300" viewBox="0 0 1500 300">', row(0, T.CHALK, T.BLACK), row(150, T.BLACK, T.CHALK), "</svg>"]
s = "".join(sheet)
open(os.path.join(OUT, "status_sheet.svg"), "w").write(s)
png(s, os.path.join(OUT, "status_sheet.png"), 3000)

# colour-blindness simulations
sims = ['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="600" viewBox="0 0 1500 600">']
for i, kind in enumerate(["normal", "protan", "deutan", "tritan"]):
    r = row(i * 150, T.CHALK, T.BLACK)
    sims.append(recolour(r, kind))
    sims.append(f'<text x="1490" y="{i*150+140}" text-anchor="end" font-family="Inter Tight, sans-serif" font-size="13" fill="#555">{kind}</text>')
sims.append("</svg>")
s = "".join(sims)
open(os.path.join(OUT, "status_cvd_simulations.svg"), "w").write(s)
png(s, os.path.join(OUT, "status_cvd_simulations.png"), 3000)

# Full options
opts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="450" viewBox="0 0 1500 450">']
for i, (name, c) in enumerate(T.FULL_OPTIONS.items()):
    opts.append(row(i * 150, T.CHALK, T.BLACK, full=c))
    opts.append(f'<text x="1490" y="{i*150+140}" text-anchor="end" font-family="Inter Tight, sans-serif" font-size="13" fill="#555">Full option {name}</text>')
opts.append("</svg>")
s = "".join(opts)
open(os.path.join(OUT, "status_full_options.svg"), "w").write(s)
png(s, os.path.join(OUT, "status_full_options.png"), 3000)

with open(os.path.join(OUT, "README.md"), "w") as f:
    f.write("# Status system (R2)\n\nThink binary: positive states are green, the blocking state is red, the rest are clearly different. "
            "Every status carries a glyph, so it reads without colour.\n\n| Status | Colour | Glyph | Meaning |\n|---|---|---|---|\n")
    for key, label, fill, g, outline, meaning in T.STATUS:
        f.write(f"| {label} | {fill}{' (outline)' if outline else ''} | {g or 'none'} | {meaning} |\n")
    f.write("\nFull: options " + ", ".join(f"{k} {v}" for k, v in T.FULL_OPTIONS.items()) + " (recommended A). Red appears only for Closed.\n"
            "Files: status-<key>-light/dark.svg/png, status_sheet, status_full_options, status_cvd_simulations (protan, deutan, tritan).\n")
print("ok")
