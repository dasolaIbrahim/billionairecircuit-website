"""ARENA Logo Book, Round 2: short, explanation-first, green and black, with a summary grid and a voting sheet.

Design system (from the installed skills + the five layout references):
- 12-column grid, unequal margins (left 80, right 72, top 64, bottom 88), 24 px gutter, 8 px baseline.
- Display: Unbounded, light weights, oversized; text: Inter Tight. Two radii only (28 panels, 14 tiles).
- Numbers only where they carry meaning: Direction.Option IDs the team can vote with ("4.2").
- No caps eyebrows, no middle-dot meta strings, no monospace labels. Sentence case everywhere.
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
ML, MR, MT, MB, G = 80, 72, 64, 88, 24
COL = (W - ML - MR - 11 * G) / 12
PAGE_BG, PANEL, LINE, MUTE = "#F7F7F4", "#FFFFFF", "#E4E4DE", "#6B6F6C"
LOGO_SVG = open(os.path.join(BR, "00_Process", "assets", "prodoktiv-logo-white.svg")).read()


def X(c):
    return ML + (c - 1) * (COL + G)


def SP(n):
    return n * COL + (n - 1) * G


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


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
     "say": "ARENA, written with the lines painted on a court.",
     "parts": [("The A", "The trapezoid key under a basketball hoop; its crossbar is the free-throw line."),
               ("The E", "Its middle arm floats free, like a painted lane line, in pitch green."),
               ("The letters", "One line weight throughout, like court markings.")],
     "why": "Precise and calm: it says organised, fair, effortless. The A now uses the narrow-top key you picked (round 1, option 4)."},
    {"n": 2, "name": "Match Day", "kind": "Wordmark",
     "say": "ARENA set like a match-day poster: wide, loud and friendly.",
     "parts": [("The type", "An extended, very heavy face that reads from across a street."),
               ("The a", "Round 1's a didn't read as an a. Five new options, four with the double-storey a."),
               ("The full stop", "Optional. Shown with and without, in pitch green.")],
     "why": "The poster voice for social, tournaments and kit. Keeps the green you loved."},
    {"n": 3, "name": "Pixel Scoreboard", "kind": "Symbol with a character",
     "say": "A location pin drawn in scoreboard pixels, with a face for every app status.",
     "parts": [("The pin", "Square pixels, like a stadium LED board."),
               ("The inner pin", "Its face is a smaller pin: you are here."),
               ("The poses", "Six faces, one per status: available, live, booked, full, ask, closed.")],
     "why": "Friendly and systemised: one character can carry every state of the app. The animation now has a static fallback for older Android phones."},
    {"n": 4, "name": "Live Pin", "kind": "Symbol",
     "say": "There's a game near you, and it's on right now.",
     "parts": [("The pin", "Where to play. Its head is now a stadium (the shape geometry calls a stadium), so it isn't a generic map pin."),
               ("The slot", "The pitch inside, seen from above."),
               ("The green dot", "Live: people are playing there now. Always green.")],
     "why": "Your preferred option (round 1, page 36), refined. It works alone, without the word, and gets a version for every sport."},
    {"n": 5, "name": "Convergence Crest", "kind": "Symbol",
     "say": "A tournament bracket: four teams, two semi-finals, one winner.",
     "parts": [("The lines", "Teams meet in pairs; the losers drop out; the paths converge."),
               ("The dot", "The winner, in green."),
               ("The tile", "A rounded tile, not a shield, so it can hold status dots without looking like a coat of arms.")],
     "why": "Competition made visible. Redrawn left to right so it can't read as a national emblem, and recoloured green and black."},
    {"n": 6, "name": "Pin in the A", "kind": "Integrated lockup",
     "say": "Find it, then it's on: the whole app in one word.",
     "parts": [("First A", "Its counter is a location pin (find)."),
               ("Last A", "Its counter points up like an A's apex and holds the live light (play)."),
               ("Alignment", "The round tops now overshoot the cap line, so the A's sit level with R, E and N.")],
     "why": "Your shortlist (1, 3, 4, 5), refined. The two A's are different, as agreed on round 1, page 48."},
    {"n": 7, "name": "Centre Light", "kind": "Symbol",
     "say": "The centre of the pitch, seen from the floodlights: where every game starts.",
     "parts": [("The ring", "The centre circle, split by the halfway line into two halves: two teams."),
               ("The dot", "The centre spot, lit green: the game is on."),
               ("The colours", "Dark green and black, with the green dot (no more blue).")],
     "why": "The simplest mark in the set and the strongest at favicon size. Your option 1, recoloured."},
]


def options_for(n):
    p = lambda *a: os.path.join(R2, *a)
    return {
        1: [("1.1", "Court Lines, round 1 option 4 A", p("D1_CourtLines", "wordmark.svg"), None)],
        2: [("2.1", "Syne with a double-storey a", p("D2_MatchDay", "M1_syne_archivo_a_dot.svg"), None),
            ("2.2", "Archivo Expanded, all lowercase", p("D2_MatchDay", "M2_archivo_expanded_dot.svg"), None),
            ("2.3", "Anybody Expanded, all lowercase", p("D2_MatchDay", "M3_anybody_expanded_dot.svg"), None),
            ("2.4", "Syne in capitals", p("D2_MatchDay", "M4_syne_caps_dot.svg"), None),
            ("2.5", "2.2 with a pin in each a", p("D2_MatchDay", "M2_archivo_expanded_pin_dot.svg"), None)],
        3: [("3.1", "Pixel pin", p("D3_PixelScoreboard", "pose_available.svg"), None)],
        4: [("4.1", "Round head (approved, refined)", p("D4_LivePin", "pin_A_round_colour.svg"), None),
            ("4.2", "Stadium head with pitch slot", p("D4_LivePin", "pin_B_stadium_colour.svg"), None),
            ("4.3", "Stadium head, open bowl", p("D4_LivePin", "pin_C_stadium_open_colour.svg"), None)],
        5: [("5.1", "Open bracket", p("D5_ConvergenceCrest", "bracket_colour.svg"), None),
            ("5.2", "Contained tile, name on top", p("D5_ConvergenceCrest", "lockup_name_on_top.svg"), None)],
        6: [("6.1", "Narrow, pin + apex", p("D6_PinInTheA", "opt1.svg"), None),
            ("6.3", "Stadium pin + round pin", p("D6_PinInTheA", "opt3.svg"), None),
            ("6.4", "Stadium pin + apex (recommended)", p("D6_PinInTheA", "opt4.svg"), None),
            ("6.5", "Wide, round pin + apex", p("D6_PinInTheA", "opt5.svg"), None)],
        7: [("7.1", "Centre Light, green", p("D7_CentreLight", "lockup.svg"), None)],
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
      <p class="a lede" style="left:{X(9):.0f}px;top:262px;width:{SP(4):.0f}px;color:#C9CCC9">The home of local sport. Find a court near you, see who's playing right now, book it, play, share it.</p>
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
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Vote by number: the direction, then the option. For example, "4.2". The last page is a voting sheet.</p>{rows}""")


