"""ARENA R2 street posters: two out-of-home posters per logo direction, each direction treated as if it were already
ARENA's brand (its logo, app icon, colour use and status badges). 1200 x 1800 (2:3 print), HTML/CSS rendered with
Playwright, then composited into street photos by r2_street.py.

Poster system (apple-taste + unslop):
- 96 px safe margin on every side; nothing sits nearer the edge.
- Headlines: Archivo Expanded 800 (wdth 125) in capitals, no full stops. Text: Inter Tight. Ramp 26 / 34 / headline.
- One bright element per poster (the photo or the mark); the rest is green, black and chalk. Status colours only on
  status badges (r2_tokens.badge). The Pixel Scoreboard direction uses its lime.
- Photo frames are cut from each direction's own shape: the court key, the square full stop, pixel steps, the pin,
  the bracket tile, the A's round top and the centre circle.

    python3 r2_posters.py            # writes 08_Mockups/R2/posters/<D>_poster_<1|2>.png
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r2_tokens as T  # noqa: E402
import r2_book as RB  # noqa: E402

BR = os.path.abspath(os.path.join(HERE, ".."))
R2 = os.path.join(BR, "04_Directions", "R2")
OUTD = os.path.join(BR, "08_Mockups", "R2", "posters")
SRC = os.path.join(BR, "05_Logo_Book", "r2_src", "posters")
PHOTOS = os.path.join(OUTD, "photos")
os.makedirs(SRC, exist_ok=True)
shutil.copy(os.path.expanduser("~/.cache/make-logo/fonts/archivo/Archivo[wdth,wght].ttf"), os.path.join(SRC, "display.ttf"))
shutil.copy(os.path.expanduser("~/.cache/make-logo/fonts/intertight/InterTight[wght].ttf"), os.path.join(SRC, "text.ttf"))

W, H, M = 1200, 1800, 96
LIME = "#B8FF2C"
ON_DARK2 = "#A9B3AE"   # secondary text on black / night (7:1 on black, 5.6:1 on night)
ON_LIGHT2 = "#5E6460"  # secondary text on chalk (5.9:1)
LEAD = RB.LEAD


def build(n, f):
    return os.path.join(R2, "builds", LEAD[n], "build", f)


def svg(path, w=None, h=None, recolour=None):
    return RB.svgfile(path, w, h, recolour)


ON_DARK = {T.BLACK: T.CHALK, "#151515": T.CHALK, T.PITCH: T.LIVE}
ON_LIGHT = {"#151515": T.BLACK}


def photo(name):
    return "../../../08_Mockups/R2/posters/photos/" + name


# ------------------------------------------------------------------------------------------------ components
def head(text, size, colour, extra=""):
    return f'<div class="h" style="font-size:{size}px;color:{colour};{extra}">{text}</div>'


def sub(text, colour, size=34, width=None, extra=""):
    wd = f"width:{width}px;" if width else ""
    return f'<p style="font-size:{size}px;line-height:1.32;font-weight:500;color:{colour};{wd}{extra}">{text}</p>'


def pill(key, text, bg, fg, size=72):
    """A chip with the status badge: 'Live now' and friends."""
    b = int(size * .56)
    return (f'<div style="display:inline-flex;align-items:center;gap:14px;height:{size}px;border-radius:{size // 2}px;'
            f'padding:0 30px 0 {(size - b) // 2}px;background:{bg};color:{fg};font-size:{int(size * .39)}px;font-weight:600;white-space:nowrap">'
            f'{T.badge(key, b)}<span>{text}</span></div>')


def stores(dark):
    """Two store buttons. Plain type, no third-party logos."""
    bg, fg, line = (T.CHALK, T.BLACK, "none") if dark else (T.BLACK, T.CHALK, "none")
    btn = lambda small, big: (f'<div style="height:76px;border-radius:38px;background:{bg};color:{fg};padding:0 30px;display:flex;flex-direction:column;'
                              f'justify-content:center;border:{line}"><span style="font-size:17px;line-height:1.1;opacity:.75">{small}</span>'
                              f'<span style="font-size:27px;line-height:1.15;font-weight:600;letter-spacing:-.01em">{big}</span></div>')
    return f'<div style="display:flex;gap:12px">{btn("Download on the", "App Store")}{btn("Get it on", "Google Play")}</div>'


def appicon(n, size, shadow=False):
    """The direction's app icon: night green, its mark in chalk, the live green kept. Pixel Scoreboard: black and lime."""
    r = size * .2237
    sh = "box-shadow:inset 0 0 0 2px rgba(243,241,234,.22);" if shadow else ""
    if n == 3:
        inner = svg(os.path.join(R2, "D3_PixelScoreboard", "appicon.svg"), size, size)
        return f'<div style="width:{size}px;height:{size}px;border-radius:{r:.1f}px;overflow:hidden;flex:none;{sh}">{inner}</div>'
    if n == 4:
        inner = svg(os.path.join(R2, "D4_LivePin", "pin_B_stadium_appicon.svg"), size, size)
        return f'<div style="width:{size}px;height:{size}px;border-radius:{r:.1f}px;overflow:hidden;flex:none;{sh}">{inner}</div>'
    if n == 7:
        inner = svg(os.path.join(R2, "D7_CentreLight", "appicon_night.svg"), size, size)
        return f'<div style="width:{size}px;height:{size}px;border-radius:{r:.1f}px;overflow:hidden;flex:none;{sh}">{inner}</div>'
    scale = {1: .56, 2: .62, 5: .62, 6: .54}[n]
    mk = svg(build(n, "mark-colour.svg"), size * scale, size * scale, ON_DARK)
    if n == 2:  # the a and its square full stop
        sq = size * scale * 5.29 / 36
        mk = (f'<div style="display:flex;align-items:flex-end;gap:{sq * .36:.1f}px;transform:translateX({sq * .6:.1f}px)">'
              f'{svg(build(2, "mark.svg"), size * scale * .86, size * scale, {"#151515": T.CHALK})}'
              f'<span style="width:{sq * .86:.1f}px;height:{sq * .86:.1f}px;background:{T.LIVE};margin-bottom:{sq * .02:.1f}px"></span></div>')
    return (f'<div style="width:{size}px;height:{size}px;border-radius:{r:.1f}px;background:{T.NIGHT};display:flex;align-items:center;'
            f'justify-content:center;flex:none;{sh}">{mk}</div>')


