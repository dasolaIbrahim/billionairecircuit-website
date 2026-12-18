"""ARENA Logo Book, Round 2: short, explanation-first, green and black, with a summary grid and a voting sheet.

Design system (apple-taste + unslop pass, see 00_Process/qa/r2_apple_unslop_pass.md):
- 12-column grid, 80 px side margins, 24 px gutter. Titles at y 64, content from 192 to 800, footer 40 from the bottom.
- Display: Archivo Expanded 800 in capitals (client decision); text: Inter Tight. Type ramp 14 / 17 / 20 / 24 / 40 / 56 / display.
- Radii: panels 24, tiles 16, inset wells 8 in with 16 corners. Secondary text #6B6F6C (4.5:1 or better on paper and white).
- Numbers only where they carry meaning: Direction.Option IDs the team can vote with ("4.2").
- No caps eyebrows, no middle-dot meta strings, no monospace labels. Single-sentence captions and ledes carry no period.
- Dark pages = cover, direction openers, closing. Everything else light. Brand colour only green and black.

    python3 r2_book.py
"""
import base64
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r2_tokens as T  # noqa: E402

BR = os.path.abspath(os.path.join(HERE, ".."))
R2 = os.path.join(BR, "04_Directions", "R2")
OUT = os.path.join(BR, "05_Logo_Book", "r2_src")
PDF = os.path.join(BR, "05_Logo_Book", "ARENA_Logo_Book_R2.pdf")
os.makedirs(OUT, exist_ok=True)
shutil.copy(os.path.expanduser("~/.cache/make-logo/fonts/unbounded/Unbounded[wght].ttf"), os.path.join(OUT, "display.ttf"))
shutil.copy(os.path.expanduser("~/.cache/make-logo/fonts/intertight/InterTight[wght].ttf"), os.path.join(OUT, "text.ttf"))

W, H = 1600, 900
ML, MR, MT, MB, G = 80, 80, 64, 100, 24
TOP, BOT = 192, 800  # content area on every page: titles at MT, panels from TOP to BOT, footer below
COL = (W - ML - MR - 11 * G) / 12
PAGE_BG, PANEL, LINE, MUTE = "#F7F7F4", "#FFFFFF", "#E4E4DE", "#6B6F6C"
LOGO_SVG = open(os.path.join(BR, "00_Process", "assets", "prodoktiv-logo-white.svg")).read()


def X(c):
    return ML + (c - 1) * (COL + G)


def SP(n):
    return n * COL + (n - 1) * G


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def tidy(s):
    """Captions, ledes and labels lose a trailing period unless they hold more than one sentence."""
    s = s.strip()
    return s[:-1] if s.endswith(".") and ". " not in s[:-1] and "? " not in s and "! " not in s else s


def logo(colour, h=10):
    s = LOGO_SVG.replace('fill="white"', f'fill="{colour}"')
    return f'<img src="data:image/svg+xml;base64,{base64.b64encode(s.encode()).decode()}" style="height:{h}px;display:block">'


def svgfile(path, maxw=None, maxh=None, recolour=None):
    s = open(path).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    inner = s[s.index(">", s.index("<svg")) + 1:s.rindex("</svg>")]
    root = s[s.index("<svg"):s.index(">", s.index("<svg"))]
    keep = " ".join(m.group(0) for m in re.finditer(r'\b(fill|stroke|stroke-width|stroke-linecap|stroke-linejoin)="[^"]*"', root))
    if keep:  # carry the root's paint (e.g. fill="none" on stroke icons) onto a group
        inner = f"<g {keep}>{inner}</g>"
    if recolour:
        for a, b in recolour.items():
            inner = inner.replace(f'fill="{a}"', f'fill="{b}"')
    w, h = vb[2], vb[3]
    sc = min((maxw or 1e9) / w, (maxh or 1e9) / h)
    return f'<svg viewBox="{" ".join(map(str, vb))}" width="{w*sc:.1f}" height="{h*sc:.1f}" style="display:block">{inner}</svg>'


def img(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


CSS = f"""
@font-face {{ font-family: "D"; src: url("display.ttf"); font-weight: 200 900; }}
@font-face {{ font-family: "T"; src: url("text.ttf"); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
@page {{ size: {W}px {H}px; margin: 0; }}
body {{ font-family: "T"; color: {T.BLACK}; -webkit-font-smoothing: antialiased; }}
section.pg {{ width: {W}px; height: {H}px; position: relative; overflow: hidden; break-after: page; background: {PAGE_BG}; }}
section.dk {{ background: {T.BLACK}; color: {T.CHALK}; }}
.a {{ position: absolute; }}
.panel {{ position: absolute; border-radius: 28px; overflow: hidden; background: {PANEL}; }}
.tile {{ border-radius: 14px; overflow: hidden; background: {PANEL}; position: relative; }}
.disp {{ font-family: "D"; font-weight: 300; letter-spacing: -0.035em; line-height: 1; }}
h1 {{ font-family: "D"; font-weight: 300; font-size: 56px; letter-spacing: -0.035em; line-height: 1.02; }}
.lede {{ font-size: 21px; line-height: 1.45; letter-spacing: -0.005em; }}
p, li {{ font-size: 16px; line-height: 1.5; }}
.small {{ font-size: 13.5px; line-height: 1.45; color: {MUTE}; }}
.dk .small {{ color: #A3A8A5; }}
.id {{ font-family: "D"; font-weight: 400; font-size: 20px; letter-spacing: -0.02em; }}
.center {{ display: flex; align-items: center; justify-content: center; }}
ul.clean {{ list-style: none; }}
ul.clean li {{ padding: 10px 0; border-top: 1px solid {LINE}; }}
.dk ul.clean li {{ border-color: #262A28; }}
"""


class Book:
    def __init__(self):
        self.pages = []

    def add(self, body, dark=False, foot=True, title=""):
        self.pages.append((body, dark, foot, title))
        return len(self.pages)

    def html(self):
        out, n = [], len(self.pages)
        for i, (body, dark, foot, title) in enumerate(self.pages, 1):
            col = "#A3A8A5" if dark else MUTE
            f = ""
            if foot:
                f = (f'<div class="a small" style="left:{ML}px;bottom:36px;color:{col}">ARENA logo directions, round 2</div>'
                     f'<div class="a" style="right:{MR}px;bottom:34px;display:flex;align-items:center;gap:10px;color:{col};font-size:13.5px">'
                     f'<span>Designed by</span>{logo(T.CHALK if dark else T.BLACK, 10)}'
                     f'<span style="margin-left:22px;font-variant-numeric:tabular-nums">{i:02d}</span></div>')
            out.append(f'<section class="pg{" dk" if dark else ""}">{body}{f}</section>')
        return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(out)}</body></html>'


