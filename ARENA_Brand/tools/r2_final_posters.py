"""ARENA final poster gallery: every round-2 poster layout, rebranded as Live Pin (4.2), the chosen direction.

ARENA's base is dark mode: every layout has a dark version (black or night green ground), and the layouts that work
in light also get a chalk version. Every pin, the lockup and the app icon come from the one build,
04_Directions/R2/builds/D4_LivePin_4.2/build, so the pin always has its exact geometry. Same poster system as
r2_posters.py: 1200 x 1800, 96 px margins, Archivo Expanded 800 capitals for headlines, Inter Tight for text,
status pills, text-only store buttons. Live Pin palette only.

    python3 r2_final_posters.py            # all posters, posters.json, credits.json, contact_sheet.jpg
    python3 r2_final_posters.py 3 12       # just those layouts
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.abspath(os.path.join(HERE, ".."))
# importing the R2 modules copies fonts into the R2 deck's source folder; put that folder back exactly as it was
_keep = os.path.join(BR, "05_Logo_Book", "r2_src", "display.ttf")
_bytes = open(_keep, "rb").read() if os.path.exists(_keep) else None
sys.path.insert(0, HERE)
import r2_tokens as T  # noqa: E402
import r2_posters as P  # noqa: E402
if _bytes is not None:
    open(_keep, "wb").write(_bytes)

OUT = os.path.join(BR, "08_Mockups", "Final", "posters")
SRC = os.path.join(OUT, "_src")
os.makedirs(SRC, exist_ok=True)
shutil.copy(os.path.expanduser("~/.cache/make-logo/fonts/archivo/Archivo[wdth,wght].ttf"), os.path.join(SRC, "display.ttf"))
shutil.copy(os.path.expanduser("~/.cache/make-logo/fonts/intertight/InterTight[wght].ttf"), os.path.join(SRC, "text.ttf"))

W, H, M = P.W, P.H, P.M
N = 4
BUILD = os.path.join(BR, "04_Directions", "R2", "builds", "D4_LivePin_4.2", "build")
PHOTOS = os.path.join(BR, "08_Mockups", "R2", "posters", "photos")
_src = open(os.path.join(BUILD, "mark-colour.svg")).read()
PIN_PATH = re.findall(r'<path fill="#0A0B0A" d="([^"]+)"', _src)[0]
DOT_PATH = re.findall(r'<path fill="#22E27A" d="([^"]+)"', _src)[0]
OUTLINE = PIN_PATH.split("ZM")[0] + "Z"   # the pin's outer outline, without the pitch slot
VB = [float(v) for v in re.search(r'viewBox="([^"]+)"', _src).group(1).split()]  # 6 1.25 38.75 45.25
TIP = (24.0, 46.5)     # the pin's point, in build units
DOT = (40.5, 5.5)      # the live dot's centre


def photo(name):
    return "../../../R2/posters/photos/" + name


def pin(width, body=T.CHALK, dot=T.LIVE, ground=None):
    """The Live Pin from the build, body and live dot, `width` px wide. `ground` fills the pin's slot, so lines drawn
    behind the pin don't show through it."""
    h = width * VB[3] / VB[2]
    under = f'<path fill="{ground}" d="{OUTLINE}"/>' if ground else ""
    return (f'<svg viewBox="{" ".join(map(str, VB))}" width="{width:.1f}" height="{h:.1f}" style="display:block;overflow:visible">'
            f'{under}<path fill="{body}" d="{PIN_PATH}"/><path fill="{dot}" d="{DOT_PATH}"/></svg>')


def pin_at(tip_x, tip_y, width, body=T.CHALK, dot=T.LIVE, ground=None):
    """The pin placed so its point lands on (tip_x, tip_y). The pin is symmetric about its point."""
    s = width / VB[2]
    return (f'<div class="a" style="left:{tip_x - (TIP[0] - VB[0]) * s:.1f}px;top:{tip_y - (TIP[1] - VB[1]) * s:.1f}px">'
            f'{pin(width, body, dot, ground)}</div>')


GROUND = [T.BLACK]  # the poster ground being drawn