def changes(b, pages):
    items = [("Colours were all over the place", "Green and black only: dark green, bright green, black, chalk. Blue, gold and orange are gone.", "Colour"),
             ("Live should always be green; red only for closed", "New status system: live, available and booked are green; full is amber; ask is gray; red only for closed. No more X.", "Status"),
             ("Convergence Crest and Centre Light needed explaining", "Every direction now opens with a plain-words page before any options.", "Each opener"),
             ("Match Day's lowercase a isn't giving", "Five new options, four with the double-storey a; full stop shown with and without.", "Direction 2"),
             ("Pins per type of court; pin looks like a map pin", "A stadium-head pin that's ownable in black, plus a pin for each of seven sports.", "Direction 4"),
             ("Crest looked like a coat of arms; gold isn't ours", "Redrawn as a left-to-right bracket in green and black; ARENA on top.", "Direction 5"),
             ("Different A's; last A looked like a spaceship; letters not level", "Options 1, 3, 4, 5 refined: the last A has an apex, round tops overshoot.", "Direction 6"),
             ("Finalise the A's", "One page comparing the A in Court Lines, Match Day and Pin in the A.", "A-system"),
             ("More icons, with labels", "32 labelled icons: sports, amenities, navigation, status.", "Icons"),
             ("Animation on old Android", "Lightweight animation with a static fallback, tested on an emulated low-end phone.", "Direction 3")]
    li = "".join(f'<li style="display:grid;grid-template-columns:{SP(4):.0f}px {SP(6):.0f}px 1fr;gap:{G}px"><span style="font-weight:600">{esc(a)}</span>'
                 f'<span>{esc(c)}</span><span class="small" style="text-align:right">{esc(pg)}{(" p." + str(pages[pg])) if pg in pages else ""}</span></li>' for a, c, pg in items)
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">What you said, what changed</h1>
      <ul class="clean a" style="left:{ML}px;right:{MR}px;top:190px">{li}</ul>""")


def colour(b):
    sw = [("Black", T.BLACK, T.CHALK, 5, 2), ("Dark green", T.NIGHT, T.CHALK, 4, 2), ("Pitch green", T.PITCH, T.CHALK, 3, 1),
          ("Live green", T.LIVE, T.BLACK, 3, 1), ("Chalk", T.CHALK, T.BLACK, 3, 1), ("Mint", T.MINT, T.BLACK, 3, 1)]
    html = f'<h1 class="a" style="left:{ML}px;top:{MT}px">Green and black</h1>'
    html += f'<p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Three-colour logic, taken from the icon you chose: dark green, bright green, and black or chalk. Nothing else in the brand.</p>'
    pos = [(1, 180, 5, 640), (6, 180, 4, 400), (10, 180, 3, 192), (10, 392, 3, 188), (6, 600, 2, 220), (8, 600, 2, 220)]
    for (name, hexc, txt, _, _), (c, top, span, hgt) in zip(sw, pos):
        border = f"box-shadow:inset 0 0 0 1px {LINE};" if hexc in (T.CHALK, T.MINT) else ""
        html += (f'<div class="panel" style="left:{X(c):.0f}px;top:{top}px;width:{SP(span):.0f}px;height:{hgt}px;background:{hexc};{border}">'
                 f'<div class="a" style="left:24px;bottom:22px;color:{txt}"><div style="font-size:18px;font-weight:600">{name}</div>'
                 f'<div style="font-size:14px;opacity:.8;margin-top:4px;font-variant-numeric:tabular-nums">{hexc}</div></div></div>')
    icon = svgfile(os.path.join(R2, "D4_LivePin", "pin_B_stadium_appicon.svg"), 150, 150)
    html += (f'<div class="panel center" style="left:{X(10):.0f}px;top:600px;width:{SP(3):.0f}px;height:220px;background:{PANEL}">'
             f'<div style="border-radius:34px;overflow:hidden">{icon}</div></div>')
    b.add(html, title="Colour")


def status(b):
    rows = ""
    for i, (key, label, fill, g, outline, meaning) in enumerate(T.STATUS):
        rows += (f'<div style="display:flex;align-items:center;gap:16px;padding:14px 0;border-top:1px solid {LINE}">{T.badge(key, 40)}'
                 f'<div style="flex:1"><div style="font-size:18px;font-weight:600">{label}</div><div class="small">{esc(meaning)}</div></div>'
                 f'<div style="display:flex;gap:10px;background:{T.BLACK};padding:8px;border-radius:12px">{T.badge(key, 28)}</div></div>')
    full = "".join(f'<div style="display:flex;align-items:center;gap:12px;margin-top:12px">'
                   f'<span style="width:30px;height:30px;border-radius:50%;background:{c};display:inline-block"></span><span style="font-size:16px">{esc(n)}</span>'
                   f'<span class="small">{c}</span></div>' for n, c in T.FULL_OPTIONS.items())
    cvd = img(os.path.join(BR, "06_Brand_Elements", "status_system", "status_cvd_simulations.png"))
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">Status, at a glance</h1>
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Think binary. Positive states are green, the blocking state is red, the rest are clearly different. Every status has a symbol, so it reads without colour.</p>
      <div class="a" style="left:{ML}px;top:190px;width:{SP(6):.0f}px">{rows}</div>
      <div class="panel" style="left:{X(7):.0f}px;top:200px;width:{SP(6):.0f}px;height:270px;padding:28px">
        <div style="font-size:18px;font-weight:600">Full needs a colour that isn't red</div><div class="small" style="margin-top:4px">Pick one. We recommend A: amber reads as "nearly a no" next to green.</div>{full}</div>
      <div class="panel" style="left:{X(7):.0f}px;top:490px;width:{SP(6):.0f}px;height:330px;padding:24px">
        <div style="font-size:15px;font-weight:600;margin-bottom:12px">Colour-blind check: normal, protan, deutan, tritan</div>
        <img src="{cvd}" style="width:100%;display:block"></div>""", title="Status")