# --------------------------------------------------------------------------------------------- content
DIRS = [
    {"n": 1, "name": "Court Lines", "kind": "Wordmark",
     "say": "ARENA, spelled out in the lines painted on a court.",
     "parts": [("The A", "The shape painted under a basketball hoop. Its crossbar is the free-throw line."),
               ("The E", "Its middle arm floats loose, like a lane line, and it's pitch green."),
               ("The letters", "Every stroke is the same thickness, like court markings.")],
     "why": "It feels calm and fair, like a well-kept court. The A now uses the narrow-top key you picked in round 1 (option 4)."},
    {"n": 2, "name": "Match Day", "kind": "Wordmark",
     "say": "ARENA set big and wide, like a poster for match day.",
     "parts": [("The type", "A wide, heavy letterform you can read from across the street."),
               ("The a", "The round 1 a didn't look like an a. This one is a two-storey a, as in print."),
               ("The full stop", "A square full stop in pitch green. Game on.")],
     "why": "Built for posters, social, tournaments and kit, and it keeps the green you loved."},
    {"n": 3, "name": "Pixel Scoreboard", "kind": "Symbol with a character",
     "say": "A map pin made of scoreboard pixels, with a different face for each status in the app.",
     "parts": [("The pin", "Square pixels, like the scoreboard at a stadium."),
               ("The inner pin", "Its face is a tiny pin that means you are here."),
               ("The poses", "Six faces for six statuses: available, live, booked, full, ask and closed.")],
     "why": "One friendly character can show everything the app needs to say. On older Android phones it swaps the animation for a still."},
    {"n": 4, "name": "Live Pin", "kind": "Symbol",
     "say": "There's a game near you, and it's on right now.",
     "parts": [("The pin", "Where to play. The head is now a stadium shape, a rectangle with round ends, so it doesn't look like any old map pin. This is the only way it's drawn."),
               ("The slot", "The pitch inside, seen from above."),
               ("The green dot", "Someone is playing there right now. It's always green.")],
     "why": "Your favourite from round 1 (page 36), tightened up. It works on its own without the name, and there's a version for every sport."},
    {"n": 5, "name": "Convergence Crest", "kind": "Symbol",
     "say": "A tournament bracket, with four teams, two semi-finals and one winner.",
     "parts": [("The lines", "Teams meet in pairs and the winners' paths join up until one is left."),
               ("The dot", "The winner, in green."),
               ("The tile", "A rounded tile in place of the shield, so it can carry status dots and won't look like a coat of arms.")],
     "why": "You can see the competition in it. Redrawn to read left to right so it can't pass for a national emblem, now in green and black."},
    {"n": 6, "name": "Pin in the A", "kind": "Integrated lockup",
     "say": "The first A helps you find a game. The last A says it's on.",
     "parts": [("First A", "The hole in the middle is a map pin."),
               ("Last A", "Its hole points up like a normal A and holds the live light."),
               ("Alignment", "The round tops poke just above the other letters, so the A's look level with R, E and N.")],
     "why": "We refined your shortlist (1, 3, 4 and 5). The two A's stay different, as we agreed on round 1, page 48."},
    {"n": 7, "name": "Centre Light", "kind": "Symbol",
     "say": "The centre of the pitch, seen from up in the floodlights. Every game kicks off here.",
     "parts": [("The ring", "The centre circle, cut in two by the halfway line, one half for each team."),
               ("The dot", "The centre spot, lit green when the game is on."),
               ("The colours", "Dark green and black with a green dot. The blue is gone.")],
     "why": "The simplest mark here, and the easiest to read tiny in a browser tab. Your option 1, recoloured."},
]


def options_for(n):
    p = lambda *a: os.path.join(R2, *a)
    return {
        1: [("1.1", "With the A from round 1, option 4", p("D1_CourtLines", "wordmark.svg"), None)],
        2: [("2.2", "Archivo Expanded, all lowercase", p("D2_MatchDay", "M2_archivo_expanded_dot.svg"), None)],
        3: [("3.1", "Pixel pin", p("D3_PixelScoreboard", "pose_available.svg"), None)],
        4: [("4.2", "Stadium head with a pitch inside", p("D4_LivePin", "pin_B_stadium_colour.svg"), None)],
        5: [("5.1", "Open bracket", p("D5_ConvergenceCrest", "bracket_colour.svg"), None),
            ("5.2", "In a tile, with the name on top", p("D5_ConvergenceCrest", "lockup_name_on_top.svg"), None)],
        6: [("6.1", "Narrow, pin and pointed A", p("D6_PinInTheA", "opt1.svg"), None),
            ("6.3", "Stadium pin and round pin", p("D6_PinInTheA", "opt3.svg"), None),
            ("6.4", "Stadium pin and pointed A (our pick)", p("D6_PinInTheA", "opt4.svg"), None),
            ("6.5", "Wide, round pin and pointed A", p("D6_PinInTheA", "opt5.svg"), None)],
        7: [("7.1", "Open ring, split by the halfway line", p("D7_CentreLight", "lockup.svg"), None),
            ("7.2", "Solid disc, court lines carved in", p("D7_CentreLight", "solid_lockup.svg"), None)],
    }[n]


def hero_mark(n):
    p = lambda *a: os.path.join(R2, *a)
    return {1: (p("D1_CourtLines", "wordmark_reversed.svg"), 620, 180), 2: (p("D2_MatchDay", "M2_archivo_expanded_reversed_dot.svg"), 620, 170),
            3: (p("D3_PixelScoreboard", "pose_live.svg"), 360, 360), 4: (p("D4_LivePin", "pin_B_stadium_colour.svg"), 360, 360),
            5: (p("D5_ConvergenceCrest", "bracket_reversed.svg"), 400, 400), 6: (p("D6_PinInTheA", "opt4_reversed.svg"), 620, 180),
            7: (p("D7_CentreLight", "mark_colour.svg"), 360, 360)}[n]


RECOL_DARK = {T.BLACK: T.CHALK, T.NIGHT: T.CHALK, "#151515": T.CHALK, T.PITCH: T.LIVE}