APPNAME = {1: "ARENA", 2: "arena", 3: "arena", 4: "ARENA", 5: "ARENA", 6: "ARENA", 7: "ARENA"}


def footer(n, dark, line="Find, book and play near you"):
    fg, f2 = (T.CHALK, ON_DARK2) if dark else (T.BLACK, ON_LIGHT2)
    return (f'<div class="a" style="left:{M}px;right:{M}px;bottom:{M}px;display:flex;align-items:center;justify-content:space-between">'
            f'<div style="display:flex;align-items:center;gap:22px">{appicon(n, 100, dark)}'
            f'<div><div style="font-size:30px;font-weight:700;color:{fg};letter-spacing:-.01em">{APPNAME[n]}</div>'
            f'<div style="font-size:22px;color:{f2};margin-top:2px">{line}</div></div></div>{stores(dark)}</div>')


FOOT = 100 + 88  # footer row height plus the gap above it


def copy(headline, size, colour, text, colour2, width):
    """Headline and one line of support, anchored above the footer. Headline lines never wrap: they shrink to fit."""
    return (f'<div class="a" style="left:{M}px;right:{M}px;bottom:{M + FOOT}px">'
            f'<div class="h fit" style="font-size:{size}px;color:{colour};white-space:nowrap">{headline}</div>'
            f'<p style="font-size:34px;line-height:1.32;font-weight:500;color:{colour2};width:{width}px;margin-top:32px">{text}</p></div>')


def lockup(n, width, dark, height=None):
    return svg(build(n, "lockup-colour.svg"), width, height, ON_DARK if dark else ON_LIGHT)