def opener(b, d):
    path, mw, mh = hero_mark(d["n"])
    parts = "".join(f'<li style="display:grid;grid-template-columns:150px 1fr;gap:16px"><span style="font-weight:600;color:{T.CHALK}">{esc(a)}</span><span>{esc(c)}</span></li>' for a, c in d["parts"])
    return b.add(f"""
      <div class="a disp" style="left:{ML-6}px;top:40px;font-size:230px;color:{T.LIVE};line-height:1">{d["n"]}</div>
      <div class="a small" style="left:{ML}px;top:300px">{esc(d["kind"])}</div>
      <div class="a disp" style="left:{ML}px;top:330px;font-size:{76 if len(d["name"]) <= 12 else 56}px;color:{T.CHALK}">{esc(d["name"])}</div>
      <p class="a lede" style="left:{ML}px;top:430px;width:{SP(6):.0f}px;color:{T.CHALK};font-size:26px;line-height:1.3">{esc(d["say"])}</p>
      <ul class="clean a" style="left:{ML}px;top:560px;width:{SP(6):.0f}px;color:#C9CCC9">{parts}</ul>
      <div class="panel center" style="left:{X(8):.0f}px;top:{MT}px;width:{SP(5):.0f}px;height:{H-MT-MB-40}px;background:#141615">
        {svgfile(path, min(mw, SP(5) * .78), mh, RECOL_DARK)}</div>
      <p class="a small" style="left:{X(8):.0f}px;top:{H-MB-20}px;width:{SP(5):.0f}px">{esc(d["why"])}</p>""", dark=True)