# --------------------------------------------------------------------------------------------- pages
def cover(b):
    marks = [os.path.join(R2, f) for f in ["D4_LivePin/pin_B_stadium_black.svg", "D7_CentreLight/mark_black.svg",
                                           "D5_ConvergenceCrest/bracket_black.svg", "D3_PixelScoreboard/pose_available.svg", "D6_PinInTheA/opt4_firstA.svg"]]
    strip = "".join(f'<div class="center" style="width:64px;height:64px">{svgfile(m, 48, 48, {T.BLACK: T.CHALK, "#B8FF2C": T.CHALK})}</div>' for m in marks)
    b.add(f"""
      <div class="a small" style="left:{ML}px;top:{MT}px">Logo directions, round 2</div>
      <div class="a small" style="right:{MR}px;top:{MT}px">December 2026</div>
      <div class="a disp" style="left:{ML-8}px;top:250px;font-size:220px;font-weight:400;color:{T.LIVE};letter-spacing:-0.055em">ARENA</div>
      <div class="a disp" style="left:{ML}px;top:500px;font-size:46px;color:{T.CHALK}">Seven directions, revised with your notes</div>
      <p class="a lede" style="left:{X(9):.0f}px;top:262px;width:{SP(4):.0f}px;color:#C9CCC9">The home of local sport. Find a court near you, see who's playing, book a slot and share the game.</p>
      <div class="a" style="left:{ML}px;bottom:72px;display:flex;align-items:center;gap:10px;color:#A3A8A5;font-size:13.5px"><span>Designed by</span>{logo(T.CHALK, 10)}</div>
      <div class="a" style="right:{MR}px;bottom:58px;display:flex;gap:18px">{strip}</div>""", dark=True, foot=False)


def glance(b):
    rows = ""
    y = 176
    rh = 88
    for d in DIRS:
        opts = options_for(d["n"])
        tiles = ""
        for oid, label, path, _ in opts:
            tiles += (f'<div style="display:flex;align-items:center;gap:14px;min-width:0">'
                      f'<div class="tile center" style="width:120px;height:68px;flex:none">{svgfile(path, 100, 46)}</div>'
                      f'<div style="min-width:0"><div class="id">{oid}</div><div class="small" style="width:118px">{esc(label)}</div></div></div>')
        rows += (f'<div class="a" style="left:{ML}px;right:{MR}px;top:{y}px;height:{rh-10}px;display:flex;align-items:center;gap:28px;border-top:1px solid {LINE}">'
                 f'<div class="disp" style="width:70px;font-size:40px">{d["n"]}</div><div style="width:190px"><div style="font-size:18px;font-weight:600">{esc(d["name"])}</div>'
                 f'<div class="small">{esc(d["kind"])}</div></div><div style="display:flex;gap:26px;flex-wrap:nowrap">{tiles}</div></div>')
        y += rh
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">Every option, at a glance</h1>
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Vote with a number: the direction, then the option, so "4.2". The last page is a voting sheet.</p>{rows}""")


def lede(text, dark=False):
    """The page lede: right column (8 to 12), top aligned with the title."""
    col = "#B9BDBA" if dark else MUTE
    return f'<p class="a lede" style="left:{X(8):.0f}px;top:{MT}px;width:{SP(5):.0f}px;color:{col}">{esc(tidy(text))}</p>'


def title_h1(text, wide=False):
    """Page title. Pages with a lede keep it to columns 1 to 7; pages without one may use the full width."""
    return f'<h1 class="a" style="left:{ML}px;top:{MT}px;max-width:{SP(12 if wide else 7):.0f}px">{esc(text)}</h1>'


def option_label(oid, label):
    return (f'<div class="a" style="left:24px;top:24px;display:flex;gap:12px;align-items:baseline"><span class="id" style="font-size:24px">{oid}</span>'
            f'<span style="font-size:17px;color:{MUTE}">{esc(tidy(label))}</span></div>')


def side_by_side(b, group):
    """Side by side: each lead option as its logo, its name and the one-line explanation of the idea."""
    n = len(group)
    cw = (SP(12) - (n - 1) * G) / n
    cards = ""
    for k, d in enumerate(group):
        if "lock" in d:  # an extra option shown beside its direction's lead (e.g. 7.2)
            lockp, oid, idea = d["lock"], d["id"], d["idea"]
        else:
            bd = os.path.join(R2, "builds", LEAD[d["n"]], "build")
            lockp, oid = os.path.join(bd, "lockup-colour.svg"), LEAD[d["n"]].rsplit("_", 1)[1]
            idea = json.load(open(os.path.join(bd, "build.json")))["idea"]
        left = ML + k * (cw + G)
        # nested radius: the logo well sits 8 in from the 24 card corner, so its corners are 16
        cards += (f'<div class="panel" style="left:{left:.0f}px;top:{TOP}px;width:{cw:.0f}px;height:{BOT - TOP}px">'
                  f'<div class="center" style="position:absolute;left:8px;right:8px;top:8px;height:360px;border-radius:16px;background:{T.CHALK}">'
                  f'{svgfile(lockp, cw * .74, 132)}</div>'
                  f'<div class="a" style="left:24px;right:24px;top:392px">'
                  f'<div style="display:flex;gap:12px;align-items:baseline"><span class="id" style="font-size:24px">{esc(oid)}</span>'
                  f'<span style="font-size:20px;font-weight:600">{esc(d["name"])}</span></div>'
                  f'<p style="font-size:17px;line-height:1.5;margin-top:12px;color:{MUTE}">{esc(tidy(idea))}</p></div></div>')
    b.add(f'{title_h1("Side by side")}{cards}', title="Side by side")


def changes(b, pages):
    items = [("Colours were all over the place", "Now it's green and black: dark green, bright green, black and chalk. Blue, gold and orange are gone.", "Colour"),
             ("Live should always be green; red only for closed", "Live, available and booked are green. Full is amber, ask is grey, and only closed is red. The X is gone.", "Status"),
             ("Convergence Crest and Centre Light needed explaining", "Each direction now starts with a page that explains the idea in plain words.", "Each opener"),
             ("Match Day's lowercase a isn't giving", "One option now: Archivo Expanded in lowercase, with a two-storey a and a green full stop.", "Direction 2"),
             ("Pins per type of court; pin looks like a map pin", "One pin, drawn one way with a stadium-shaped head, and a version for each of seven sports.", "Direction 4"),
             ("Crest looked like a coat of arms; gold isn't ours", "Now a left-to-right bracket in green and black, with ARENA on top.", "Direction 5"),
             ("Different A's; last A looked like a spaceship; letters not level", "We refined 1, 3, 4 and 5. The last A now comes to a point and the letters look level.", "Direction 6"),
             ("More icons, with labels", "32 icons with labels, for sports, amenities, navigation and status.", "Icons"),
             ("Animation on old Android", "A lighter animation that falls back to a still image. We tested it on a simulated budget phone.", "Direction 3")]
    grid = f"display:grid;grid-template-columns:{SP(5):.0f}px 1fr 48px;gap:{G}px;align-items:baseline"
    head = (f'<div style="{grid};padding-bottom:12px;font-size:14px;color:{MUTE}"><span>What you said</span><span>What changed</span>'
            f'<span style="text-align:right">Page</span></div>')
    li = "".join(f'<li style="{grid};padding:14px 0"><span style="font-weight:600">{esc(a)}</span>'
                 f'<span>{esc(tidy(c))}</span><span style="text-align:right;color:{MUTE};font-variant-numeric:tabular-nums">{pages.get(pg, 0):02d}</span></li>' for a, c, pg in items)
    b.add(f"""{title_h1("What you said, what changed", wide=True)}
      <div class="a" style="left:{ML}px;right:{MR}px;top:{TOP}px">{head}<ul class="clean">{li}</ul></div>""")


def colour(b):
    sw = [("Black", T.BLACK, T.CHALK), ("Dark green", T.NIGHT, T.CHALK), ("Pitch green", T.PITCH, T.CHALK),
          ("Live green", T.LIVE, T.BLACK), ("Chalk", T.CHALK, T.BLACK), ("Mint", T.MINT, T.BLACK)]
    html = title_h1("Green and black")
    full, half = BOT - TOP, (BOT - TOP - 2 * G) / 3
    pos = [(1, TOP, 5, full), (6, TOP, 4, 2 * half + G), (10, TOP, 3, half), (10, TOP + half + G, 3, half),
           (6, TOP + 2 * (half + G), 2, half), (8, TOP + 2 * (half + G), 2, half)]
    for (name, hexc, txt), (c, top, span, hgt) in zip(sw, pos):
        border = f"box-shadow:inset 0 0 0 1px {LINE};" if hexc in (T.CHALK, T.MINT) else ""
        html += (f'<div class="panel" style="left:{X(c):.0f}px;top:{top:.0f}px;width:{SP(span):.0f}px;height:{hgt:.0f}px;background:{hexc};{border}">'
                 f'<div class="a" style="left:24px;bottom:24px;color:{txt}"><div style="font-size:17px;font-weight:600">{name}</div>'
                 f'<div style="font-size:14px;opacity:.8;margin-top:4px;font-variant-numeric:tabular-nums">{hexc}</div></div></div>')
    icon = svgfile(os.path.join(R2, "D4_LivePin", "pin_B_stadium_appicon.svg"), 128, 128)
    html += (f'<div class="panel center" style="left:{X(10):.0f}px;top:{TOP + 2 * (half + G):.0f}px;width:{SP(3):.0f}px;height:{half:.0f}px;background:{PANEL}">'
             f'<div style="border-radius:29px;overflow:hidden">{icon}</div></div>')
    b.add(html, title="Colour")


def status(b):
    rows = ""
    for i, (key, label, fill, g, outline, meaning) in enumerate(T.STATUS):
        # light and dark versions side by side, then the label: the pair reads as one unit
        rows += (f'<div style="display:flex;align-items:center;gap:16px;padding:16px 0;border-top:1px solid {LINE}">{T.badge(key, 64)}'
                 f'<div style="display:flex;background:{T.BLACK};padding:10px;border-radius:16px">{T.badge(key, 44)}</div>'
                 f'<div style="flex:1;margin-left:16px"><div style="font-size:24px;font-weight:600">{label}</div><div style="font-size:17px;color:{MUTE};margin-top:4px">{esc(meaning)}</div></div></div>')
    b.add(f"""{title_h1("The six statuses")}
      {lede("Green means you can go and play. Red means the arena is closed. The others look clearly different, and each one has a symbol, so it works without colour.")}
      <div class="a" style="left:{ML}px;top:{TOP}px;width:{SP(12):.0f}px">{rows}</div>