def rounded_poly(pts, r):
    """SVG path for a polygon with each corner rounded by r (or a per-corner list)."""
    rs = r if isinstance(r, list) else [r] * len(pts)
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        import math
        v1 = (p0[0] - p1[0], p0[1] - p1[1]); l1 = math.hypot(*v1)
        v2 = (p2[0] - p1[0], p2[1] - p1[1]); l2 = math.hypot(*v2)
        rr = min(rs[i], l1 / 2, l2 / 2)
        a = (p1[0] + v1[0] / l1 * rr, p1[1] + v1[1] / l1 * rr)
        b = (p1[0] + v2[0] / l2 * rr, p1[1] + v2[1] / l2 * rr)
        out.append(f"{'M' if i == 0 else 'L'}{a[0]:.1f} {a[1]:.1f} Q{p1[0]:.1f} {p1[1]:.1f} {b[0]:.1f} {b[1]:.1f}")
    return " ".join(out) + " Z"


def framed(src, x, y, w, h, path, pos="50% 50%", grade="", extra=""):
    """A photo cut to `path` (px, relative to the frame box)."""
    cid = "c" + re.sub(r"\W", "", f"{x}{y}{w}{h}{src[-12:]}")
    return (f'<svg class="a" style="left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><clipPath id="{cid}"><path d="{path}"/></clipPath></defs>'
            f'<foreignObject x="0" y="0" width="{w}" height="{h}" clip-path="url(#{cid})">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="width:{w}px;height:{h}px;background:url(\'{src}\') {pos}/cover no-repeat;{grade}"></div>'
            f'</foreignObject>{extra}</svg>')


CSS = f"""
@font-face {{ font-family: "D"; src: url("display.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
@font-face {{ font-family: "T"; src: url("text.ttf"); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: {W}px; height: {H}px; }}
body {{ font-family: "T"; -webkit-font-smoothing: antialiased; }}
.pg {{ width: {W}px; height: {H}px; position: relative; overflow: hidden; }}
.a {{ position: absolute; }}
.h {{ font-family: "D"; font-stretch: 125%; font-weight: 800; text-transform: uppercase; line-height: .94; letter-spacing: -0.012em; }}
"""


FIT = """<script>document.fonts.ready.then(() => { for (const e of document.querySelectorAll('.fit')) {
  let s = parseFloat(e.style.fontSize); while (e.scrollWidth > e.parentElement.clientWidth && s > 40) { s -= 2; e.style.fontSize = s + 'px'; } }
  document.body.dataset.ready = 1; });</script>"""


def page(body, bg):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body><div class="pg" style="background:{bg}">{body}</div>{FIT}</body></html>')


# ------------------------------------------------------------------------------------------------ posters
P = {}  # (n, k) -> (html, photos used)


def poster(n, k, photos=()):
    def deco(fn):
        P[(n, k)] = (fn, photos)
        return fn
    return deco


# 1 Court Lines ----------------------------------------------------------------------------------------------
@poster(1, 1, ("hoop_dribble.jpg",))
def court_lines_1():
    # a plain rounded rectangle: the photo reads first
    fw, fh, fx, fy = W - 2 * M, 860, M, 220
    key = rounded_poly([(0, 0), (fw, 0), (fw, fh), (0, fh)], 32)
    body = f"""
      <div class="a" style="left:{M}px;top:{M}px">{lockup(1, 300, False)}</div>
      {framed(photo("hoop_dribble.jpg"), fx, fy, fw, fh, key, "50% 30%")}
      <div class="a" style="left:0;right:0;top:{fy + fh - 112}px;display:flex;justify-content:center">{pill("available", "Free at 6 pm in Yaba", T.CHALK, T.BLACK)}</div>
      {copy("Your court is<br>free at 6", 112, T.BLACK, "Book a half-court in Yaba by the hour and split it with your team", ON_LIGHT2, 960)}
      {footer(1, False)}"""
    return page(body, T.CHALK)