def option_page(b, d, extra=""):
    opts = options_for(d["n"])
    n = len(opts)
    cols = 2 if n in (2, 4) else (3 if n >= 3 else 1)
    rows_ = (n + cols - 1) // cols
    top, hgt = 176, H - 176 - MB - 20
    th = (hgt - (rows_ - 1) * G) / rows_
    tw = (SP(12) - (cols - 1) * G) / cols
    html = f'<h1 class="a" style="left:{ML}px;top:{MT}px">{esc(d["name"])}: the options</h1>'
    for i, (oid, label, path, _) in enumerate(opts):
        r, c = divmod(i, cols)
        left, tp = ML + c * (tw + G), top + r * (th + G)
        html += (f'<div class="panel center" style="left:{left:.0f}px;top:{tp:.0f}px;width:{tw:.0f}px;height:{th:.0f}px">'
                 f'{svgfile(path, tw * .72, th * .52)}'
                 f'<div class="a" style="left:26px;top:22px;display:flex;gap:14px;align-items:baseline"><span class="id" style="font-size:26px">{oid}</span>'
                 f'<span class="small">{esc(label)}</span></div></div>')
    b.add(html + extra, title=d["name"])


def court_lines_page(b):
    d = DIRS[0]
    p = lambda f: os.path.join(R2, "D1_CourtLines", f)
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">Court Lines: the option</h1>
      <div class="panel center" style="left:{ML}px;top:176px;width:{SP(8):.0f}px;height:400px">{svgfile(p("wordmark.svg"), 720, 170)}
        <div class="a" style="left:26px;top:22px;display:flex;gap:14px;align-items:baseline"><span class="id" style="font-size:26px">1.1</span><span class="small">On chalk</span></div></div>
      <div class="panel center" style="left:{X(9):.0f}px;top:176px;width:{SP(4):.0f}px;height:400px;background:{T.NIGHT}">{svgfile(p("A.svg"), 200, 220, {T.BLACK: T.CHALK})}</div>
      <div class="panel center" style="left:{ML}px;top:600px;width:{SP(12):.0f}px;height:{H-600-MB-20}px;background:{T.BLACK}">{svgfile(p("wordmark_reversed.svg"), 560, 120)}</div>""", title="Court Lines")


def match_day_page(b):
    p = lambda f: os.path.join(R2, "D2_MatchDay", f)
    opts = options_for(2)
    html = f'<h1 class="a" style="left:{ML}px;top:{MT}px">Match Day: the a, five ways</h1>'
    html += f'<p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Each shown with the green full stop. Page {{dotpage}} compares 2.1 to 2.4 with and without it.</p>'
    tw, th = (SP(12) - G) / 2, 186
    for i, (oid, label, path, _) in enumerate(opts):
        r, c = divmod(i, 2)
        span_full = i == 4
        w = SP(12) if span_full else tw
        left = ML + (0 if span_full else c * (tw + G))
        tp = 176 + r * (th + G)
        bg = T.NIGHT if span_full else PANEL
        rec = {T.BLACK: T.CHALK, T.PITCH: T.LIVE} if span_full else None
        html += (f'<div class="panel center" style="left:{left:.0f}px;top:{tp:.0f}px;width:{w:.0f}px;height:{th}px;background:{bg}">{svgfile(path, (w if not span_full else tw) * .74, 80, rec)}'
                 f'<div class="a" style="left:26px;top:20px;display:flex;gap:14px;align-items:baseline;{"color:" + T.CHALK if span_full else ""}"><span class="id" style="font-size:24px">{oid}</span>'
                 f'<span class="small" style="{"color:#C9CCC9" if span_full else ""}">{esc(label)}</span></div></div>')
    b.add(html, title="Match Day")
    # without the dot + reversed
    nd = [("2.1", "M1_syne_archivo_a"), ("2.2", "M2_archivo_expanded"), ("2.3", "M3_anybody_expanded"), ("2.4", "M4_syne_caps")]
    h2 = f'<h1 class="a" style="left:{ML}px;top:{MT}px">Full stop or no full stop</h1>'
    h2 += f'<p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">The team was split, so here are both. Left: without. Right: with, on black.</p>'
    for i, (oid, k) in enumerate(nd):
        tp = 176 + i * 150
        h2 += (f'<div class="panel center" style="left:{ML}px;top:{tp}px;width:{SP(6):.0f}px;height:130px">{svgfile(p(k + ".svg"), SP(6)*.7, 60)}'
               f'<span class="a id" style="left:22px;top:16px">{oid}</span></div>'
               f'<div class="panel center" style="left:{X(7):.0f}px;top:{tp}px;width:{SP(6):.0f}px;height:130px;background:{T.BLACK}">{svgfile(p(k + "_reversed_dot.svg"), SP(6)*.7, 60)}</div>')
    return b.add(h2, title="Match Day")


def pixel_page(b):
    p = lambda f: os.path.join(R2, "D3_PixelScoreboard", f)
    poses = [("available", "Available"), ("live", "Live"), ("booked", "Booked"), ("full", "Full"), ("ask", "Ask"), ("closed", "Closed")]
    tiles = "".join(f'<div class="tile center" style="flex:1;height:150px;background:{T.BLACK};flex-direction:column;gap:12px">{svgfile(p("pose_" + k + ".svg"), 80, 84)}'
                    f'<span style="color:{T.CHALK};font-size:14px">{n}</span></div>' for k, n in poses)
    mot = os.path.join(BR, "06_Brand_Elements", "motion", "test_renders", "contact_sheet_lowend_android.png")
    motion = f'<img src="{img(mot)}" style="width:100%;display:block;border-radius:14px">' if os.path.exists(mot) else ""
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">Pixel Scoreboard: one pin, six statuses</h1>
      <div class="panel" style="left:{ML}px;top:176px;width:{SP(12):.0f}px;height:250px;padding:64px 26px 26px;display:flex;gap:16px;align-items:flex-end">
        <span class="a id" style="left:26px;top:20px;font-size:24px">3.1</span>{tiles}</div>
      <div class="panel" style="left:{ML}px;top:450px;width:{SP(7):.0f}px;height:{H-450-MB-20}px;padding:26px">
        <div style="font-size:18px;font-weight:600">The launch animation, on an older Android phone</div>
        <div class="small" style="margin:4px 0 14px">Emulated low-end phone (360 × 640, CPU slowed 6×): all 45 frames drawn, none dropped. A still version is used when motion is reduced or memory is low.</div>{motion}</div>
      <div class="panel center" style="left:{X(8):.0f}px;top:450px;width:{SP(5):.0f}px;height:{H-450-MB-20}px;background:{T.BLACK}">{svgfile(p("appicon.svg"), 200, 200)}</div>""", title="Pixel Scoreboard")