""", title="Status")


def opener(b, d):
    path, mw, mh = hero_mark(d["n"])
    parts = "".join(f'<li style="display:grid;grid-template-columns:160px 1fr;gap:{G}px"><span style="font-weight:600;color:{T.CHALK}">{esc(a)}</span><span>{esc(tidy(c))}</span></li>' for a, c in d["parts"])
    return b.add(f"""
      <div class="a disp" style="left:{ML - 4}px;top:{MT - 12}px;font-size:200px;color:{T.LIVE};line-height:1">{d["n"]}</div>
      <div class="a" style="left:{ML}px;top:288px;font-size:14px;color:#A3A8A5">{esc(d["kind"])}</div>
      <div class="a disp" style="left:{ML}px;top:312px;font-size:56px;color:{T.CHALK};white-space:nowrap">{esc(d["name"])}</div>
      <p class="a" style="left:{ML}px;top:392px;width:{SP(6):.0f}px;color:{T.CHALK};font-size:24px;line-height:1.35">{esc(tidy(d["say"]))}</p>
      <ul class="clean a" style="left:{ML}px;top:504px;width:{SP(6):.0f}px;color:#C9CCC9">{parts}</ul>
      <p class="a" style="left:{ML}px;bottom:{H - BOT}px;width:{SP(6):.0f}px;font-size:17px;line-height:1.5;color:#A3A8A5">{esc(tidy(d["why"]))}</p>
      <div class="panel center" style="left:{X(9):.0f}px;top:{MT}px;width:{SP(4):.0f}px;height:{BOT - MT}px;background:#151716">
        {svgfile(path, min(mw, SP(4) * .8), mh, RECOL_DARK)}</div>""", dark=True)


def option_page(b, d, extra=""):
    opts = options_for(d["n"])
    n = len(opts)
    cols = 2 if n in (2, 4) else (3 if n >= 3 else 1)
    rows_ = (n + cols - 1) // cols
    top, hgt = TOP, BOT - TOP
    th = (hgt - (rows_ - 1) * G) / rows_
    tw = (SP(12) - (cols - 1) * G) / cols
    html = title_h1(f'The {d["name"]} options')
    for i, (oid, label, path, _) in enumerate(opts):
        r, c = divmod(i, cols)
        left, tp = ML + c * (tw + G), top + r * (th + G)
        html += (f'<div class="panel center" style="left:{left:.0f}px;top:{tp:.0f}px;width:{tw:.0f}px;height:{th:.0f}px">'
                 f'{svgfile(path, tw * .72, th * .52)}{option_label(oid, label)}</div>')
    b.add(html + extra, title=d["name"])


def court_lines_page(b):
    p = lambda f: os.path.join(R2, "D1_CourtLines", f)
    h1 = 384
    b.add(f"""{title_h1("The Court Lines option")}
      <div class="panel center" style="left:{ML}px;top:{TOP}px;width:{SP(8):.0f}px;height:{h1}px">{svgfile(p("wordmark.svg"), 720, 170)}
        {option_label("1.1", "On chalk")}</div>
      <div class="panel center" style="left:{X(9):.0f}px;top:{TOP}px;width:{SP(4):.0f}px;height:{h1}px;background:{T.NIGHT}">{svgfile(p("A.svg"), 200, 220, {T.BLACK: T.CHALK})}</div>
      <div class="panel center" style="left:{ML}px;top:{TOP + h1 + G}px;width:{SP(12):.0f}px;height:{BOT - TOP - h1 - G}px;background:{T.BLACK}">{svgfile(p("wordmark_reversed.svg"), 560, 120)}</div>""", title="Court Lines")


def match_day_page(b):
    """Match Day has one option: 2.2, Archivo Expanded in lowercase with the green full stop."""
    p = lambda f: os.path.join(R2, "D2_MatchDay", f)
    h1 = 384
    b.add(f"""{title_h1("The Match Day option")}
      {lede("One option: Archivo Expanded in lowercase, with a two-storey a and a square full stop in pitch green.")}
      <div class="panel center" style="left:{ML}px;top:{TOP}px;width:{SP(12):.0f}px;height:{h1}px">{svgfile(p("M2_archivo_expanded_dot.svg"), SP(12) * .62, 190)}
        {option_label("2.2", "Archivo Expanded, all lowercase")}</div>
      <div class="panel center" style="left:{ML}px;top:{TOP + h1 + G}px;width:{SP(12):.0f}px;height:{BOT - TOP - h1 - G}px;background:{T.BLACK}">{svgfile(p("M2_archivo_expanded_reversed_dot.svg"), SP(12) * .4, 110)}</div>""", title="Match Day")


def pixel_page(b):
    p = lambda f: os.path.join(R2, "D3_PixelScoreboard", f)
    poses = [("available", "Available"), ("live", "Live"), ("booked", "Booked"), ("full", "Full"), ("ask", "Ask"), ("closed", "Closed")]
    tiles = "".join(f'<div class="tile center" style="flex:1;height:152px;background:{T.BLACK};flex-direction:column;gap:12px">{svgfile(p("pose_" + k + ".svg"), 80, 84)}'
                    f'<span style="color:{T.CHALK};font-size:14px">{n}</span></div>' for k, n in poses)
    frames = [os.path.join(BR, "06_Brand_Elements", "motion", "test_renders", f"lowend_android_f{n}.png") for n in ("03", "07", "11", "20", "44")]
    motion = "".join(f'<div class="tile" style="flex:1;background:{T.BLACK}"><img src="{img(f)}" style="width:100%;height:100%;object-fit:contain;display:block"></div>' for f in frames if os.path.exists(f))
    h1 = 248
    b.add(f"""{title_h1("One pixel pin, six statuses")}
      <div class="panel" style="left:{ML}px;top:{TOP}px;width:{SP(12):.0f}px;height:{h1}px;padding:72px 24px 24px;display:flex;gap:16px;align-items:flex-end">
        <span class="a id" style="left:24px;top:24px;font-size:24px">3.1</span>{tiles}</div>
      <div class="panel" style="left:{ML}px;top:{TOP + h1 + G}px;width:{SP(7):.0f}px;height:{BOT - TOP - h1 - G}px;padding:24px;display:flex;gap:16px">{motion}</div>
      <div class="panel center" style="left:{X(8):.0f}px;top:{TOP + h1 + G}px;width:{SP(5):.0f}px;height:{BOT - TOP - h1 - G}px;background:{T.BLACK}"><div style="border-radius:45px;overflow:hidden;box-shadow:0 0 0 1px #2A2E2C">{svgfile(p("appicon.svg"), 200, 200)}</div></div>""", title="Pixel Scoreboard")


def live_pin_pages(b):
    p = lambda f: os.path.join(R2, "D4_LivePin", f)
    b.add(f"""{title_h1("The pin")}
      {lede("One pin, drawn one way: a stadium-shaped head with the pitch inside. It's the same pin in the app icon, on the map and for every sport.")}
      <div class="panel center" style="left:{ML}px;top:{TOP}px;width:{SP(7):.0f}px;height:{BOT - TOP}px">{svgfile(p("pin_B_stadium_black.svg"), 360, 400)}</div>
      <div class="panel center" style="left:{X(8):.0f}px;top:{TOP}px;width:{SP(5):.0f}px;height:{BOT - TOP}px;background:{T.MINT}"><div style="border-radius:62px;overflow:hidden">{svgfile(p("pin_B_stadium_appicon.svg"), 270, 270)}</div></div>""", title="Live Pin")
    P2 = os.path.join(BR, "06_Brand_Elements", "icons", "pins_by_sport")
    sports = [("football", "Football (5-a-side)"), ("basketball", "Basketball"), ("tennis", "Tennis"), ("volleyball", "Volleyball"),
              ("padel", "Padel"), ("track", "Track and field"), ("swimming", "Swimming")]
    ch = (BOT - TOP - G) / 2
    cards = "".join(f'<div class="tile center" style="height:{ch:.0f}px;flex-direction:column;gap:20px;background:{PANEL}">{svgfile(os.path.join(P2, f"pin_{s}_night.svg"), 120, 130)}'
                    f'<span style="font-size:17px;font-weight:600">{n}</span></div>' for s, n in sports)
    cards += (f'<div class="tile" style="height:{ch:.0f}px;background:{T.NIGHT};color:{T.CHALK};padding:24px;display:flex;flex-direction:column;justify-content:flex-end">'
              f'<div style="font-size:17px;font-weight:600">Add a sport</div><div style="font-size:14px;line-height:1.45;color:#C9CCC9;margin-top:8px">Same pin, new court inside. Please check the list and tell us what’s missing.</div></div>')
    b.add(f"""{title_h1("A pin for every court")}
      {lede("Same pin, with each court drawn inside it from above. The list comes from your brief and our call.")}
      <div class="a" style="left:{ML}px;right:{MR}px;top:{TOP}px;display:grid;grid-template-columns:repeat(4,1fr);gap:{G}px">{cards}</div>""", title="Live Pin")


def a_system(b):
    p = lambda *f: os.path.join(R2, *f)
    cols = [("Court Lines", p("D1_CourtLines", "A.svg"), "The flat-top key. Only Court Lines has it."),
            ("Match Day", p("D2_MatchDay", "M2_archivo_expanded.svg"), "The two-storey a from 2.2. Only Match Day has it."),
            ("Pin in the A, first", p("D6_PinInTheA", "opt4_firstA.svg"), "The stadium pin, the same one the Live Pin icon (4.2) uses."),
            ("Pin in the A, last", p("D6_PinInTheA", "opt4_lastA.svg"), "The pointed A with the live light.")]
    html = f'<h1 class="a" style="left:{ML}px;top:{MT}px">The A\'s, side by side</h1>'
    html += f'<p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">We’d share one pin, the stadium pin, across everything, and let each wordmark keep its own A.</p>'
    tw = (SP(12) - 3 * G) / 4
    for i, (n, f, note) in enumerate(cols):
        left = ML + i * (tw + G)
        inner = svgfile(f, tw * .6, 240) if i != 1 else svgfile(f, tw * .9, 120)
        html += (f'<div class="panel center" style="left:{left:.0f}px;top:176px;width:{tw:.0f}px;height:430px">{inner}</div>'
                 f'<div class="a" style="left:{left:.0f}px;top:626px;width:{tw:.0f}px"><div style="font-size:18px;font-weight:600">{esc(n)}</div><p class="small" style="margin-top:6px">{esc(note)}</p></div>')
    b.add(html, title="A-system")


def phones(b):
    ic = lambda s: f'<div style="width:{s}px;height:{s}px;border-radius:{s*.23:.0f}px;overflow:hidden;flex:none">{svgfile(os.path.join(R2, "D4_LivePin", "pin_B_stadium_appicon.svg"), s, s)}</div>'
    def note(title, body, key, dark=True):
        bg = "rgba(255,255,255,.16)" if dark else "#fff"
        fg = T.CHALK if dark else T.BLACK
        return (f'<div style="display:flex;gap:12px;align-items:flex-start;background:{bg};border-radius:20px;padding:12px 14px;color:{fg};margin-bottom:8px">{ic(36)}'
                f'<div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:12px;opacity:.8"><span>ARENA</span><span>now</span></div>'
                f'<div style="display:flex;gap:6px;align-items:center;margin-top:2px"><span style="flex:none">{T.badge(key, 16)}</span><b style="font-size:14px">{esc(title)}</b></div>'
                f'<div style="font-size:13px;opacity:.9;margin-top:2px;line-height:1.35">{esc(body)}</div></div></div>')
    pw, ph = 280, 552
    ios = (f'<div style="width:{pw}px;height:{ph}px;border-radius:48px;background:{T.BLACK};padding:10px;flex:none">'
           f'<div style="width:100%;height:100%;border-radius:38px;background:linear-gradient(180deg,{T.NIGHT},#08211A);padding:24px 12px;position:relative;color:{T.CHALK}">'
           f'<div style="text-align:center;font-size:14px;opacity:.85;margin-top:24px">Friday 18 December</div>'
           f'<div class="disp" style="text-align:center;font-size:72px;margin:4px 0 32px">9:41</div>'
           f'{note("Live now", "8 people are playing 5-a-side at Legends Court, 2.1 km away.", "live")}'
           f'{note("Booked", "Thursday, 7 pm, Pitch 2. See you there.", "booked")}</div></div>')
    android = (f'<div style="width:{pw}px;height:{ph}px;border-radius:40px;background:{T.BLACK};padding:10px;flex:none">'
               f'<div style="width:100%;height:100%;border-radius:30px;background:#E9ECEA;padding:40px 12px;position:relative">'
               f'<div style="background:#fff;border-radius:24px;padding:16px">'
               f'<div style="display:flex;align-items:center;gap:8px;font-size:12px;color:#3F4441"><span style="width:20px;height:20px;border-radius:50%;background:{T.NIGHT};display:flex;align-items:center;justify-content:center">'
               f'{svgfile(os.path.join(R2, "D4_LivePin", "pin_B_stadium_black.svg"), 12, 12, {T.BLACK: T.CHALK})}</span>ARENA<span style="opacity:.7">now</span></div>'
               f'<div style="display:flex;gap:12px;margin-top:8px;align-items:center"><div style="flex:1"><div style="display:flex;gap:6px;align-items:center">{T.badge("full", 16)}<b style="font-size:14px">Full tonight</b></div>'
               f'<div style="font-size:13px;color:#3F4441;margin-top:4px;line-height:1.35">Legends Court is fully booked. Try Ilupeju Arena, 3.4 km away.</div></div>{ic(40)}</div></div>'
               f'<div style="background:#fff;border-radius:24px;padding:16px;margin-top:8px;font-size:13px;color:#3F4441;display:flex;gap:8px;align-items:center">{T.badge("closed", 16)}<b style="color:{T.BLACK}">Closed today</b> Unity Courts</div></div></div>')
    cap = lambda t, dark=False: f'<div style="width:176px;font-size:14px;line-height:1.45;color:{MUTE}">{esc(tidy(t))}</div>'
    b.add(f"""{title_h1("In your notifications")}
      {lede("Notifications carry the app icon and the same status symbols as the app. This uses the Live Pin icon (4.2). Any direction you pick drops in the same way.")}
      <div class="panel center" style="left:{ML}px;top:{TOP}px;width:{SP(6):.0f}px;height:{BOT - TOP}px;background:{T.MINT};gap:32px">{ios}
        {cap("On an iPhone: the full-colour icon, and the status symbol next to the title.")}</div>
      <div class="panel center" style="left:{X(7):.0f}px;top:{TOP}px;width:{SP(6):.0f}px;height:{BOT - TOP}px;gap:32px">{android}
        {cap("On Android: a one-colour small icon, which Android requires, and the full icon on the right.")}</div>""", title="Notifications")


def icon_page(b):
    man = json.load(open(os.path.join(BR, "06_Brand_Elements", "icons", "icons.json")))
    groups = [("sports", "Sports"), ("amenities", "Amenities"), ("navigation", "Navigation"), ("status", "Status")]
    html = title_h1("Icons and their labels")
    html += lede("Each sport is drawn as its court, seen from above, and every icon uses the same rounded strokes.")
    y = TOP
    for gk, gn in groups:
        items = [m for m in man if m["group"] == gk]
        cells = ""
        for m in items:
            f = os.path.join(BR, "06_Brand_Elements", "icons", m["file"])
            s = open(f).read().replace("currentColor", T.BLACK)
            tmp = os.path.join(OUT, "_icon.svg")
            open(tmp, "w").write(s)
            cells += (f'<div style="width:120px;display:flex;flex-direction:column;align-items:center;gap:8px">{svgfile(tmp, 40, 40)}'
                      f'<span style="font-size:14px;text-align:center;line-height:1.3;color:{MUTE}">{esc(m["label"])}</span></div>')
        html += (f'<div class="a" style="left:{ML}px;right:{MR}px;top:{y}px;display:flex;gap:0;align-items:flex-start;border-top:1px solid {LINE};padding-top:20px">'
                 f'<div style="width:{SP(2):.0f}px;font-size:17px;font-weight:600;flex:none">{gn}</div><div style="display:flex;flex-wrap:wrap;gap:16px 0">{cells}</div></div>')
        y += 144
    b.add(html, title="Icons")


def vote(b):
    qs = [("Which direction?", "1 Court Lines · 2 Match Day · 3 Pixel Scoreboard · 4 Live Pin · 5 Convergence Crest · 6 Pin in the A · 7 Centre Light"),
          ("And which option?", "Write the number, for example 6.4"),
          ("Match Day with a full stop?", "With · Without"),
          ("Which Live Pin shape?", "4.1 Round head · 4.2 Stadium head · 4.3 Open bowl"),
          ("Which colour for full?", "A Amber · B Tangerine · C Sun"),
          ("Convergence Crest colours?", "Green and black (recommended) · Something else: ______"),
          ("Is the sports list right?", "Football, basketball, tennis, volleyball, padel, track and field, swimming · Add: ______"),
          ("Pin in the A: same or different A's?", "Different (agreed) · Same")]
    rows = "".join(f'<li style="display:grid;grid-template-columns:28px {SP(4):.0f}px 1fr;gap:18px;align-items:baseline">'
                   f'<span style="width:20px;height:20px;border:1.5px solid {T.BLACK};border-radius:5px;display:inline-block;transform:translateY(3px)"></span>'
                   f'<span style="font-weight:600">{i}. {esc(q)}</span><span>{esc(o).replace(" · ", "&nbsp;&nbsp;/&nbsp;&nbsp;")}</span></li>' for i, (q, o) in enumerate(qs, 1))
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">Your vote</h1>
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Eight questions you can paste straight into a poll. Tick one answer on each line.</p>
      <ul class="clean a" style="left:{ML}px;width:{SP(8):.0f}px;top:180px">{rows}</ul>
      <div class="panel" style="left:{X(10)-12:.0f}px;top:180px;width:{SP(3)+12:.0f}px;height:{H-180-MB-20}px;background:{T.NIGHT};color:{T.CHALK};padding:28px">
        <div style="font-size:15px;color:#C9CCC9">What we'd pick</div>
        <div class="disp" style="font-size:38px;margin-top:14px;color:{T.LIVE}">6.4 + 4.2</div>
        <p style="margin-top:16px;color:#DCE0DD">Pin in the A for the wordmark, and the Live Pin stadium head for the app icon and map pins. Both use the same pin, so they belong together. The word says find a game and it's on, and the icon says it in one shape.</p>
        <div class="a" style="left:28px;bottom:28px;border-radius:30px;overflow:hidden">{svgfile(os.path.join(R2, "D4_LivePin", "pin_B_stadium_appicon.svg"), 120, 120)}</div></div>""", title="Vote")