def appicon(n, size, shadow=False):
    """The app icon, from the build geometry: night green, chalk pin, live dot (as the approved 4.2 icon)."""
    r = size * .2237
    ring = .42 if GROUND[0] == T.NIGHT else .22   # night green on night green needs a clearer edge
    sh = f"outline:2px solid rgba(243,241,234,{ring});outline-offset:-2px;" if shadow else ""   # drawn over the tile
    svg = (f'<svg viewBox="-14 -14 76 76" width="{size}" height="{size}" style="display:block"><rect x="-14" y="-14" width="76" height="76" fill="{T.NIGHT}"/>'
           f'<path fill="{T.CHALK}" d="{PIN_PATH}"/><path fill="{T.LIVE}" d="{DOT_PATH}"/></svg>')
    return f'<div style="width:{size}px;height:{size}px;border-radius:{r:.1f}px;overflow:hidden;flex:none;{sh}">{svg}</div>'


P.appicon = appicon   # footer() picks this up: every poster carries the Live Pin icon
P.photo = photo
pill, copy, framed, page, rounded_poly = P.pill, P.copy, P.framed, P.page, P.rounded_poly


def mix(a, b, t):
    """a over b at opacity t, as an opaque hex colour."""
    ca, cb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(ca, cb))


class Mode:
    """Colours for one variant. Dark is the base; light is chalk."""
    def __init__(self, name, ground=T.BLACK):
        self.name, self.dark = name, name == "dark"
        self.bg = ground if self.dark else T.CHALK
        self.fg = T.CHALK if self.dark else T.BLACK
        self.fg2 = P.ON_DARK2 if self.dark else P.ON_LIGHT2
        self.pin = T.CHALK if self.dark else T.BLACK
        self.chip = (T.CHALK, T.BLACK) if self.dark else (T.BLACK, T.CHALK)        # strong pill
        self.soft = (mix(T.CHALK, self.bg, .12), T.CHALK) if self.dark else (mix(T.BLACK, self.bg, .07), T.BLACK)  # quiet pill, opaque
        self.rule = "#26302B" if self.dark else "#DEDAD2"

    def lockup(self, width=300):
        return P.lockup(N, width, self.dark)

    def footer(self):
        GROUND[0] = self.bg
        return P.footer(N, self.dark)


def rect(w, h, r=32):
    return rounded_poly([(0, 0), (w, 0), (w, h), (0, h)], r)


def top_lockup(m):
    return f'<div class="a" style="left:{M}px;top:{M}px">{m.lockup()}</div>'


# ------------------------------------------------------------------------------------------------ layouts
L = []  # (headline, idea, source, ground for dark, modes, photos, fn)


def layout(headline, idea, source, ground, modes=("dark", "light"), photos=()):
    def deco(fn):
        L.append(dict(headline=headline, idea=idea, source=source, ground=ground, modes=list(modes), photos=list(photos), fn=fn))
        return fn
    return deco


@layout("Tap the green dot", "A person on their phone, cut into the pin itself, with the live dot on its shoulder", "Live Pin poster 2", T.BLACK, photos=["phone_wall.jpg"])
def tap_the_dot(m):
    fw = 800
    fh = fw * VB[3] / VB[2]
    fx, fy = W / 2 - (TIP[0] - VB[0]) * fw / VB[2], 200
    frame = (f'<svg class="a" style="left:{fx:.1f}px;top:{fy}px;overflow:visible" width="{fw}" height="{fh:.0f}" viewBox="{" ".join(map(str, VB))}">'
             f'<defs><clipPath id="pinclip"><path d="{OUTLINE}"/></clipPath></defs>'
             f'<image href="{photo("phone_wall.jpg")}" x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" preserveAspectRatio="xMidYMin slice" clip-path="url(#pinclip)"/>'
             f'<path fill="{T.LIVE}" d="{DOT_PATH}"/></svg>')
    return f"""{frame}{top_lockup(m)}
      {copy("Tap the<br>green dot", 112, m.fg, "Someone's playing there right now. Go and join them", m.fg2, 820)}{m.footer()}"""


