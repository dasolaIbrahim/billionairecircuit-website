"""ARENA final brand identity: shared tokens, logo loading and drawing helpers.

The Live Pin (4.2) is only ever drawn from its build files in 04_Directions/R2/builds/D4_LivePin_4.2/build.
Nothing here redraws it: every helper reads those paths and only changes fills, size and placement.

Used by final_assets.py (the asset package) and final_doc.py (the PDF and the web version).
"""
import base64
import io
import math
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r2_tokens as T  # noqa: E402

BR = os.path.abspath(os.path.join(HERE, ".."))
BUILD = os.path.join(BR, "04_Directions", "R2", "builds", "D4_LivePin_4.2", "build")
ICONS = os.path.join(BR, "06_Brand_Elements", "icons")
PINS = os.path.join(ICONS, "pins_by_sport")
PHOTOS = os.path.join(BR, "08_Mockups", "R2", "posters", "photos")
STREET = os.path.join(BR, "08_Mockups", "R2", "posters")
POSTERS = os.path.join(BR, "08_Mockups", "Final", "posters")
STILLS = os.path.join(BR, "06_Brand_Elements", "motion", "launch_videos", "out", "arena-final", "stills")
VIDEOS = os.path.join(BR, "06_Brand_Elements", "motion", "launch_videos", "out", "arena-final")
ASSETS = os.path.join(BR, "07_Final_Assets")
FONT = os.path.expanduser("~/.cache/make-logo/fonts/sora/Sora[wght].ttf")  # ARENA's one typeface, display and text
FONT_LICENCE = os.path.join(os.path.dirname(FONT), "OFL.txt")
FONT_DISPLAY = FONT_TEXT = FONT
CREDIT_SVG = open(os.path.join(BR, "00_Process", "assets", "prodoktiv-logo-white.svg")).read()

# ------------------------------------------------------------------------------------------------ brand tokens
BLACK, NIGHT, PITCH, LIVE, CHALK, MINT, STONE = T.BLACK, T.NIGHT, T.PITCH, T.LIVE, T.CHALK, T.MINT, T.STONE
SIGNAL = LIVE  # the client's name for the main brand green, #22E27A
PALETTE = [  # name, hex, role, text colour on it
    ("Black", BLACK, "The base. The default ground for the app, posters, video and the logo", CHALK),
    ("Night", NIGHT, "The second ground. Cards, panels, maps and the app icon", CHALK),
    ("Pitch", PITCH, "Courts on the map, available and booked states. Black text on it, Chalk only from 24 px", BLACK),
    ("Live", LIVE, "The live dot and live signals: badges and the one main button. Never a large background", BLACK),
    ("Chalk", CHALK, "Type and the logo on dark grounds. The ground of the light variant", BLACK),
    ("Mint", MINT, "Quiet panels and tints in the light variant", BLACK),
    ("Stone", STONE, "Secondary text on Black, dividers and the Ask status. Not for text on Night", BLACK),
]
SCHEMES = {  # logo colourways: body, dot, wordmark
    "colour-on-dark": (CHALK, LIVE, CHALK),
    "colour-on-light": (BLACK, LIVE, BLACK),
    "black": (BLACK, BLACK, BLACK),
    "chalk": (CHALK, CHALK, CHALK),
}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def cmyk(h):
    """Naive RGB to CMYK, rounded to whole percent. A starting point for a printer's proof, not a press value."""
    r, g, b = (v / 255 for v in hex_rgb(h))
    k = 1 - max(r, g, b)
    if k >= 1:
        return (0, 0, 0, 100)
    c, m, y = ((1 - v - k) / (1 - k) for v in (r, g, b))
    return tuple(round(v * 100) for v in (c, m, y, k))


contrast = T.contrast


# ------------------------------------------------------------------------------------------------ logo files
def paths_of(path):
    """(viewBox list, [(fill, d)]) from one of the build SVGs. Paths with an empty d are dropped."""
    s = open(path).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    ps = [(m.group(1), m.group(2)) for m in re.finditer(r'<path fill="([^"]*)"[^>]*? d="([^"]*)"', s) if m.group(2).strip()]
    return vb, ps