def thanks(b):
    b.add(f"""
      <div class="a small" style="left:{ML}px;top:{MT}px">Logo directions, round 2</div>
      <div class="a disp" style="left:{ML-8}px;top:250px;font-size:200px;font-weight:400;color:{T.LIVE};letter-spacing:-0.055em">Thank you</div>
      <div class="a disp" style="left:{ML}px;top:480px;font-size:46px;color:{T.CHALK}">Your vote picks the final direction.</div>
      <p class="a lede" style="left:{X(9):.0f}px;top:{MT+60}px;width:{SP(4):.0f}px;color:#C9CCC9">Once you've voted, we'll package the winning direction with its colours, type, icons, status system and app assets in every size.</p>
      <div class="a" style="left:{ML}px;bottom:72px;display:flex;align-items:center;gap:10px;color:#A3A8A5;font-size:13.5px"><span>Designed by</span>{logo(T.CHALK, 10)}</div>""", dark=True, foot=False)


def main():
    b = Book()
    cover(b)
    glance(b)
    chg_idx = len(b.pages); b.add("")  # placeholder, filled once page numbers are known
    pages = {}
    pages["Colour"] = len(b.pages) + 1; colour(b)
    pages["Status"] = len(b.pages) + 1; status(b)
    for d in DIRS:
        pages[f"Direction {d['n']}"] = opener(b, d)
        if d["n"] == 1:
            court_lines_page(b)
        elif d["n"] == 2:
            match_day_page(b)
        elif d["n"] == 3:
            pixel_page(b)
        elif d["n"] == 4:
            live_pin_pages(b)
        else:
            option_page(b, d)
    pages["Each opener"] = pages["Direction 1"]
    pages["A-system"] = len(b.pages) + 1; a_system(b)
    pages["Notifications"] = len(b.pages) + 1; phones(b)
    pages["Icons"] = len(b.pages) + 1; icon_page(b)
    pages["Vote"] = len(b.pages) + 1; vote(b)
    thanks(b)
    tmp = Book(); changes(tmp, pages)
    b.pages[chg_idx] = tmp.pages[0]
    # Match Day dot page reference
    html = b.html().replace("{dotpage}", str(pages["Direction 2"] + 2))
    open(os.path.join(OUT, "r2.html"), "w").write(html)
    subprocess.run(["node", os.path.join(HERE, "print_pages.mjs"), os.path.join(OUT, "r2.html")], check=True)
    shutil.copy(os.path.join(OUT, "r2.pdf"), PDF)
    json.dump(pages, open(os.path.join(OUT, "pages.json"), "w"), indent=1)
    print("wrote", PDF, len(b.pages), "pages")


