"""Page kit for the final ARENA brand identity (PDF and web from one HTML source).

Grid: 1920 x 1080 pages. 12 columns, 96 px outer margins, 32 px gutters, six rows. Every block is placed on the grid
with at(); full-bleed pictures run to the page edge (column 0 or 13, row 0 or 7).
Type: one scale of seven sizes: 18, 24, 32, 60, 112, 200, and 264 for the covers only.
Sora is the only typeface: display is Sora 800 in capitals, text is Sora 400 with 600 for emphasis.

The same markup serves three layouts:
  print       fixed 1920 x 1080 pages, printed to PDF by tools/final_print.mjs
  wide web    the same pages, scaled to the column width
  narrow web  under 1000 px the pages reflow: blocks stack in source order, pictures keep their ratio (--ar),
              fixed drawings (.fx) scale as a whole, and the type steps down to a phone scale.
"""
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_lib as F  # noqa: E402

OUT = os.path.join(F.BR, "05_Logo_Book", "final")
ADIR = os.path.join(OUT, "assets")

W, H = 1920, 1080
M, G = 96, 32
COL = (W - 2 * M - 11 * G) / 12
ROW = (H - 2 * M - 5 * G) / 6

BLACK, NIGHT, PITCH, SIGNAL, CHALK, MINT, STONE = F.BLACK, F.NIGHT, F.PITCH, F.SIGNAL, F.CHALK, F.MINT, F.STONE
RED = "#E5484D"            # misuse marks only
GRAPH = "#151816"          # a step above Black: panels and the poster walls
TONES = {  # page grounds: background, text, secondary text, hairline, panel
    "k": (BLACK, CHALK, "#A3A8A5", "#2A2E2C", GRAPH),
    "n": (NIGHT, CHALK, "#B7CCBF", "#2B5543", "#0B3324"),
    "s": (SIGNAL, BLACK, NIGHT, "rgba(10,11,10,.22)", "#1CC86B"),
    "c": (CHALK, BLACK, "#595D5A", "#D8D4CB", "#FFFFFF"),
    "g": (GRAPH, CHALK, "#A3A8A5", "#2A2E2C", "#1D211F"),
}
SIZES = {0: 18, 1: 24, 2: 32, 3: 60, 4: 112, 5: 200, 6: 264}
NARROW = {0: 15, 1: 17, 2: 21, 3: 28, 4: 40, 5: 56, 6: 64}


def X(c):
    return M + (c - 1) * (COL + G)


def SP(n):
    return n * COL + (n - 1) * G


def Y(r):
    return M + (r - 1) * (ROW + G)


def SPR(n):
    return n * ROW + (n - 1) * G


def at(c0, c1, r0, r1):
    """Grid area from content column c0 to c1 (1..12; 0 and 13 are the page edges) and row r0 to r1 (1..6; 0 and 7)."""
    cs = 1 if c0 == 0 else c0 + 1
    ce = 15 if c1 == 13 else c1 + 2
    rs = 1 if r0 == 0 else r0 + 1
    re = 9 if r1 == 7 else r1 + 2
    return f"grid-area:{rs}/{cs}/{re}/{ce}"


def esc(s):
    return F.esc(s)


_DW = {}


def dw(text, size, tracking=0.0):
    """Width in px of a line of display type (Sora 800, capitals), to check that a line fits."""
    if not _DW:
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        f = instancer.instantiateVariableFont(TTFont(F.FONT_DISPLAY), {"wght": 800})
        _DW["cmap"], _DW["hmtx"], _DW["upm"] = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    cm, hm = _DW["cmap"], _DW["hmtx"]
    text = text.upper()
    return sum(hm[cm.get(ord(c), cm[32])][0] for c in text) / _DW["upm"] * size + tracking * size * (len(text) - 1)


def tidy(s):
    return F.tidy(s)