MARK = paths_of(os.path.join(BUILD, "mark-colour.svg"))          # body, dot
LOCKUP = paths_of(os.path.join(BUILD, "lockup-colour.svg"))       # body, dot, wordmark
STACKED = paths_of(os.path.join(BUILD, "lockup-stacked-colour.svg"))
WORDMARK = paths_of(os.path.join(BUILD, "wordmark-colour.svg"))   # wordmark
WORD_CAP = float(json.load(open(os.path.join(BUILD, "build.json")))["wordmark"]["cap"])  # cap height of the wordmark, in file units
GRID_VB = [0, 0, 48, 48]                                           # mark-grid.svg: the mark on its 48-unit grid
DOT = (40.5, 5.5, 4.25)                                            # live dot centre and radius, grid units (recipe.json)
HALO = 2.25                                                        # the cut ring around the dot
LOGOS = {"mark": MARK, "lockup": LOCKUP, "stacked": STACKED, "wordmark": WORDMARK}
ROLES = {"mark": ("body", "dot"), "lockup": ("body", "dot", "word"), "stacked": ("body", "dot", "word"), "wordmark": ("word",)}


def logo_svg(kind="mark", scheme="colour-on-dark", w=None, h=None, pad=0.0, bg=None, nodot=False, xmlns=False,
             style="display:block", fills=None, vb=None, extra="", ring=None):
    """A logo as SVG text, recoloured from the build file. `pad` adds clear space as a fraction of the logo's height.
    `fills` overrides (body, dot, word). `nodot` drops the live dot (the cut stays) so a status badge can sit there.
    `ring` draws a ring in that colour around the dot, inside its cut: the rule for a Signal dot on a Signal ground."""
    box, ps = LOGOS[kind]
    body, dot, word = fills or SCHEMES[scheme]
    col = {"body": body, "dot": dot, "word": word}
    x0, y0, bw, bh = vb or box
    p = pad * bh
    x0, y0, bw, bh = x0 - p, y0 - p, bw + 2 * p, bh + 2 * p
    if w and not h:
        h = w * bh / bw
    elif h and not w:
        w = h * bw / bh
    elif not w and not h:
        w, h = bw, bh
    inner = f'<rect x="{x0}" y="{y0}" width="{bw}" height="{bh}" fill="{bg}"/>' if bg else ""
    for role, (_, d) in zip(ROLES[kind], ps):
        if role == "dot" and nodot:
            continue
        if role == "dot" and ring:
            x0_, y0_, x1_, y1_ = bounds(kind, "dot")
            r_ = (x1_ - x0_) / 2
            inner += (f'<circle cx="{(x0_ + x1_) / 2:.3f}" cy="{(y0_ + y1_) / 2:.3f}" r="{r_ * (1 + 1.3 / 4.25):.3f}" fill="{ring}"/>')
        inner += f'<path fill="{col[role]}" d="{d}"/>'
    ns = ' xmlns="http://www.w3.org/2000/svg"' if xmlns else ""
    st = f' style="{style}"' if style else ""
    return (f'<svg{ns} viewBox="{x0:.2f} {y0:.2f} {bw:.2f} {bh:.2f}" width="{w:.2f}" height="{h:.2f}"{st}{extra}>'
            f'{inner}</svg>')


def logo_aspect(kind):
    _, _, w, h = LOGOS[kind][0]
    return w / h


def bounds(kind, role):
    """Exact bounds (x0, y0, x1, y1) of one role's path ('body', 'dot' or 'word') in a logo file."""
    from svgpathtools import parse_path
    d = dict(zip(ROLES[kind], [p[1] for p in LOGOS[kind][1]]))[role]
    x0, x1, y0, y1 = parse_path(d).bbox()
    return x0, y0, x1, y1


# ------------------------------------------------------------------------------------------------ status badges
def badge(key, size=24, ring=None):
    return T.badge(key, size, ring)


def mark_status_html(key, h, scheme="colour-on-dark", ground=BLACK):
    """The mark carrying a status badge at the live dot's place (the R2 status rule): the dot is removed, its cut
    stays, and the badge sits centred on the dot's centre with a knock-out ring in the ground colour.
    Badge = 0.393 x mark height (44 px on a 112 px mark, as in R2)."""
    x0, y0, bw, bh = MARK[0]
    sc = h / bh
    w = bw * sc
    b = h * 44 / 112
    cx, cy = (DOT[0] - x0) * sc, (DOT[1] - y0) * sc
    return (f'<div style="position:relative;width:{w:.1f}px;height:{h:.1f}px">{logo_svg("mark", scheme, h=h, nodot=True)}'
            f'<div style="position:absolute;left:{cx - b / 2:.1f}px;top:{cy - b / 2:.1f}px">{badge(key, round(b, 1), ring=ground)}</div></div>')