def live_pin_pages(b):
    p = lambda f: os.path.join(R2, "D4_LivePin", f)
    bw = [("Generic map pin", "generic_map_pin_black.svg"), ("4.1 Round head", "pin_A_round_black.svg"), ("4.2 Stadium head", "pin_B_stadium_black.svg"), ("4.3 Open bowl", "pin_C_stadium_open_black.svg")]
    strip = "".join(f'<div class="tile center" style="flex:1;height:200px;flex-direction:column;gap:12px">{svgfile(p(f), 110, 120)}<span class="small">{esc(n)}</span></div>' for n, f in bw)
    icons = "".join(f'<div class="tile center" style="flex:1;height:250px;background:transparent;flex-direction:column;gap:14px"><div style="border-radius:44px;overflow:hidden">{svgfile(p(f), 180, 180)}</div>'
                    f'<span class="id">{oid}</span></div>' for oid, f in [("4.1", "pin_A_round_appicon.svg"), ("4.2", "pin_B_stadium_appicon.svg"), ("4.3", "pin_C_stadium_open_appicon.svg")])
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">Live Pin: three refinements</h1>
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">In black only, next to a generic map pin. 4.2 and 4.3 are ARENA's own shape even without colour.</p>
      <div class="panel" style="left:{ML}px;top:176px;width:{SP(12):.0f}px;height:250px;padding:24px;display:flex;gap:18px">{strip}</div>
      <div class="panel" style="left:{ML}px;top:450px;width:{SP(12):.0f}px;height:{H-450-MB-20}px;padding:20px;display:flex;gap:18px;background:{T.MINT}">{icons}</div>""", title="Live Pin")
    P2 = os.path.join(BR, "06_Brand_Elements", "icons", "pins_by_sport")
    sports = [("football", "Football (5-a-side)"), ("basketball", "Basketball"), ("tennis", "Tennis"), ("volleyball", "Volleyball"),
              ("padel", "Padel"), ("track", "Track and field"), ("swimming", "Swimming")]
    cards = "".join(f'<div class="tile center" style="height:300px;flex-direction:column;gap:18px;background:{PANEL}">{svgfile(os.path.join(P2, f"pin_{s}_night.svg"), 120, 130)}'
                    f'<span style="font-size:15px;font-weight:600">{n}</span></div>' for s, n in sports)
    cards += (f'<div class="tile" style="height:300px;background:{T.NIGHT};color:{T.CHALK};padding:24px;display:flex;flex-direction:column;justify-content:flex-end">'
              f'<div style="font-size:17px;font-weight:600">Add a sport</div><div class="small" style="color:#C9CCC9;margin-top:6px">Same pin, new court drawn inside. Please confirm the list; anything else is TBC.</div></div>')
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">A pin for every court</h1>
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">One pin, the court drawn inside it, seen from above. Draft list from the BRD and the call.</p>
      <div class="a" style="left:{ML}px;right:{MR}px;top:190px;display:grid;grid-template-columns:repeat(4,1fr);gap:{G}px">{cards}</div>""", title="Live Pin")