@poster(1, 2)
def court_lines_2():
    # the court drawn in its own lines: a half-court from above, the A standing where the key is
    lw = 10
    cx = W / 2
    court = f"""
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" stroke="#2C5E49" stroke-width="{lw}">
        <rect x="{M}" y="-40" width="{W - 2 * M}" height="1180" rx="0"/>
        <path d="M{cx - 220} -40 V420 H{cx + 220} V-40"/>
        <path d="M{cx - 220} 420 A220 220 0 0 0 {cx + 220} 420"/>
        <path d="M{M + 70} -40 V200 A{cx - M - 70} {cx - M - 70} 0 0 0 {W - M - 70} 200 V-40"/>
        <path d="M{M} 1140 H{W - M}"/>
        <path d="M{cx - 190} 1140 A190 190 0 0 1 {cx + 190} 1140"/>
      </svg>"""
    body = f"""{court}
      <div class="a" style="left:0;right:0;top:120px;display:flex;justify-content:center">{svg(build(1, "mark-colour.svg"), 380, 452, ON_DARK)}</div>
      <div class="a" style="left:{M}px;top:{M}px">{pill("live", "3 courts live in Surulere", "rgba(243,241,234,.1)", T.CHALK, 64)}</div>
      {copy("Every court<br>in Surulere", 112, T.CHALK, "See which ones are free, who's on them and book a slot", ON_DARK2, 760)}
      {footer(1, True)}"""
    return page(body, T.NIGHT)


# 2 Match Day ------------------------------------------------------------------------------------------------
@poster(2, 1)
def match_day_1():
    # a match-day bill: the wordmark as the masthead, the fixture under it
    rows = [("Where", "Lekki Phase 1, Pitch 2"), ("Kick-off", "7 pm tonight"), ("Players", "5 a side, 8 in so far")]
    tab = "".join(f'<div style="display:grid;grid-template-columns:260px 1fr;padding:26px 0;border-top:2px solid #26302B">'
                  f'<span style="font-size:30px;color:{ON_DARK2}">{a}</span><span style="font-size:34px;font-weight:600;color:{T.CHALK}">{b}</span></div>' for a, b in rows)
    body = f"""
      <div class="a" style="left:{M}px;top:{M + 20}px">{svg(build(2, "wordmark-colour.svg"), W - 2 * M, None, ON_DARK)}</div>
      <div class="a" style="left:{M}px;top:420px;width:{W - 2 * M}px">{head("5-a-side<br>tonight", 150, T.CHALK, "white-space:nowrap")}</div>
      <div class="a" style="left:{M}px;top:820px;width:{W - 2 * M}px">{tab}</div>
      <div class="a" style="left:{M}px;top:1150px">{pill("available", "2 spots left, join in the app", T.CHALK, T.BLACK)}</div>
      {footer(2, True)}"""
    return page(body, T.BLACK)


@poster(2, 2, ("ball_beach.jpg",))
def match_day_2():
    # the square full stop, grown into a photo frame
    fs, fh = W - 2 * M, 880
    sq = f"M0 0 H{fs} V{fh} H0 Z"
    body = f"""
      {framed(photo("ball_beach.jpg"), M, 220, fs, fh, sq, "50% 42%")}
      <div class="a" style="left:{M}px;top:{M}px;width:{fs}px;display:flex;justify-content:space-between;align-items:center">
        {svg(build(2, "wordmark-colour.svg"), 340, None, ON_LIGHT)}{pill("live", "Live now", T.BLACK, T.CHALK, 64)}</div>
      {copy("Game on in<br>Surulere", 112, T.BLACK, "Find a 5-a-side near you and join in one tap", ON_LIGHT2, 760)}
      {footer(2, False)}"""
    return page(body, T.CHALK)


# 3 Pixel Scoreboard -----------------------------------------------------------------------------------------
def leds(colour="#141816", step=24, r=5):
    return (f'<div class="a" style="inset:0;background-image:radial-gradient(circle,{colour} {r}px,transparent {r + .5}px);'
            f'background-size:{step}px {step}px;background-position:{step / 2}px {step / 2}px"></div>')


@poster(3, 1)
def pixel_1():
    poses = [("available", "Open"), ("live", "Live"), ("booked", "Booked"), ("full", "Full"), ("ask", "Ask"), ("closed", "Closed")]
    row = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px">{svg(os.path.join(R2, "D3_PixelScoreboard", f"pose_{k}.svg"), 92, 100)}'
                  f'<span style="font-size:22px;color:{ON_DARK2}">{t}</span></div>' for k, t in poses)
    body = f"""{leds()}
      <div class="a" style="left:{M}px;top:{M}px">{lockup(3, 260, True)}</div>
      <div class="a" style="left:0;right:0;top:220px;display:flex;justify-content:center">{svg(os.path.join(R2, "D3_PixelScoreboard", "pose_live.svg"), 500, 560)}</div>
      {copy("8 playing<br>in Yaba now", 112, T.CHALK, "The pin's face shows if a court is open, live, booked or full", ON_DARK2, 900)}
      <div class="a" style="left:{M}px;right:{M}px;top:880px;display:flex;justify-content:space-between">{row}</div>
      {footer(3, True)}"""
    return page(body, T.BLACK)