@layout("There's a game on near you", "A map of the mainland with pins where games are on", "Live Pin poster 1", T.NIGHT)
def map_poster(m):
    roads = ["M-40 520 C 260 480 420 620 700 560 S 1100 420 1260 470", "M-40 900 C 300 860 520 980 820 920 S 1140 820 1260 860",
             "M180 -40 C 220 300 140 620 260 980 S 360 1300 300 1840", "M760 -40 C 700 260 820 520 760 840 S 640 1200 720 1840",
             "M-40 1260 C 360 1200 640 1320 1260 1220", "M1040 -40 C 980 400 1100 700 1000 1100"]
    small = ["M-40 320 L 1260 260", "M-40 700 L 1260 760", "M480 -40 L 560 1840", "M-40 1080 L 1260 1020", "M960 300 L 1260 980", "M-40 160 L 600 620"]
    lagoon = "M-60 1380 C 200 1300 420 1420 700 1360 S 1100 1300 1260 1340 L1260 1860 L-60 1860 Z"
    water, minor, major = ("#0A2E21", "#18503B", "#1D5D45") if m.dark else (T.MINT, "#E3E1D9", "#D3E3D8")
    pins = [(300, 420, 76), (860, 300, 60), (600, 760, 124), (200, 1010, 60), (980, 960, 76)]
    marks = "".join(pin_at(x, y, w, m.pin) for x, y, w in pins)
    return f"""
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">
        <path d="{lagoon}" fill="{water}"/>
        {''.join(f'<path d="{d}" stroke="{minor}" stroke-width="5"/>' for d in small)}
        {''.join(f'<path d="{d}" stroke="{major}" stroke-width="16" stroke-linecap="round"/>' for d in roads)}
      </svg>{marks}
      <div class="a" style="left:0;top:0;width:{W}px;height:{H}px;background:linear-gradient({m.bg} 0, {m.bg}00 230px, {m.bg}00 1020px, {m.bg} 1250px)"></div>
      <div class="a" style="left:690px;top:628px">{pill("live", "Live now, Legends Court", *m.chip, 64)}</div>
      {top_lockup(m)}
      {copy("There's a game<br>on near you", 104, m.fg, "Every pin is a game on right now. Tap one and go", m.fg2, 820)}{m.footer()}"""


@layout("It's on in Lekki", "A floodlit court in an arch, the shape of the pin's head", "Pin in the A poster 2", T.BLACK, photos=["hoop_shot.jpg"])
def arch(m):
    fw, fh, fy = W - 2 * M, 880, 230
    r = fw / 2
    path = f"M0 {r} A{r} {r} 0 0 1 {fw} {r} V{fh - 32} Q{fw} {fh} {fw - 32} {fh} H32 Q0 {fh} 0 {fh - 32} Z"
    return f"""
      {framed(photo("hoop_shot.jpg"), M, fy, fw, fh, path, "50% 18%")}
      <div class="a" style="left:0;right:0;top:{fy + fh - 112}px;display:flex;justify-content:center">{pill("live", "It's on at Lekki Phase 1", T.CHALK, T.BLACK)}</div>
      {top_lockup(m)}
      {copy("It's on<br>in Lekki", 120, m.fg, "See who's playing, then go and join them", m.fg2, 820)}{m.footer()}"""


@layout("Lights on at 8 tonight", "A floodlit court in a circle, with the live dot on its rim", "Centre Light poster 2", T.NIGHT, photos=["hoop_night.jpg"])
def circle(m):
    d = 860
    path = f"M0 {d / 2} A{d / 2} {d / 2} 0 1 1 {d} {d / 2} A{d / 2} {d / 2} 0 1 1 0 {d / 2} Z"
    x, y, dot = (W - d) // 2, 220, 120
    cx, cy = x + d / 2 + d / 2 * .7071, y + d / 2 - d / 2 * .7071   # on the rim, upper right, like the pin's own dot
    return f"""
      {framed(photo("hoop_night.jpg"), x, y, d, d, path, "50% 0%")}
      <div class="a" style="left:{cx - dot / 2:.0f}px;top:{cy - dot / 2:.0f}px;width:{dot}px;height:{dot}px;border-radius:50%;background:{T.LIVE};box-shadow:0 0 0 18px {m.bg}"></div>
      {top_lockup(m)}
      {copy("Lights on<br>at 8 tonight", 112, m.fg, "Book the court in Surulere before it fills up", m.fg2, 820)}{m.footer()}"""