def a_system(b):
    p = lambda *f: os.path.join(R2, *f)
    cols = [("Court Lines", p("D1_CourtLines", "A.svg"), "The flat-top key. Unique to Court Lines."),
            ("Match Day", p("D2_MatchDay", "M2_archivo_expanded.svg"), "Double-storey a from 2.2. Unique to Match Day."),
            ("Pin in the A, first", p("D6_PinInTheA", "opt4_firstA.svg"), "The stadium pin: shared with the Live Pin icon (4.2)."),
            ("Pin in the A, last", p("D6_PinInTheA", "opt4_lastA.svg"), "The apex A with the live light.")]
    html = f'<h1 class="a" style="left:{ML}px;top:{MT}px">The A\'s, side by side</h1>'
    html += f'<p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Our recommendation: share one pin across the system (the stadium pin), keep each wordmark\'s A its own.</p>'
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
        return (f'<div style="display:flex;gap:12px;align-items:flex-start;background:{bg};border-radius:22px;padding:14px 16px;color:{fg};margin-bottom:10px">{ic(38)}'
                f'<div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:13px;opacity:.8"><span>ARENA</span><span>now</span></div>'
                f'<div style="display:flex;gap:8px;align-items:center;margin-top:3px"><span style="flex:none">{T.badge(key, 16)}</span><b style="font-size:14px">{esc(title)}</b></div>'
                f'<div style="font-size:13px;opacity:.9;margin-top:2px;line-height:1.35">{esc(body)}</div></div></div>')
    ios = (f'<div style="width:300px;height:590px;border-radius:50px;background:{T.BLACK};padding:10px">'
           f'<div style="width:100%;height:100%;border-radius:44px;background:linear-gradient(180deg,{T.NIGHT},#08211A);padding:26px 16px;position:relative;color:{T.CHALK}">'
           f'<div style="text-align:center;font-size:15px;opacity:.85;margin-top:30px">Friday 18 December</div>'
           f'<div class="disp" style="text-align:center;font-size:84px;font-weight:400;margin-bottom:40px">9:41</div>'
           f'{note("Live now", "5-a-side at Legends Court, 2.1 km away. 8 playing.", "live")}'
           f'{note("Booked", "Thursday, 7 pm, Pitch 2. See you there.", "booked")}</div></div>')
    android = (f'<div style="width:300px;height:590px;border-radius:40px;background:{T.BLACK};padding:10px">'
               f'<div style="width:100%;height:100%;border-radius:32px;background:#E9ECEA;padding:46px 14px;position:relative">'
               f'<div style="background:#fff;border-radius:26px;padding:16px;box-shadow:0 8px 24px -14px rgba(0,0,0,.35)">'
               f'<div style="display:flex;align-items:center;gap:8px;font-size:12px;color:#3F4441"><span style="width:20px;height:20px;border-radius:50%;background:{T.NIGHT};display:flex;align-items:center;justify-content:center">'
               f'{svgfile(os.path.join(R2, "D4_LivePin", "pin_B_stadium_black.svg"), 12, 12, {T.BLACK: T.CHALK})}</span>ARENA<span style="opacity:.6">now</span></div>'
               f'<div style="display:flex;gap:12px;margin-top:10px;align-items:center"><div style="flex:1"><div style="display:flex;gap:6px;align-items:center">{T.badge("full", 16)}<b style="font-size:14px">Full tonight</b></div>'
               f'<div style="font-size:13px;color:#3F4441;margin-top:3px">Legends Court has no slots left. Try Ilupeju Arena, 3.4 km.</div></div>{ic(44)}</div></div>'
               f'<div style="background:#fff;border-radius:26px;padding:16px;margin-top:10px;font-size:13px;color:#3F4441;display:flex;gap:8px;align-items:center">{T.badge("closed", 16)}<b style="color:{T.BLACK}">Closed today</b> Unity Courts</div></div></div>')
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">One icon, one language</h1>
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Notifications use the app icon and the status symbols from the app. Shown with the Live Pin icon (4.2); any chosen direction drops in the same way.</p>
      <div class="panel center" style="left:{ML}px;top:176px;width:{SP(6):.0f}px;height:{H-176-MB-20}px;background:{T.MINT};gap:28px">{ios}
        <div class="small" style="width:150px">iPhone lock screen: full-colour app icon, status symbol in the title.</div></div>
      <div class="panel center" style="left:{X(7):.0f}px;top:176px;width:{SP(6):.0f}px;height:{H-176-MB-20}px;gap:28px">{android}
        <div class="small" style="width:150px">Android: a single-colour small icon (a system rule), the full icon on the right.</div></div>""", title="Notifications")


def icon_page(b):
    man = json.load(open(os.path.join(BR, "06_Brand_Elements", "icons", "icons.json")))
    groups = [("sports", "Sports"), ("amenities", "Amenities"), ("navigation", "Navigation"), ("status", "Status")]
    html = f'<h1 class="a" style="left:{ML}px;top:{MT}px">Icons, with their words</h1>'
    html += f'<p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">One drawing style: rounded strokes, places seen from above. Sports are drawn as the court, not the ball.</p>'
    y = 172
    for gk, gn in groups:
        items = [m for m in man if m["group"] == gk]
        cells = ""
        for m in items:
            f = os.path.join(BR, "06_Brand_Elements", "icons", m["file"])
            s = open(f).read().replace("currentColor", T.BLACK)
            tmp = os.path.join(OUT, "_icon.svg")
            open(tmp, "w").write(s)
            cells += (f'<div style="width:118px;display:flex;flex-direction:column;align-items:center;gap:8px">{svgfile(tmp, 40, 40)}'
                      f'<span style="font-size:12.5px;text-align:center;line-height:1.25">{esc(m["label"])}</span></div>')
        html += (f'<div class="a" style="left:{ML}px;right:{MR}px;top:{y}px;display:flex;gap:6px;align-items:flex-start;border-top:1px solid {LINE};padding-top:16px">'
                 f'<div style="width:150px;font-size:16px;font-weight:600;flex:none">{gn}</div><div style="display:flex;flex-wrap:wrap;gap:12px 4px">{cells}</div></div>')
        y += 150
    b.add(html, title="Icons")


def vote(b):
    qs = [("Which direction?", "1 Court Lines · 2 Match Day · 3 Pixel Scoreboard · 4 Live Pin · 5 Convergence Crest · 6 Pin in the A · 7 Centre Light"),
          ("Which option within it?", "Write the number, for example 6.4"),
          ("Match Day: full stop?", "With · Without"),
          ("Live Pin silhouette?", "4.1 Round head · 4.2 Stadium head · 4.3 Open bowl"),
          ("Full status colour?", "A Amber · B Tangerine · C Sun"),
          ("Convergence Crest colours?", "Green and black (recommended) · Something else: ______"),
          ("Sports list correct?", "Football, basketball, tennis, volleyball, padel, track and field, swimming · Add: ______"),
          ("Pin in the A: same or different A's?", "Different (agreed) · Same")]
    rows = "".join(f'<li style="display:grid;grid-template-columns:28px {SP(4):.0f}px 1fr;gap:18px;align-items:baseline">'
                   f'<span style="width:20px;height:20px;border:1.5px solid {T.BLACK};border-radius:5px;display:inline-block;transform:translateY(3px)"></span>'
                   f'<span style="font-weight:600">{i}. {esc(q)}</span><span>{esc(o).replace(" · ", "&nbsp;&nbsp;/&nbsp;&nbsp;")}</span></li>' for i, (q, o) in enumerate(qs, 1))
    b.add(f"""<h1 class="a" style="left:{ML}px;top:{MT}px">Your vote</h1>
      <p class="a lede" style="left:{X(8):.0f}px;top:{MT+6}px;width:{SP(5):.0f}px">Eight decisions, ready to paste into a poll. Tick one answer per line.</p>
      <ul class="clean a" style="left:{ML}px;width:{SP(8):.0f}px;top:180px">{rows}</ul>
      <div class="panel" style="left:{X(10)-12:.0f}px;top:180px;width:{SP(3)+12:.0f}px;height:{H-180-MB-20}px;background:{T.NIGHT};color:{T.CHALK};padding:28px">
        <div style="font-size:15px;color:#C9CCC9">The designer's pick</div>
        <div class="disp" style="font-size:38px;margin-top:14px;color:{T.LIVE}">6.4 + 4.2</div>
        <p style="margin-top:16px;color:#DCE0DD">Pin in the A as the wordmark, and the Live Pin stadium head as the app icon and map pins. They share one pin, so the system holds together: the word says find it, then it's on; the icon says the same in one shape.</p>
        <div class="a" style="left:28px;bottom:28px;border-radius:30px;overflow:hidden">{svgfile(os.path.join(R2, "D4_LivePin", "pin_B_stadium_appicon.svg"), 120, 120)}</div></div>""", title="Vote")


def thanks(b):
    b.add(f"""
      <div class="a small" style="left:{ML}px;top:{MT}px">Logo directions, round 2</div>
      <div class="a disp" style="left:{ML-8}px;top:250px;font-size:200px;font-weight:400;color:{T.LIVE};letter-spacing:-0.055em">Thank you</div>
      <div class="a disp" style="left:{ML}px;top:480px;font-size:46px;color:{T.CHALK}">Your vote picks the final direction.</div>
      <p class="a lede" style="left:{X(9):.0f}px;top:{MT+60}px;width:{SP(4):.0f}px;color:#C9CCC9">Next: the chosen direction is packaged with its colours, type, icons, status system and app assets at every size.</p>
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