@poster(3, 2, ("phone_smile.jpg",))
def pixel_2():
    # photo with big pixel-stepped corners, three 56 px steps each: plainly the scoreboard's pixels
    fw, fh, s = W - 2 * M, 860, 56
    stair = [(0, 3 * s), (s, 3 * s), (s, 2 * s), (2 * s, 2 * s), (2 * s, s), (3 * s, s), (3 * s, 0)]  # top-left, clockwise
    pts = list(stair)
    pts += [(fw - x, y) for x, y in reversed(stair)]
    pts += [(fw - x, fh - y) for x, y in stair]
    pts += [(x, fh - y) for x, y in reversed(stair)]
    path = "M" + " L".join(f"{x} {y}" for x, y in pts) + " Z"
    body = f"""
      {framed(photo("phone_smile.jpg"), M, 240, fw, fh, path, "50% 45%")}
      <div class="a" style="left:{M}px;top:{M}px">{lockup(3, 260, False)}</div>
      <div class="a" style="left:{M + 3 * s + 16}px;top:{240 + 40}px">{pill("booked", "Booked, Thursday 7 pm", T.BLACK, T.CHALK, 64)}</div>
      {copy("Your slot<br>is locked in", 112, T.BLACK, "Book a court in Yaba and the pin keeps it for you", ON_LIGHT2, 760)}
      {footer(3, False)}"""
    return page(body, LIME)


# 4 Live Pin -------------------------------------------------------------------------------------------------
@poster(4, 1)
def live_pin_1():
    # a map of the mainland, drawn in night greens, with pins where games are on
    roads = ["M-40 520 C 260 480 420 620 700 560 S 1100 420 1260 470", "M-40 900 C 300 860 520 980 820 920 S 1140 820 1260 860",
             "M180 -40 C 220 300 140 620 260 980 S 360 1300 300 1840", "M760 -40 C 700 260 820 520 760 840 S 640 1200 720 1840",
             "M-40 1260 C 360 1200 640 1320 1260 1220", "M1040 -40 C 980 400 1100 700 1000 1100"]
    small = ["M-40 320 L 1260 260", "M-40 700 L 1260 760", "M480 -40 L 560 1840", "M-40 1080 L 1260 1020", "M960 300 L 1260 980", "M-40 160 L 600 620"]
    lagoon = "M-60 1380 C 200 1300 420 1420 700 1360 S 1100 1300 1260 1340 L1260 1860 L-60 1860 Z"
    pins = [(300, 420, 92, True), (860, 300, 72, False), (600, 760, 150, True), (200, 1010, 72, False), (980, 960, 92, True)]
    pinsvg = os.path.join(R2, "D4_LivePin", "pin_B_stadium_colour.svg")
    marks = "".join(f'<div class="a" style="left:{x - s / 2}px;top:{y - s}px">{svg(pinsvg, s, s, {T.BLACK: T.CHALK, T.NIGHT: T.CHALK, "#151515": T.CHALK})}</div>' for x, y, s, live in pins)
    body = f"""
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">
        <path d="{lagoon}" fill="#0A2E21"/>
        {''.join(f'<path d="{d}" stroke="#18503B" stroke-width="5"/>' for d in small)}
        {''.join(f'<path d="{d}" stroke="#1D5D45" stroke-width="16" stroke-linecap="round"/>' for d in roads)}
      </svg>{marks}
      <div class="a" style="left:{600 + 90}px;top:{760 - 150 + 20}px">{pill("live", "Live now, Legends Court", T.CHALK, T.BLACK, 64)}</div>
      <div class="a" style="left:{M}px;top:{M}px">{lockup(4, 300, True)}</div>
      {copy("There's a game<br>on near you", 104, T.CHALK, "Green means someone is playing there right now", ON_DARK2, 780)}
      {footer(4, True)}"""
    return page(body, T.NIGHT)