@layout("Every court in Surulere", "A half-court drawn in its own lines, with a giant pin standing on the free-throw circle", "Court Lines poster 2", T.NIGHT)
def court(m):
    lw, cx = 10, W / 2
    line = "#2C5E49" if m.dark else "#CFE2D5"
    court_svg = f"""
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" stroke="{line}" stroke-width="{lw}">
        <rect x="{M}" y="-40" width="{W - 2 * M}" height="1180"/>
        <path d="M{cx - 220} -40 V420 H{cx + 220} V-40"/>
        <path d="M{cx - 220} 420 A220 220 0 0 0 {cx + 220} 420"/>
        <path d="M{M + 70} -40 V200 A{cx - M - 70} {cx - M - 70} 0 0 0 {W - M - 70} 200 V-40"/>
        <path d="M{M} 1140 H{W - M}"/>
        <path d="M{cx - 190} 1140 A190 190 0 0 1 {cx + 190} 1140"/>
      </svg>"""
    return f"""{court_svg}{pin_at(cx, 640, 440, m.pin, ground=m.bg)}
      <div class="a" style="left:{M}px;top:{M}px">{pill("live", "3 courts live in Surulere", *m.soft, 64)}</div>
      {copy("Every court<br>in Surulere", 112, m.fg, "See which are free and who's on them, then book a slot", m.fg2, 1008)}{m.footer()}"""


@layout("Your court is free at 6", "A player in a plain rounded rectangle, with an 'available' pill", "Court Lines poster 1", T.BLACK, photos=["hoop_dribble.jpg"])
def free_at_6(m):
    fw, fh, fy = W - 2 * M, 860, 220
    return f"""{top_lockup(m)}
      {framed(photo("hoop_dribble.jpg"), M, fy, fw, fh, rect(fw, fh), "50% 30%")}
      <div class="a" style="left:0;right:0;top:{fy + fh - 112}px;display:flex;justify-content:center">{pill("available", "Free at 6 pm in Yaba", T.CHALK, T.BLACK)}</div>
      {copy("Your court is<br>free at 6", 112, m.fg, "Book a half-court in Yaba by the hour and split it with your team", m.fg2, 960)}{m.footer()}"""


@layout("Game on in Surulere", "Beach football in a rounded rectangle, a 'Live now' pill beside the lockup", "Match Day poster 2", T.NIGHT, photos=["ball_beach.jpg"])
def game_on(m):
    fw, fh, fy = W - 2 * M, 880, 220
    return f"""
      {framed(photo("ball_beach.jpg"), M, fy, fw, fh, rect(fw, fh), "50% 42%")}
      <div class="a" style="left:{M}px;top:{M}px;width:{fw}px;display:flex;justify-content:space-between;align-items:center">
        {m.lockup()}{pill("live", "Live now", *m.chip, 64)}</div>
      {copy("Game on in<br>Surulere", 112, m.fg, "Find a 5-a-side near you and join in one tap", m.fg2, 820)}{m.footer()}"""


@layout("The game is 2.1 km away", "A night court with the pin dropped on it like a map marker, and the card the app shows", "Live Pin poster 3", T.BLACK, photos=["hoop_night.jpg"])
def marker(m):
    fw, fh, fy = W - 2 * M, 900, 220
    px, py, ps = M + 150, fy + 560, 150
    card = (f'<div style="background:{T.CHALK};border-radius:28px;padding:22px 30px 24px 22px;box-shadow:0 12px 32px rgba(0,0,0,.28);color:{T.BLACK}">'
            f'<div style="display:flex;align-items:center;gap:12px;font-size:24px;font-weight:600">{T.badge("live", 34)}<span>Live now</span></div>'
            f'<div style="font-size:38px;font-weight:700;letter-spacing:-.01em;margin-top:10px">Legends Court</div>'
            f'<div style="font-size:24px;color:{P.ON_LIGHT2};margin-top:4px">Surulere, 2.1 km away, 8 playing</div></div>')
    return f"""
      {framed(photo("hoop_night.jpg"), M, fy, fw, fh, rect(fw, fh), "50% 22%")}
      {pin_at(px, py, ps, T.CHALK)}
      <div class="a" style="left:{px + 110}px;top:{py - 250}px">{card}</div>
      {top_lockup(m)}
      {copy("The game is<br>2.1 km away", 112, m.fg, "Legends Court in Surulere has 8 playing and room for 2 more", m.fg2, 960)}{m.footer()}"""