# ------------------------------------------------------------------------------------------------ assets
class Assets:
    """Copies and downsizes images into final/assets so the web version opens with relative paths only."""

    def __init__(self):
        if os.path.isdir(ADIR):
            shutil.rmtree(ADIR)
        os.makedirs(ADIR)
        self.done = {}

    def jpg(self, src, name, long=1600, q=82, crop=None, fn=None):
        key = (src, name)
        if key in self.done:
            return self.done[key]
        im = Image.open(src).convert("RGB")
        if crop:  # fractions (l, t, r, b)
            w, h = im.size
            im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        if fn:
            im = fn(im)
        im.thumbnail((long, long), Image.LANCZOS)
        p = os.path.join(ADIR, name + ".jpg")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im.save(p, "JPEG", quality=q, optimize=True, progressive=True)
        self.done[key] = "assets/" + name + ".jpg"
        return self.done[key]

    def file(self, src, name):
        p = os.path.join(ADIR, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copy(src, p)
        return "assets/" + name

    def text(self, name, content):
        p = os.path.join(ADIR, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(content)
        return "assets/" + name


A = None    # set by final_doc.build()
DOC = None  # the Doc being built


class Doc:
    def __init__(self):
        self.pages = []   # dicts: body, tone, foot, title, kind
        self.marks = {}

    def add(self, body, tone="k", foot=True, title="", key=None, kind=""):
        """kind: extra page classes. 'ov' = text over a full-bleed picture (stays layered on phones)."""
        self.pages.append({"body": body, "tone": tone, "foot": foot, "title": title, "kind": kind})
        n = len(self.pages)
        if key:
            self.marks[key] = n
        return n


# ------------------------------------------------------------------------------------------------ building blocks
def block(inner, area, cls="", style="", tag="div", extra=""):
    st = f' style="{area};{style}"' if (area or style) else ""
    c = f' class="{cls}"' if cls else ""
    return f"<{tag}{c}{st}{extra}>{inner}</{tag}>"


def d(text, z, area="", style="", cls="", tag="div"):
    """Display type: Sora 800 in capitals at scale step z."""
    return block(text if "<" in text else esc(text), area, f"d z{z} {cls}".strip(), style, tag)


def t(text, z=1, area="", style="", cls="", tag="p"):
    """Text type: Sora at scale step z. Single sentences lose their full stop."""
    return block(text if "<" in text else esc(tidy(text)), area, f"z{z} {cls}".strip(), style, tag)


def title(text, area=None, z=3, cls=""):
    return d(text, z, area or at(1, 8, 1, 1), "align-self:start", f"ttl {cls}".strip(), "h2")


def img(src, pos="50% 50%", alt=""):
    return (f'<img src="{src}" alt="{esc(alt)}" style="display:block;width:100%;height:100%;object-fit:cover;object-position:{pos}" '
            f'loading="lazy" decoding="async">')


def fig(src, area, ar="16/9", pos="50% 50%", cls="", style="", inner="", alt=""):
    """A picture filling its grid area. --ar is its ratio when the page reflows on a phone."""
    return block(img(src, pos, alt) + inner, area, f"fig {cls}".strip(), f"--ar:{ar};{style}")


def fx(inner, w, h, area="", cls="", style="", bg=None):
    """A fixed drawing w x h px: natural size on the page, scaled as a whole when the page reflows."""
    b = f"background:{bg};" if bg else ""
    c = f"fx {cls}".strip()
    return (f'<div class="{c}" style="{area};--fw:{w};--fh:{h};{style}">'
            f'<div class="fxi" style="width:{w}px;height:{h}px;{b}">{inner}</div></div>')


def ab(inner, x, y, w=None, h=None, style=""):
    """Absolutely placed element inside an fx drawing."""
    s = f"left:{x:.1f}px;top:{y:.1f}px;"
    if w is not None:
        s += f"width:{w:.1f}px;"
    if h is not None:
        s += f"height:{h:.1f}px;"
    return f'<div class="ab" style="{s}{style}">{inner}</div>'


def designed_by(col, size=18):
    return (f'<div class="by" style="color:{col};font-size:{size}px"><span>Designed by</span>'
            f'{F.credit_logo(col, round(size * .7, 1))}</div>')


def footer(n, tone):
    _, fg, mute, _, _ = TONES[tone]
    return (f'<div class="foot" style="color:{mute}"><span>ARENA brand identity</span>'
            f'<span class="foot-r">{designed_by(mute, 16)}<span class="num pn">{n:02d}</span></span></div>')


def red_mark(s=56):
    """The misuse marker: a red disc with a white cross, drawn (no glyphs)."""
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 56 56" style="display:block;flex:none"><circle cx="28" cy="28" r="28" fill="{RED}"/>'
            f'<path d="M19 19L37 37M37 19L19 37" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/></svg>')


def ok_mark(s=56, fill=SIGNAL, ink=BLACK):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 56 56" style="display:block;flex:none"><circle cx="28" cy="28" r="28" fill="{fill}"/>'
            f'<path d="M17 29L25 37L40 20" fill="none" stroke="{ink}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def scrim(side="left", strength=.82, reach=62):
    """A Black gradient behind text on a photo. side: left, bottom, top, right."""
    direc = {"left": "90deg", "bottom": "0deg", "top": "180deg", "right": "270deg"}[side]
    return (f'<div class="scrim" style="background:linear-gradient({direc},rgba(10,11,10,{strength}) 0%,'
            f'rgba(10,11,10,{strength * .55:.2f}) {reach * .55:.0f}%,rgba(10,11,10,0) {reach}%)"></div>')


# ------------------------------------------------------------------------------------------------ CSS
def _tone_css():
    out = ""
    for k, (bg, fg, mute, line, panel) in TONES.items():
        out += f".pg.{k}{{--bg:{bg};--fg:{fg};--mute:{mute};--line:{line};--panel:{panel}}}\n"
    return out


CSS = f"""
@font-face {{ font-family: "D"; src: url("fonts/Sora.woff2") format("woff2"); font-weight: 100 800; font-display: block; }}
@font-face {{ font-family: "T"; src: url("fonts/Sora.woff2") format("woff2"); font-weight: 100 800; font-display: block; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
@page {{ size: {W}px {H}px; margin: 0; }}
{_tone_css()}
.pg {{ width: {W}px; height: {H}px; position: relative; overflow: hidden; display: grid;
      grid-template-columns: 64px repeat(12, minmax(0, 1fr)) 64px; grid-template-rows: 64px repeat(6, minmax(0, 1fr)) 64px;
      gap: {G}px; background: var(--bg); color: var(--fg); font-family: "T", system-ui, sans-serif; font-size: 24px; line-height: 1.45;
      -webkit-font-smoothing: antialiased; text-rendering: geometricPrecision; font-kerning: normal; }}
.pg > * {{ min-width: 0; min-height: 0; position: relative; }}
.d {{ font-family: "D", system-ui, sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: 0; }}
.z0 {{ font-size: 18px; line-height: 1.45; }}
.z1 {{ font-size: 24px; line-height: 1.45; }}
.z2 {{ font-size: 32px; line-height: 1.3; letter-spacing: -.005em; }}
.d.z2 {{ line-height: 1.05; }}
.z3 {{ font-size: 60px; line-height: 1.0; }}
.z4 {{ font-size: 112px; line-height: .94; }}
.z5 {{ font-size: 200px; line-height: .9; letter-spacing: -.01em; }}
.z6 {{ font-size: 264px; line-height: .88; letter-spacing: -.015em; }}
p.z3, div.z3:not(.d) {{ line-height: 1.08; letter-spacing: -.015em; }}
.mute {{ color: var(--mute); }}
.sig {{ color: {SIGNAL}; }}
.w5 {{ font-weight: 500; }} .w6 {{ font-weight: 600; }}
.num {{ font-variant-numeric: tabular-nums; }}
.fig {{ overflow: hidden; background: var(--panel); }}
.fig > img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }}
.r24 {{ border-radius: 24px; }} .r16 {{ border-radius: 16px; }} .r8 {{ border-radius: 8px; }}
.ctr {{ display: flex; align-items: center; justify-content: center; }}
.col {{ display: flex; flex-direction: column; }}
.end {{ align-self: end; }} .start {{ align-self: start; }} .mid {{ align-self: center; }}
.fx {{ display: flex; align-items: center; justify-content: center; }}
.fx > .fxi {{ position: relative; flex: none; }}
.ab {{ position: absolute; }}
.scrim {{ position: absolute; inset: 0; }}
.by {{ display: flex; align-items: center; gap: .55em; line-height: 1; white-space: nowrap; }}
.foot {{ position: absolute; left: {M}px; right: {M}px; bottom: 34px; display: flex; justify-content: space-between; align-items: center;
        font-size: 16px; line-height: 20px; }}
.foot-r {{ display: flex; align-items: center; gap: 24px; }}
.pn {{ min-width: 22px; text-align: right; }}
.rule {{ border-top: 2px solid var(--line); padding-top: 16px; }}
ul.ls {{ list-style: none; }}
svg {{ overflow: visible; }}
h2, h3, p {{ font-weight: inherit; }}
.tag {{ display: inline-flex; align-items: center; gap: 10px; height: 44px; padding: 0 20px 0 12px; border-radius: 22px; font-size: 18px; font-weight: 600; white-space: nowrap; }}
"""

# narrow web: the pages reflow. Kept apart so the print and wide layouts never see it.
NARROW_CSS = f"""
@media screen and (max-width: 999px) {{
  .pg {{ width: auto; height: auto; display: flex; flex-direction: column; gap: 20px;
        padding: 40px var(--gr) 48px var(--gl); }}
  .pg > * {{ grid-area: auto !important; align-self: stretch !important; }}
  .pg > .fig, .pg > .bleed {{ width: auto; aspect-ratio: var(--ar, 4/3); }}
  .pg > .bleed {{ margin-left: calc(-1 * var(--gl)); margin-right: calc(-1 * var(--gr)); border-radius: 0 !important; }}
  .pg > .first {{ margin-top: -40px; }}
  .pg > .last {{ margin-bottom: -48px; }}
  .pg .hide-n {{ display: none !important; }}
  .pg .grid-n {{ display: grid !important; grid-template-columns: repeat(var(--nc, 2), minmax(0, 1fr)) !important; gap: 12px !important; height: auto !important; }}
  .pg .grid-n > * {{ grid-area: auto !important; width: auto !important; height: auto !important; min-width: 0; }}
  .pg .grid-n > .fig {{ position: relative; aspect-ratio: var(--ar, 1); }}
  .pg .stack-n {{ display: flex !important; flex-direction: column !important; gap: 16px !important; height: auto !important; }}
  .pg .stack-n > * {{ width: auto !important; }}
  .fx {{ display: block; width: 100%; aspect-ratio: var(--fw) / var(--fh); position: relative; overflow: hidden; }}
  .fx > .fxi {{ position: absolute; left: 0; top: 0; transform-origin: 0 0; transform: scale(var(--fs, .2)); }}
  .z0 {{ font-size: {NARROW[0]}px; }} .z1 {{ font-size: {NARROW[1]}px; }} .z2 {{ font-size: {NARROW[2]}px; }}
  .z3 {{ font-size: {NARROW[3]}px; }} .z4 {{ font-size: {NARROW[4]}px; }} .z5 {{ font-size: {NARROW[5]}px; }} .z6 {{ font-size: {NARROW[6]}px; }}
  .pg br.nb {{ display: none; }}
  .foot {{ display: none; }}
  .pg.ov {{ min-height: min(140vw, 720px); justify-content: flex-end; }}
  .pg.ov > .bg {{ position: absolute; inset: 0; margin: 0 !important; aspect-ratio: auto !important; }}
  .pg.ov > :not(.bg) {{ z-index: 1; }}
  .pg .tag {{ height: 36px; font-size: 15px; padding: 0 14px 0 8px; }}
}}
"""