@poster(4, 2, ("phone_wall.jpg",))
def live_pin_2():
    # the photo cut into the pin itself: a stadium head over a point
    import math
    fw, fh = 700, 920
    r = fw / 2
    d = fh - r  # tip below the circle's centre; the sides are tangents from the tip
    a = math.asin(r / d)
    tx, ty = r * math.cos(a), r + r * math.sin(a)
    tx = r * math.cos(a); ty = r + r * math.sin(a)
    pin = (f"M{r - tx:.1f} {ty:.1f} A{r} {r} 0 1 1 {r + tx:.1f} {ty:.1f} L{r + 18:.1f} {fh - 24:.1f} Q{r} {fh} {r - 18:.1f} {fh - 24:.1f} Z")
    fx = (W - fw) // 2
    body = f"""
      {framed(photo("phone_wall.jpg"), fx, 200, fw, fh, pin, "60% 30%")}
      <div class="a" style="left:{fx + fw - 110}px;top:{200 + 10}px;width:120px;height:120px;border-radius:60px;background:{T.LIVE};box-shadow:0 0 0 18px {T.CHALK}"></div>
      <div class="a" style="left:{M}px;top:{M}px">{lockup(4, 300, False)}</div>
      {copy("Tap the<br>green dot", 112, T.BLACK, "Someone's playing there now. Go and join them", ON_LIGHT2, 760)}
      {footer(4, False)}"""
    return page(body, T.CHALK)


@poster(4, 3, ("hoop_night.jpg",))
def live_pin_3():
    # a court at night with the pin dropped on it like a map marker, and the card the app would show
    fw, fh, fy = W - 2 * M, 900, 220
    rect = rounded_poly([(0, 0), (fw, 0), (fw, fh), (0, fh)], 32)
    pinsvg = build(4, "mark-colour.svg")
    px, py, ps = M + 150, fy + 560, 150  # pin tip on the court
    card = (f'<div style="background:{T.CHALK};border-radius:28px;padding:22px 30px 24px 22px;box-shadow:0 12px 32px rgba(0,0,0,.28);color:{T.BLACK}">'
            f'<div style="display:flex;align-items:center;gap:12px;font-size:24px;font-weight:600">{T.badge("live", 34)}<span>Live now</span></div>'
            f'<div style="font-size:38px;font-weight:700;letter-spacing:-.01em;margin-top:10px">Legends Court</div>'
            f'<div style="font-size:24px;color:{ON_LIGHT2};margin-top:4px">Surulere, 2.1 km away, 8 playing</div></div>')
    body = f"""
      {framed(photo("hoop_night.jpg"), M, fy, fw, fh, rect, "50% 22%")}
      <div class="a" style="left:{px - ps * (24 - 6) / 38.75:.0f}px;top:{py - ps * 45.25 / 38.75:.0f}px">{svg(pinsvg, ps, None, {T.BLACK: T.CHALK})}</div>
      <div class="a" style="left:{px + 110}px;top:{py - 250}px">{card}</div>
      <div class="a" style="left:{M}px;top:{M}px">{lockup(4, 300, True)}</div>
      {copy("The game is<br>2.1 km away", 112, T.CHALK, "Legends Court in Surulere has 8 playing and room for 2 more", ON_DARK2, 960)}
      {footer(4, True)}"""
    return page(body, T.BLACK)


@poster(4, 4)
def live_pin_4():
    # the pin at poster scale, run off the left edge, black on night green; its live dot is the hero
    s_ = 44
    dx, dy = 840, 430  # where the dot's centre lands
    left, top = dx - (40.5 - 6) * s_, dy - (5.5 - 1.25) * s_
    pin = svg(build(4, "mark-colour.svg"), 38.75 * s_, None)
    body = f"""
      <div class="a" style="left:{left:.0f}px;top:{top:.0f}px">{pin}</div>
      <div class="a" style="left:{M}px;top:{M}px">{lockup(4, 300, True)}</div>
      <div class="a" style="left:{dx - 160}px;top:{dy + 4.25 * s_ + 40:.0f}px">{pill("live", "Live now, Ikeja GRA", T.CHALK, T.BLACK, 64)}</div>
      {copy("Kick-off<br>in 20 min", 120, T.CHALK, "5-a-side at Ikeja GRA. Leave now and you'll make it", ON_DARK2, 820)}
      {footer(4, True)}"""
    return page(body, T.NIGHT)