@layout("Kick-off in 20 min", "The pin at poster size, run off the left edge, tone on tone, with its live dot as the hero", "Live Pin poster 4", T.NIGHT)
def giant_pin(m):
    s_ = 44
    dx, dy = 840, 430
    left, top = dx - (DOT[0] - VB[0]) * s_, dy - (DOT[1] - VB[1]) * s_
    body = T.BLACK if m.dark else "#E4E2D9"
    return f"""
      <div class="a" style="left:{left:.0f}px;top:{top:.0f}px">{pin(VB[2] * s_, body)}</div>
      {top_lockup(m)}
      <div class="a" style="right:{M}px;top:{M - 4}px">{pill("live", "Live now, Ikeja GRA", *m.chip, 64)}</div>
      {copy("Kick-off<br>in 20 min", 120, m.fg, "5-a-side at Ikeja GRA. Leave now and you'll make it", m.fg2, 820)}{m.footer()}"""


@layout("5-a-side tonight", "A match-day bill: the lockup as the masthead, the fixture under it", "Match Day poster 1", T.BLACK)
def fixture(m):
    rows = [("Where", "Lekki Phase 1, Pitch 2"), ("Kick-off", "7 pm tonight"), ("Players", "5 a side, 8 in so far")]
    tab = "".join(f'<div style="display:grid;grid-template-columns:280px 1fr;align-items:baseline;padding:30px 0;border-top:2px solid {m.rule}">'
                  f'<span style="font-size:32px;color:{m.fg2}">{a}</span><span style="font-size:40px;font-weight:600;letter-spacing:-.01em;color:{m.fg}">{b}</span></div>' for a, b in rows)
    return f"""
      <div class="a" style="left:{M}px;top:{M + 20}px">{m.lockup(W - 2 * M)}</div>
      <div class="a" style="left:{M}px;top:470px;width:{W - 2 * M}px"><div class="h fit" style="font-size:168px;color:{m.fg};white-space:nowrap">5-a-side<br>tonight</div></div>
      <div class="a" style="left:{M}px;top:900px;width:{W - 2 * M}px">{tab}</div>
      <div class="a" style="left:{M}px;top:1300px">{pill("available", "2 spots left, join in the app", *m.chip)}</div>
      {m.footer()}"""


@layout("8 playing in Yaba now", "The pin large, with the six status badges it can carry", "Pixel Scoreboard poster 1", T.BLACK, modes=("dark",))
def statuses(m):
    names = [("live", "Live"), ("available", "Available"), ("booked", "Booked"), ("full", "Full"), ("ask", "Ask"), ("closed", "Closed")]
    row = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px">{T.badge(k, 72)}'
                  f'<span style="font-size:24px;color:{m.fg2}">{t}</span></div>' for k, t in names)
    return f"""{top_lockup(m)}
      {pin_at(W / 2, 790, 460, m.pin)}
      <div class="a" style="left:{M + 40}px;right:{M + 40}px;top:900px;display:flex;justify-content:space-between">{row}</div>
      {copy("8 playing<br>in Yaba now", 112, m.fg, "The badge on each pin shows if a court is live, available or full", m.fg2, 1008)}{m.footer()}"""