if __name__ == "__main__":
    main()


LEAD = {1: "D1_CourtLines_1.1", 2: "D2_MatchDay_2.2", 3: "D3_PixelScoreboard_3.1", 4: "D4_LivePin_4.2",
        5: "D5_ConvergenceCrest_5.1", 6: "D6_PinInTheA_6.4", 7: "D7_CentreLight_7.1"}


def _badge_anchor(mark, mw, mh, badge=44, inset=8):
    """Where the status badge sits so it is layered on the mark: find the mark's top-right-most inked point
    (rasterised), then step inward so the badge overlaps the ink and its ring knocks into the shape."""
    import io, cairosvg
    from PIL import Image
    k = 4
    png = cairosvg.svg2png(url=mark, output_width=round(mw * k), output_height=round(mh * k))
    a = Image.open(io.BytesIO(png)).convert("RGBA").getchannel("A")
    W, H_ = a.size
    px = a.load()
    best = None
    for y in range(0, H_, 2):
        for x in range(W - 1, -1, -2):
            if px[x, y] > 128:
                if best is None or x - 2 * y > best[0] - 2 * best[1]:
                    best = (x, y)
                break
    cx, cy = best[0] / k - inset, best[1] / k + inset
    return f"left:{cx - badge / 2:.1f}px;top:{cy - badge / 2:.1f}px"