# 5 Convergence Crest ----------------------------------------------------------------------------------------
@poster(5, 1)
def crest_1():
    # the bracket drawn at poster scale: four Lagos teams, two semis, one winner
    teams = ["Yaba", "Surulere", "Lekki", "Ikeja"]
    x0, x1, x2, x3 = M, 520, 760, 960
    ys = [380, 560, 820, 1000]
    sw = 14
    lines = ""
    for i, y in enumerate(ys):
        lines += f'<path d="M{x0 + 230} {y} H{x1}" />'
    s1, s2 = (ys[0] + ys[1]) / 2, (ys[2] + ys[3]) / 2
    lines += f'<path d="M{x1} {ys[0]} V{ys[1]} M{x1} {s1} H{x2} M{x1} {ys[2]} V{ys[3]} M{x1} {s2} H{x2} M{x2} {s1} V{s2} M{x2} {(s1 + s2) / 2} H{x3}"/>'
    labels = "".join(f'<div class="a" style="left:{x0}px;top:{y - 24}px;font-size:40px;font-weight:600;color:{T.CHALK}">{t}</div>' for t, y in zip(teams, ys))
    body = f"""
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" fill="none" stroke="{T.CHALK}" stroke-width="{sw}" stroke-linecap="square">{lines}
        <circle cx="{x3 + 44}" cy="{(s1 + s2) / 2}" r="46" fill="{T.LIVE}" stroke="none"/></svg>{labels}
      <div class="a" style="left:{M}px;top:{M}px">{lockup(5, 300, True)}</div>
      {copy("Run your own<br>tournament", 104, T.CHALK, "Make a bracket, invite four teams and play it on Saturday", ON_DARK2, 900)}
      {footer(5, True)}"""
    return page(body, T.NIGHT)


@poster(5, 2, ("ball_head.jpg", "hoop_hold.jpg"))
def crest_2():
    # two semi-final photos converge on the winner's dot
    fw, fh = 560, 410
    tile = rounded_poly([(0, 0), (fw, 0), (fw, fh), (0, fh)], 40)
    y1, y2 = 260, 260 + fh + 40
    xm = M + fw
    body = f"""
      {framed(photo("ball_head.jpg"), M, y1, fw, fh, tile, "50% 25%")}
      {framed(photo("hoop_hold.jpg"), M, y2, fw, fh, tile, "50% 40%")}
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" fill="none" stroke="{T.BLACK}" stroke-width="14">
        <path d="M{xm} {y1 + fh / 2} H{xm + 120} V{y2 + fh / 2} H{xm} M{xm + 120} {(y1 + y2 + fh) / 2} H{W - M - 150}"/>
        <circle cx="{W - M - 80}" cy="{(y1 + y2 + fh) / 2}" r="72" fill="{T.LIVE}" stroke="none"/></svg>
      <div class="a" style="left:{M}px;top:{M}px">{lockup(5, 300, False)}</div>
      {copy("Who takes it<br>on Saturday", 104, T.BLACK, "Follow the bracket and get each score as it comes in", ON_LIGHT2, 780)}
      {footer(5, False)}"""
    return page(body, T.CHALK)


# 6 Pin in the A ---------------------------------------------------------------------------------------------
@poster(6, 1)
def pin_a_1():
    # the wordmark at full width; its two A's carry the two halves of the line
    wm = svg(build(6, "wordmark-colour.svg"), W - 2 * M, None, ON_DARK)
    body = f"""
      <div class="a" style="left:{M}px;top:{M}px">{pill("live", "Live now in Lekki", "rgba(243,241,234,.1)", T.CHALK, 64)}</div>
      <div class="a" style="left:{M}px;top:330px">{wm}</div>
      <div class="a" style="left:{M}px;top:600px;width:{W - 2 * M}px;display:flex;justify-content:space-between;font-size:28px;color:{ON_DARK2}">
        <span>The first A finds the game</span><span>The last A says it's on</span></div>
      {copy("Find it,<br>then play it", 120, T.CHALK, "Padel, 5-a-side and basketball near you, booked in a minute", ON_DARK2, 800)}
      {footer(6, True)}"""
    return page(body, T.BLACK)