@layout("Your slot is locked in", "A smiling player with his phone in a plain rounded rectangle, a 'booked' pill", "Pixel Scoreboard poster 2", T.NIGHT, photos=["phone_smile.jpg"])
def booked(m):
    fw, fh, fy = W - 2 * M, 860, 240
    return f"""
      {framed(photo("phone_smile.jpg"), M, fy, fw, fh, rect(fw, fh), "50% 45%")}
      {top_lockup(m)}
      <div class="a" style="left:{M + 32}px;top:{fy + 32}px">{pill("booked", "Booked, Thursday 7 pm", T.BLACK, T.CHALK, 64)}</div>
      {copy("Your slot<br>is locked in", 112, m.fg, "Book a court in Ikeja and it's held for you", m.fg2, 820)}{m.footer()}"""


def bracket_pin(x, y, m, width=104):
    """The bracket's winner: the pin, standing on the end of the final line."""
    return pin_at(x, y, width, m.pin)


@layout("Run your own tournament", "A bracket at poster scale: four Lagos teams, two semis, and the pin on the winner", "Convergence Crest poster 1", T.NIGHT, modes=("dark",))
def tournament(m):
    teams = ["Yaba", "Surulere", "Lekki", "Ikeja"]
    x0, x1, x2, x3 = M, 500, 730, 890
    ys = [380, 570, 830, 1020]
    s1, s2 = (ys[0] + ys[1]) / 2, (ys[2] + ys[3]) / 2
    fy = (s1 + s2) / 2
    lines = "".join(f'<path d="M{x0 + 230} {y} H{x1}"/>' for y in ys)
    lines += f'<path d="M{x1} {ys[0]} V{ys[1]} M{x1} {s1} H{x2} M{x1} {ys[2]} V{ys[3]} M{x1} {s2} H{x2} M{x2} {s1} V{s2} M{x2} {fy} H{x3}"/>'
    labels = "".join(f'<div class="a" style="left:{x0}px;top:{y - 24}px;font-size:40px;font-weight:600;color:{m.fg}">{t}</div>' for t, y in zip(teams, ys))
    return f"""
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" fill="none" stroke="{m.fg}" stroke-width="14" stroke-linecap="square">{lines}</svg>{labels}
      {bracket_pin(x3 + 7, fy - 7, m, 200)}
      {top_lockup(m)}
      {copy("Run your own<br>tournament", 104, m.fg, "Make a bracket, invite four teams and play it on Saturday", m.fg2, 900)}{m.footer()}"""


@layout("Who takes it on Saturday", "Two semi-final photos whose lines meet at the pin", "Convergence Crest poster 2", T.BLACK, photos=["ball_head.jpg", "hoop_hold.jpg"])
def semis(m):
    fw, fh = 560, 410
    y1, y2 = 260, 260 + fh + 40
    xm = M + fw
    fy = (y1 + y2 + fh) / 2
    xe = W - M - 150
    return f"""
      {framed(photo("ball_head.jpg"), M, y1, fw, fh, rect(fw, fh), "50% 25%")}
      {framed(photo("hoop_hold.jpg"), M, y2, fw, fh, rect(fw, fh), "50% 40%")}
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" fill="none" stroke="{m.fg}" stroke-width="14">
        <path d="M{xm} {y1 + fh / 2} H{xm + 120} V{y2 + fh / 2} H{xm} M{xm + 120} {fy} H{xe}"/></svg>
      {bracket_pin(xe + 7, fy - 7, m, 170)}
      {top_lockup(m)}
      {copy("Who takes it<br>on Saturday", 104, m.fg, "Follow the bracket and get each score as it comes in", m.fg2, 820)}{m.footer()}"""


@layout("Find it, then play it", "The stacked lockup at poster size, centred like a title card", "Pin in the A poster 1", T.BLACK, modes=("dark",))
def big_lockup(m):
    return f"""
      <div class="a" style="left:{M}px;top:{M}px">{pill("live", "Live now in Ikoyi", *m.soft, 64)}</div>
      <div class="a" style="left:{(W - 880) // 2}px;top:{695 - 880 * 2881.2 / 4738.39 / 2:.0f}px">{P.svg(P.build(N, "lockup-stacked-colour.svg"), 880, None, P.ON_DARK if m.dark else P.ON_LIGHT)}</div>
      {copy("Find it,<br>then play it", 120, m.fg, "Padel, 5-a-side and basketball near you, booked in a minute", m.fg2, 1008)}{m.footer()}"""