def status_page(b, d):
    """The lead mark carrying all six statuses, on light and on dark. The mark never changes colour; only the
    badge does. The badge sits on the mark's shoulder with a knock-out ring in the tile's colour."""
    mark = os.path.join(R2, "builds", LEAD[d["n"]], "build", "mark.svg")
    tw = (SP(12) - 5 * G) / 6
    # layered on the mark: the badge's centre sits inside the mark's outline (80% across, 12% down its ink box),
    # and its ring (the tile's colour) knocks it into the mark, as in round 1
    _vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', open(mark).read()).group(1).split()]
    _sc = 112 / max(_vb[2], _vb[3])
    _mw, _mh = _vb[2] * _sc, _vb[3] * _sc
    # as in round 1 (system_sheet.py): the badge's centre sits on the top-right corner of the mark's box, nudged in
    # by 0.35 of its radius, like a notification badge on an app icon; its ring knocks it into the mark
    _r = 22
    pos = f"left:{_mw - .35 * _r - _r:.1f}px;top:{.35 * _r - _r:.1f}px"
    body = lambda ink: svgfile(mark, 112, 112, {"#151515": ink})
    if d["n"] == 4:  # Live Pin: the status badge takes the place of its own live dot, inside the dot's cut-out
        col = os.path.join(R2, "builds", LEAD[4], "build", "mark-colour.svg")
        src = open(col).read()
        base = re.findall(r'<path fill="[^"]*" d="([^"]*)"', src)[0]
        vb = re.search(r'viewBox="([^"]+)"', src).group(1)
        tmp = os.path.join(OUT, "_pin_base.svg")
        open(tmp, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><path fill="#151515" d="{base}"/></svg>')
        x0, y0, w, h = map(float, vb.split())
        sc = 112 / max(w, h)
        pos = f"left:{(40.5 - x0) * sc - 22:.1f}px;top:{(5.5 - y0) * sc - 22:.1f}px"
        body = lambda ink: svgfile(tmp, 112, 112, {"#151515": ink})

    th = (BOT - TOP - G) / 2

    def row(top, bg, ink, label):
        cells = ""
        for i, (key, name, fill, g, outline, meaning) in enumerate(T.STATUS):
            left = ML + i * (tw + G)
            sub = MUTE if bg == PANEL else "#A3A8A5"
            cells += (f'<div class="tile" style="position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{tw:.0f}px;height:{th:.0f}px;background:{bg}">'
                      f'<div class="center" style="position:absolute;left:0;right:0;top:40px;height:152px">'
                      f'<div style="position:relative">{body(ink)}'
                      f'<div style="position:absolute;{pos}">{T.badge(key, 44, ring=bg)}</div></div></div>'
                      f'<div style="position:absolute;left:20px;right:20px;bottom:20px;color:{ink if bg != PANEL else T.BLACK}">'
                      f'<div style="font-size:17px;font-weight:600">{esc(name)}</div><div style="font-size:14px;line-height:1.4;margin-top:2px;color:{sub}">{esc(meaning)}</div></div></div>')
        return cells

    b.add(f"""{title_h1(f'{d["name"]} with the six statuses')}
      {lede("The mark stays the same. Only the badge on its shoulder changes, so the logo never turns red or grey.")}
      {row(TOP, PANEL, T.BLACK, "light")}{row(TOP + th + G, T.BLACK, T.CHALK, "dark")}""", title=d["name"])


CENTRE_LIGHT_SOLID = {"n": 7, "name": "Centre Light", "id": "7.2", "lock": os.path.join(R2, "D7_CentreLight", "solid_lockup.svg"),
                      "idea": "The centre of the pitch as a solid disc, with the centre circle and halfway line carved in like painted lines. The spot lights green when a game is on."}


STREET = os.path.join(BR, "08_Mockups", "R2", "posters")


def street_page(b, d, ks=(1, 2), title=None, text=None):
    """Two launch posters for the direction, shown in the street, as if it were already ARENA's brand."""
    import io
    from PIL import Image
    key = LEAD[d["n"]].rsplit("_", 1)[0]
    pw = SP(6)
    cells = ""
    for i, k in enumerate(ks, 1):
        im = Image.open(os.path.join(STREET, f"{key}_street_{k}.jpg")).convert("RGB")
        im.thumbnail((int(pw * 2), int((BOT - TOP) * 2)))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=86)
        uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        cells += (f'<div class="panel" style="left:{X(1 + 6 * (i - 1)):.0f}px;top:{TOP}px;width:{pw:.0f}px;height:{BOT - TOP}px;background:{T.BLACK}">'
                  f'<img src="{uri}" style="width:100%;height:100%;object-fit:cover;display:block"></div>')
    title = title or f'{d["name"]} on the street'
    text = text or f"Two launch posters for Lagos, made as if {d['name']} were already ARENA's brand: its logo, app icon, colours and status badges"
    b.add(f"""{title_h1(title)}
      {lede(text)}
      {cells}""", title=d["name"])