@poster(6, 2, ("hoop_shot.jpg",))
def pin_a_2():
    # the A's round top as the frame
    fw, fh = W - 2 * M, 880
    r = fw / 2
    arch = f"M0 {r} A{r} {r} 0 0 1 {fw} {r} V{fh - 40} Q{fw} {fh} {fw - 40} {fh} H40 Q0 {fh} 0 {fh - 40} Z"
    body = f"""
      {framed(photo("hoop_shot.jpg"), M, 230, fw, fh, arch, "50% 18%")}
      <div class="a" style="left:0;right:0;top:{230 + fh - 112}px;display:flex;justify-content:center">{pill("live", "It's on at Lekki Phase 1", T.CHALK, T.BLACK)}</div>
      <div class="a" style="left:{M}px;top:{M}px">{lockup(6, 300, False)}</div>
      {copy("It's on<br>in Lekki", 120, T.BLACK, "See who's playing, then go and join them", ON_LIGHT2, 760)}
      {footer(6, False)}"""
    return page(body, T.CHALK)


# 7 Centre Light ---------------------------------------------------------------------------------------------
@poster(7, 1)
def centre_1():
    # the mark at the centre of the poster, its halfway line run edge to edge
    s = 680
    body = f"""
      <div class="a" style="left:0;right:0;top:{210 + s / 2 - 8}px;height:16px;background:#1C2A24"></div>
      <div class="a" style="left:{(W - s) / 2}px;top:210px">{svg(build(7, "mark-colour.svg"), s, s, ON_DARK)}</div>
      <div class="a" style="left:{M}px;top:{M}px">{pill("live", "Kick-off in 20 min", "rgba(243,241,234,.1)", T.CHALK, 64)}</div>
      {copy("Every game<br>starts here", 120, T.CHALK, "Find a pitch in Surulere, pick a time and kick off", ON_DARK2, 800)}
      {footer(7, True)}"""
    return page(body, T.BLACK)


@poster(7, 2, ("hoop_night.jpg",))
def centre_2():
    # the centre circle as the frame, the spot lit green
    d = 860
    circ = f"M0 {d / 2} A{d / 2} {d / 2} 0 1 1 {d} {d / 2} A{d / 2} {d / 2} 0 1 1 0 {d / 2} Z"
    x = (W - d) // 2
    body = f"""
      {framed(photo("hoop_night.jpg"), x, 220, d, d, circ, "50% 0%")}
      <div class="a" style="left:{x + d - 170}px;top:{220 + 50}px;width:120px;height:120px;border-radius:60px;background:{T.LIVE};box-shadow:0 0 0 18px {T.NIGHT}"></div>
      <div class="a" style="left:{M}px;top:{M}px">{lockup(7, 300, True)}</div>
      {copy("Lights on<br>at 8 tonight", 112, T.CHALK, "Book the court in Surulere before it fills up", ON_DARK2, 760)}
      {footer(7, True)}"""
    return page(body, T.NIGHT)


def main(only=None):
    jobs = []
    for (n, k), (fn, ph) in sorted(P.items()):
        if only and f"{n}.{k}" not in only:
            continue
        d = LEAD[n].rsplit("_", 1)[0]
        html = os.path.join(SRC, f"{d}_poster_{k}.html")
        open(html, "w").write(fn())
        jobs.append([html, os.path.join(OUTD, f"{d}_poster_{k}.png")])
    json.dump(jobs, open(os.path.join(SRC, "jobs.json"), "w"))
    subprocess.run(["node", os.path.join(HERE, "r2_shoot.mjs"), os.path.join(SRC, "jobs.json"), str(W), str(H)], check=True)


if __name__ == "__main__":
    main(sys.argv[1:])