@layout("Every game starts here", "The pin standing on the centre spot, inside the centre circle and halfway line", "Centre Light poster 1", T.BLACK, modes=("dark",))
def centre(m):
    cy, r = 680, 380
    line = "#1C2A24" if m.dark else "#DEDAD2"
    pw = 400
    return f"""
      <svg class="a" style="left:0;top:0" width="{W}" height="{H}" fill="none" stroke="{line}" stroke-width="16">
        <path d="M0 {cy} H{W}"/><circle cx="{W / 2}" cy="{cy}" r="{r}"/></svg>
      {pin_at(W / 2, cy, pw, m.pin, ground=m.bg)}
      <div class="a" style="left:{M}px;top:{M}px">{pill("live", "Kick-off at 7 pm, Pitch 2", *m.soft, 64)}</div>
      {copy("Every game<br>starts here", 120, m.fg, "Find a pitch in Surulere, pick a time and kick off", m.fg2, 820)}{m.footer()}"""


# ------------------------------------------------------------------------------------------------ build
def main(only=None):
    jobs, manifest, used = [], [], {}
    for i, lay in enumerate(L, 1):
        files = {}
        for mode in lay["modes"]:
            m = Mode(mode, lay["ground"])
            name = f"ARENA_poster_{i:02d}_{mode}"
            files[mode] = name + ".png"
            for ph in lay["photos"]:
                used.setdefault(ph, []).append(name)
            if only and str(i) not in only:
                continue
            src = os.path.join(SRC, name + ".html")
            open(src, "w").write(page(lay["fn"](m), m.bg))
            jobs.append([src, os.path.join(OUT, name + ".png")])
        manifest.append({"number": i, "headline": lay["headline"].upper(), "layout": lay["idea"], "source_direction": lay["source"],
                         "user_pick": i <= 7, "variants": files, "photos": lay["photos"]})
    json.dump(jobs, open(os.path.join(SRC, "jobs.json"), "w"))
    subprocess.run(["node", os.path.join(HERE, "r2_shoot.mjs"), os.path.join(SRC, "jobs.json"), str(W), str(H)], check=True)
    json.dump({"note": "ARENA poster gallery, Live Pin (4.2). Dark is the base; light is the chalk variant. source_direction is internal "
                       "(the round-2 layout each poster came from) and is never shown in the document. Posters 1 to 7 are the client's picks.",
               "count": sum(len(x["variants"]) for x in manifest), "posters": manifest}, open(os.path.join(OUT, "posters.json"), "w"), indent=1)
    r2 = {c["file"]: c for c in json.load(open(os.path.join(PHOTOS, "credits.json")))["items"]}
    items = [{"file": f"08_Mockups/R2/posters/photos/{f}", "creator": r2[f]["creator"], "licence": r2[f]["licence"],
              "source": r2[f]["source"], "used_in": used[f]} for f in sorted(used, key=lambda f: used[f][0])]
    json.dump({"note": "Unsplash License: free to use, credit kindly asked. Each photo is kept once, in 08_Mockups/R2/posters/photos.",
               "items": items}, open(os.path.join(OUT, "credits.json"), "w"), indent=1)
    # contact sheet, in gallery order
    from PIL import Image, ImageDraw, ImageFont
    pngs = [(f"{x['number']:02d} {k}", os.path.join(OUT, v)) for x in manifest for k, v in x["variants"].items()]
    tw, th, gap, cols = 300, 450, 24, 7
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + gap) + gap, rows * (th + gap + 30) + gap), "#1A1C1B")
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(os.path.join(SRC, "text.ttf"), 18)
    except Exception:
        font = ImageFont.load_default()
    for k, (label, p) in enumerate(pngs):
        r_, c_ = divmod(k, cols)
        x, y = gap + c_ * (tw + gap), gap + r_ * (th + gap + 30)
        sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 6), label, fill="#C9CCC9", font=font)
    sheet.save(os.path.join(OUT, "contact_sheet.jpg"), quality=88)
    print(len(pngs), "posters")


if __name__ == "__main__":
    main(sys.argv[1:])
