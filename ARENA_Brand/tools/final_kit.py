"""Page kit for the final ARENA brand identity document (PDF and web from one HTML).

Grid and type follow 00_Process/qa/r2_apple_unslop_pass.md:
- 1600 x 900 pages, 12 columns, 80 px margins, 24 px gutter. Titles at y 64, content from 192 to 800, footer 40 up.
- Type ramp 14 / 17 / 20 / 24 / 40 / 56, display above that. Display: Archivo Expanded 800 (wdth 125) in capitals.
  Text: Inter Tight. Secondary greys at 4.5:1 or better. Panels radius 24, tiles 16, nested wells 8 in with 16.
- No full stops on headlines or single-sentence lines (tidy()).
Dark pages (Black) carry the hero and showcase pages, because ARENA's base is dark.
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

W, H = 1600, 900
ML, MR, MT, G = 80, 80, 64, 24
TOP, BOT = 192, 800
COL = (W - ML - MR - 11 * G) / 12

PAPER, PANEL, LINE, MUTE = "#F3F1EC", "#FFFFFF", "#DEDAD2", "#6C6A64"
DPANEL, DLINE, DMUTE, DSUB = "#151816", "#2A2E2C", "#A3A8A5", "#C9CCC9"
GRAPH = "#1B1E1C"          # poster gallery ground: a step above Black so dark and light posters both hold an edge
NSUB = "#B7CCBF"           # secondary text on Night


def X(c):
    return ML + (c - 1) * (COL + G)


def SP(n):
    return n * COL + (n - 1) * G


esc, tidy = F.esc, F.tidy


# ------------------------------------------------------------------------------------------------ assets
class Assets:
    """Copies and downsizes images into final/assets so the web version opens offline with relative paths."""

    def __init__(self):
        if os.path.isdir(ADIR):
            shutil.rmtree(ADIR)
        os.makedirs(ADIR)
        self.done = {}

    def jpg(self, src, name, long=1600, q=84, crop=None, fn=None):
        key = (src, name)
        if key in self.done:
            return self.done[key]
        im = Image.open(src).convert("RGB")
        if crop:  # crop as fractions (l, t, r, b)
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
DOC = None  # the Doc being built, so helpers know the current page number


# ------------------------------------------------------------------------------------------------ document
class Doc:
    def __init__(self):
        self.pages = []   # dicts: body, tone, foot, title, section
        self.marks = {}

    def add(self, body, tone="light", foot=True, title="", section=None, key=None):
        self.pages.append({"body": body, "tone": tone, "foot": foot, "title": title, "section": section})
        n = len(self.pages)
        if key:
            self.marks[key] = n
        return n


CSS = f"""
@font-face {{ font-family: "D"; src: url("fonts/Archivo.ttf") format("truetype"); font-weight: 100 900; font-stretch: 62% 125%; }}
@font-face {{ font-family: "T"; src: url("fonts/InterTight.ttf") format("truetype"); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
@page {{ size: {W}px {H}px; margin: 0; }}
.pg {{ width: {W}px; height: {H}px; position: relative; overflow: hidden; background: {PAPER}; color: {F.BLACK};
      font-family: "T", system-ui, sans-serif; font-size: 17px; line-height: 1.5; -webkit-font-smoothing: antialiased;
      font-feature-settings: "ss01" 0; text-rendering: geometricPrecision; }}
.pg.dk {{ background: {F.BLACK}; color: {F.CHALK}; }}
.pg.gr {{ background: {GRAPH}; color: {F.CHALK}; }}
.a {{ position: absolute; }}
.d {{ font-family: "D", system-ui, sans-serif; font-stretch: 125%; font-weight: 800; text-transform: uppercase; letter-spacing: -0.005em; line-height: 1; }}
h1.t {{ position: absolute; left: {ML}px; top: {MT}px; font-family: "D", system-ui, sans-serif; font-stretch: 125%; font-weight: 800;
       text-transform: uppercase; letter-spacing: -0.005em; font-size: 40px; line-height: 1.08; max-width: {SP(7):.0f}px; }}
.lede {{ position: absolute; left: {X(8):.0f}px; top: {MT}px; width: {SP(5):.0f}px; font-size: 20px; line-height: 1.45; color: {MUTE}; }}
.dk .lede, .gr .lede {{ color: #B9BDBA; }}
.panel {{ position: absolute; border-radius: 24px; overflow: hidden; background: {PANEL}; }}
.dk .panel, .gr .panel {{ background: {DPANEL}; }}
.tile {{ border-radius: 16px; overflow: hidden; position: relative; }}
.cap {{ font-size: 14px; line-height: 1.45; color: {MUTE}; }}
.dk .cap, .gr .cap {{ color: {DMUTE}; }}
.lab {{ font-size: 17px; font-weight: 600; line-height: 1.35; }}
.h24 {{ font-size: 24px; font-weight: 600; line-height: 1.25; letter-spacing: -0.005em; }}
.body {{ font-size: 17px; line-height: 1.5; }}
.mut {{ color: {MUTE}; }}
.dk .mut, .gr .mut {{ color: {DMUTE}; }}
.num {{ font-variant-numeric: tabular-nums; }}
.center {{ display: flex; align-items: center; justify-content: center; }}
ul.rows {{ list-style: none; }}
ul.rows > li {{ padding: 12px 0; border-top: 1px solid {LINE}; }}
.dk ul.rows > li, .gr ul.rows > li {{ border-color: {DLINE}; }}
.kv {{ display: grid; grid-template-columns: 168px 1fr; gap: {G}px; align-items: baseline; }}
.hair {{ box-shadow: inset 0 0 0 1px {DLINE}; }}
.hairl {{ box-shadow: inset 0 0 0 1px {LINE}; }}
svg {{ overflow: visible; }}
"""


def footer(n, tone, narrow=False):
    """Page footer. `narrow` keeps it in the left half, for section openers whose right half is a full-bleed picture."""
    col = DMUTE if tone in ("dark", "graph") else MUTE
    right = W - X(7) + G if narrow else MR
    return (f'<div class="a" style="left:{ML}px;bottom:40px;font-size:14px;line-height:20px;color:{col}">ARENA brand identity</div>'
            f'<div class="a" style="right:{right:.0f}px;bottom:40px;height:20px;display:flex;align-items:center;gap:10px;font-size:14px;color:{col}">'
            f'<span>Designed by</span>{F.credit_logo(col, 9.5)}<span class="num" style="margin-left:16px;min-width:18px;text-align:right">{n:02d}</span></div>')


def designed_by(col, h=10):
    return (f'<div style="display:flex;align-items:center;gap:10px;font-size:14px;line-height:20px;color:{col}"><span>Designed by</span>'
            f'{F.credit_logo(col, h)}</div>')


def title(text, wide=False):
    return f'<h1 class="t"{" style=max-width:" + str(int(SP(12))) + "px" if wide else ""}>{esc(text)}</h1>'


def lede(text, top=MT, left=None, width=None):
    st = f"top:{top}px"
    if left is not None:
        st += f";left:{left:.0f}px"
    if width is not None:
        st += f";width:{width:.0f}px"
    return f'<p class="lede" style="{st}">{esc(tidy(text))}</p>'


def box(left, top, width, height, inner="", bg=None, cls="panel", extra=""):
    b = f"background:{bg};" if bg else ""
    return (f'<div class="{cls}" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{width:.0f}px;height:{height:.0f}px;{b}{extra}">'
            f'{inner}</div>')


def label(name, sub="", colour=None, subcolour=None, left=24, bottom=24, right=24, size=17):
    c = f"color:{colour};" if colour else ""
    sc = f"color:{subcolour};" if subcolour else ""
    s = f'<div class="cap" style="margin-top:4px;{sc}">{esc(tidy(sub))}</div>' if sub else ""
    return (f'<div class="a" style="left:{left}px;right:{right}px;bottom:{bottom}px;{c}"><div class="lab" style="font-size:{size}px">{esc(tidy(name))}</div>{s}</div>')


def cross(col="#6C6A64", s=16):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 16 16" style="display:block;flex:none"><circle cx="8" cy="8" r="7.25" fill="none" stroke="{col}" stroke-width="1.5"/>'
            f'<path d="M5.5 5.5L10.5 10.5M10.5 5.5L5.5 10.5" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/></svg>')


def tick(col="#1F9D63", s=16):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 16 16" style="display:block;flex:none"><circle cx="8" cy="8" r="7.25" fill="none" stroke="{col}" stroke-width="1.5"/>'
            f'<path d="M4.8 8.2L7 10.4L11.2 5.8" fill="none" stroke="{col}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