def mark_status_svg(key, size, scheme, ground):
    """Standalone SVG of the mark with a status badge (for the asset package). Square canvas, mark centred."""
    x0, y0, bw, bh = MARK[0]
    body, dot, word = SCHEMES[scheme]
    _, ps = MARK
    # badge in grid units: 44/112 of the mark's height, badge svg viewBox is 30 units with the ring
    bu = bh * 44 / 112
    k = bu / 30
    bx, by = DOT[0] - 15 * k, DOT[1] - 15 * k
    b = T.badge(key, 30, ring=ground)
    b_inner = b[b.index(">") + 1:b.rindex("</svg>")]
    pad = 0.22 * bh
    vx, vy, vw, vh = x0 - pad, y0 - pad, bw + 2 * pad, bh + 2 * pad
    side = max(vw, vh)
    vx -= (side - vw) / 2
    vy -= (side - vh) / 2
    bg = f'<rect x="{vx}" y="{vy}" width="{side}" height="{side}" fill="{ground}"/>' if ground else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.3f} {vy:.3f} {side:.3f} {side:.3f}" width="{size}" height="{size}">{bg}'
            f'<path fill="{body}" d="{ps[0][1]}"/>'
            f'<g transform="translate({bx + 3 * k:.4f} {by + 3 * k:.4f}) scale({k:.5f})">{b_inner}</g></svg>')


# ------------------------------------------------------------------------------------------------ app icon
def appicon_svg(size=1024, bg=NIGHT, body=CHALK, dot=LIVE, rounded=False, xmlns=True):
    """The approved app icon: night ground, chalk pin, live dot. The mark sits on its 48-unit grid inside a 76-unit
    square (14 units around), exactly as 04_Directions/R2/D4_LivePin/pin_B_stadium_appicon.svg."""
    _, ps = MARK
    r = f' rx="{76 * .2237:.2f}"' if rounded else ""
    ns = ' xmlns="http://www.w3.org/2000/svg"' if xmlns else ""
    return (f'<svg{ns} viewBox="-14 -14 76 76" width="{size}" height="{size}" style="display:block">'
            f'<rect x="-14" y="-14" width="76" height="76" fill="{bg}"{r}/>'
            f'<path fill="{body}" d="{ps[0][1]}"/><path fill="{dot}" d="{ps[1][1]}"/></svg>')


def adaptive_fg_svg(size=432, body=CHALK, dot=LIVE, xmlns=True):
    """Android adaptive foreground, 108 dp canvas. The 76-unit iOS square maps onto the 72 dp visible area, so the
    mark keeps the iOS proportions and stays inside the 66 dp safe circle (farthest point 29.2 dp from centre)."""
    _, ps = MARK
    s = 72 / 76  # dp per unit
    ns = ' xmlns="http://www.w3.org/2000/svg"' if xmlns else ""
    # icon square -14..62 (76 units) centred on 24,24 -> 108 dp canvas centred on 54,54
    return (f'<svg{ns} viewBox="0 0 108 108" width="{size}" height="{size}" style="display:block">'
            f'<g transform="translate({54 - 24 * s:.4f} {54 - 24 * s:.4f}) scale({s:.6f})">'
            f'<path fill="{body}" d="{ps[0][1]}"/><path fill="{dot}" d="{ps[1][1]}"/></g></svg>')


def adaptive_bg_svg(size=432, bg=NIGHT, xmlns=True):
    ns = ' xmlns="http://www.w3.org/2000/svg"' if xmlns else ""
    return f'<svg{ns} viewBox="0 0 108 108" width="{size}" height="{size}"><rect width="108" height="108" fill="{bg}"/></svg>'


# ------------------------------------------------------------------------------------------------ misc
def credit_logo(colour, h=10):
    s = CREDIT_SVG.replace('fill="white"', f'fill="{colour}"')
    return f'<img alt="Prodoktiv" src="data:image/svg+xml;base64,{base64.b64encode(s.encode()).decode()}" style="height:{h}px;display:block">'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tidy(s):
    """Single-sentence lines lose a trailing full stop (headlines, captions, ledes)."""
    s = s.strip()
    return s[:-1] if s.endswith(".") and ". " not in s[:-1] and "? " not in s and "! " not in s else s


def icon_svg(file, size=24, colour=BLACK, stroke=None):
    """One of the 32 brand icons, inline, at `size`, in `colour` (they use currentColor)."""
    s = open(os.path.join(ICONS, "svg", file)).read().replace("currentColor", colour)
    if stroke:
        s = s.replace('stroke-width="1.75"', f'stroke-width="{stroke}"')
    s = re.sub(r'width="24" height="24"', f'width="{size}" height="{size}" style="display:block;flex:none"', s, count=1)
    return s


def rasterise(svg, path, w, h=None):
    import resvg_py
    kw = {"svg_string": svg, "width": int(w)}
    if h:
        kw["height"] = int(h)
    data = bytes(resvg_py.svg_to_bytes(**kw))
    with open(path, "wb") as f:
        f.write(data)
    return path