def photo_credits(b):
    """Every photo in the deck's posters and mockups, with its photographer, licence and source."""
    cr = json.load(open(os.path.join(STREET, "photos", "credits.json")))["items"]
    rows = [(c["creator"], c["used_in"].replace(" (every direction)", ", and the use pages"), c["licence"], c["source"].replace("https://", "")) for c in cr]
    rows.append(("Aaron Burden", "The use pages", "CC0 1.0", "stocksnap.io/photo/basketball-court-1ZOXD2YD1H"))
    grid = f"display:grid;grid-template-columns:{SP(3):.0f}px {SP(4):.0f}px {SP(2):.0f}px 1fr;gap:{G}px;align-items:baseline"
    head = (f'<div style="{grid};padding-bottom:12px;font-size:14px;color:{MUTE}"><span>Photographer</span><span>Where</span>'
            f'<span>Licence</span><span>Source</span></div>')
    li = "".join(f'<li style="{grid};padding:11px 0;font-size:17px"><span style="font-weight:600">{esc(a)}</span><span>{esc(u)}</span>'
                 f'<span>{esc(l)}</span><span style="color:{MUTE};font-size:14px">{esc(s)}</span></li>' for a, u, l, s in rows)
    b.add(f"""{title_h1("Photo credits")}
      {lede("Unsplash photos are used under the Unsplash License, with thanks to each photographer. StockSnap photos are CC0.")}
      <div class="a" style="left:{ML}px;right:{MR}px;top:{TOP}px">{head}<ul class="clean">{li}</ul></div>""", title="Photo credits")
