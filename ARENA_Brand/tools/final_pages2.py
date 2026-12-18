"""Pages for parts 03 to 06 of the final ARENA brand identity: the system, the brand in use, motion and voice, and the files.
Same grid and rules as final_pages.py. Logos, pins and icons are only drawn from their files."""
import glob
import json
import os
import re
import sys

from PIL import Image, ImageEnhance, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_kit as K  # noqa: E402
import final_lib as F  # noqa: E402
import r2_tokens as T  # noqa: E402
from final_kit import (at, d, t, title, fig, fx, ab, img, block, esc, tidy, red_mark, ok_mark, scrim, designed_by, dw,  # noqa: E402
                       BLACK, NIGHT, PITCH, SIGNAL, CHALK, MINT, STONE, GRAPH, RED, X, SP, Y, SPR, M, G, W, H)
from final_pages import pic, pref, lab, tilecap, opener, logo, FINAL, USED, page_no  # noqa: E402

SPORTS = [("football", "Football, 5-a-side"), ("basketball", "Basketball"), ("tennis", "Tennis"), ("padel", "Padel"),
          ("volleyball", "Volleyball"), ("track", "Track and field"), ("swimming", "Swimming")]
STILLS = F.STILLS
EXPL_DIR = os.path.join(F.VIDEOS, "explainers")

EXPLAINERS = [  # number, title, one line, look, placeholder still
    (1, "Game tonight", "A warm Lagos night, and a game already on", "Cinematic, at night", "0048.png"),
    (2, "Book a court", "From the map to a booked slot in a few taps", "The app on big colour fields", "0400.png"),
    (3, "Run a tournament", "Teams, fixtures and the final score", "Moving type and the map", "0544.png"),
    (4, "Own a court", "For venue owners: list a court, fill the slots", "Light and editorial", "0288.png"),
]


def explainer_file(n):
    hits = sorted(glob.glob(os.path.join(EXPL_DIR, f"ARENA_explainer_{n:02d}_*.mp4")))
    return hits[0] if hits else None


def still(name, long=900):
    return K.A.jpg(os.path.join(STILLS, name), f"stills/{name.rsplit('.', 1)[0]}", long, q=84)


def pin_svg(sport, h=48, body=CHALK, dot=True):
    """A sport pin from 06_Brand_Elements/icons/pins_by_sport, recoloured. Without the dot its cut stays."""
    s = open(os.path.join(F.PINS, f"pin_{sport}_night.svg")).read()
    ps = re.findall(r'<path fill="([^"]*)" d="([^"]*)"', s)
    out = f'<path fill="{body}" d="{ps[0][1]}"/>' + (f'<path fill="{SIGNAL}" d="{ps[1][1]}"/>' if dot else "")
    return f'<svg viewBox="0 0 48 48" width="{h}" height="{h}" style="display:block">{out}</svg>'


def pill(key, text, bg=CHALK, fg=BLACK, h=56, fs=20, b=32):
    return (f'<span class="pill" style="height:{h}px;padding:0 {h * .42:.0f}px 0 {(h - b) / 2:.0f}px;border-radius:{h / 2:.0f}px;'
            f'background:{bg};color:{fg};font-size:{fs}px"><span style="flex:none">{T.badge(key, b)}</span>{esc(text)}</span>')


def rounded_icon(size, r=0.2237, **kw):
    return (f'<div style="width:{size}px;height:{size}px;border-radius:{size * r:.1f}px;overflow:hidden;flex:none">'
            f'{F.appicon_svg(size, xmlns=False, **kw)}</div>')


def chip(text):
    return f'<div class="chip z0 w6">{esc(text)}</div>'


# ================================================================================================ 03 system
def system_opener():
    roads = [("M-40 260 C 400 330, 900 200, 1960 300", 30), ("M260 -20 C 330 400, 200 800, 330 1100", 22),
             ("M-40 860 C 500 800, 1100 920, 1960 840", 34), ("M1080 -20 C 1000 380, 1220 760, 1140 1100", 24),
             ("M-40 600 L 1960 560", 12), ("M640 -20 L 760 1100", 10), ("M1560 -20 C 1500 400, 1640 760, 1600 1100", 14),
             ("M-40 1000 C 700 960, 1300 1040, 1960 990", 10), ("M820 -20 C 900 300, 1400 420, 1960 430", 8)]
    svg = "".join(f'<path d="{dd}" fill="none" stroke="{CHALK}" stroke-opacity=".07" stroke-width="{w}" stroke-linecap="round"/>' for dd, w in roads)
    pins = [("football", 1180, 250, 240, True), ("basketball", 1600, 110, 150, False), ("tennis", 900, 560, 150, False),
            ("padel", 1480, 520, 200, True), ("volleyball", 1700, 820, 120, False), ("swimming", 1220, 820, 110, False),
            ("track", 780, 190, 110, False)]
    inner = f'<svg class="ab" style="left:0;top:0" width="1920" height="1080">{svg}</svg>'
    for sport, x, y, h, live in pins:
        inner += ab(pin_svg(sport, h, CHALK, dot=live), x, y)
    inner += ab(pill("live", "Live now, Yaba Court", h=64, fs=22, b=36), 1420, 300)
    bgfx = fx(inner, 1920, 1080, at(0, 13, 0, 7), "bleed first mapfx")
    opener("03", "System", "Status, pins for every sport, the app icon and the icons", "s3", tone="n", extra=bgfx)


def status_page():
    cells = ""
    for key, name, fill, g, outline, meaning in T.STATUS:
        cells += (f'<div><div class="st-b">{T.badge(key, 176)}</div><p class="d z2" style="margin-top:40px">{name}</p>'
                  f'<p class="z1 mute" style="margin-top:8px">{esc(meaning)}</p></div>')
    rules = [("Never colour alone", "Each status has its own glyph, so it reads in greyscale and for people who can't tell red from green"),
             ("Badges only", "Status colours sit on badges and pills. Never on the pin, the wordmark, buttons or grounds"),
             ("One at a time", "A pin or a card shows its most urgent status. Live comes before Booked, Booked before Available")]
    rl = "".join(f'<div class="rule"><p class="z1 w6">{a}</p><p class="z0 mute" style="margin-top:4px">{esc(b)}</p></div>' for a, b in rules)
    body = (title("Status", at(1, 6, 1, 1))
            + t("Six badges tell people what's happening at a court before they tap. Each one is a colour and a glyph.", 1, at(7, 12, 1, 1), cls="start mute")
            + block(cells, at(1, 12, 2, 5), "row6 grid-n mid")
            + block(rl, at(1, 12, 6, 6), "row3 grid-n end"))
    K.DOC.add(body, "k", title="Status", key="status")


def status_mark_page():
    marks = "".join(f'<div class="smk"><div class="ctr" style="flex:1">{F.mark_status_html(s[0], 150, "colour-on-dark", GRAPH)}</div>'
                    f'<p class="z0 w6">{s[1]}</p></div>' for s in T.STATUS[1:])
    texts = {"live": "Live, 8 playing", "available": "Free at 6 pm", "booked": "Booked, Thu 7 pm", "full": "Full tonight",
             "ask": "Ask the venue", "closed": "Closed till Friday"}
    pills = "".join(pill(s[0], texts[s[0]], CHALK, BLACK, 56, 20, 32) for s in T.STATUS)
    body = (fx(F.mark_status_html("live", 640, "colour-on-dark", BLACK), 560, 660, at(1, 5, 1, 6))
            + title("On the mark", at(6, 12, 1, 1))
            + t("A status badge takes the live dot's place, inside its cut, with a ring in the ground colour. The pin never changes.", 1,
                at(6, 12, 2, 2), cls="start")
            + block(marks, at(6, 12, 3, 5), "row5 smks grid-n")
            + block(pills, at(6, 12, 6, 6), "pills end"))
    K.DOC.add(body, "k", title="Status on the mark", key="statusmark")


def pins_page():
    tiles = ""
    for sport, name in SPORTS:
        tiles += f'<div class="pt"><div class="ctr" style="flex:1">{pin_svg(sport, 210, CHALK)}</div><p class="z1 w6">{name}</p></div>'
    tiles += ('<div class="pt pt-r"><p class="z1 w6">Adding a sport</p><p class="z0" style="margin-top:12px">Keep the head, the point and the dot. '
              'Draw the court from above in the window where the pitch was, with lines 1.6 units thick. Never a ball or a player.</p>'
              '<p class="z0 mute" style="margin-top:auto">Map pins run from 32 to 48 px. Smaller than that, use the plain mark</p></div>')
    body = (title("Pins by sport", at(1, 6, 1, 1))
            + t("One pin for every sport. The head, the point and the dot never change. Only the court inside does.", 1, at(7, 12, 1, 1), cls="start mute")
            + block(tiles, at(1, 12, 2, 6), "pins4 grid-n"))
    K.DOC.add(body, "n", title="Pins by sport", key="pins")


def app_icon_page():
    S = 700
    body = (title("App icon", at(1, 4, 1, 1))
            + t("The mark on Night with the dot lit. On a home screen it's the one bright point in a row of icons.", 2, at(1, 4, 2, 4), cls="start")
            + fx(rounded_icon(S), S, S, at(5, 12, 1, 6)))
    K.DOC.add(body, "k", title="App icon", key="appicon")


def app_icon_spec_page():
    S = 620
    grid = "".join(f'<line x1="{v}" y1="-14" x2="{v}" y2="62" stroke="{CHALK}" stroke-opacity=".12" stroke-width=".12"/>'
                   f'<line x1="-14" y1="{v}" x2="62" y2="{v}" stroke="{CHALK}" stroke-opacity=".12" stroke-width=".12"/>' for v in range(-14, 63, 4))
    over = (grid + f'<rect x="6" y="1.25" width="38.75" height="45.25" fill="none" stroke="{CHALK}" stroke-width=".22" stroke-dasharray=".8 .8"/>'
            f'<circle cx="24" cy="24" r="{66 / 72 * 38:.2f}" fill="none" stroke="{SIGNAL}" stroke-width=".25" stroke-dasharray="1.2 1"/>'
            f'<rect x="-14" y="-14" width="76" height="76" rx="{76 * .2237:.2f}" fill="none" stroke="{MINT}" stroke-width=".25" stroke-dasharray="1.2 1"/>')
    icon = (f'<svg viewBox="-14 -14 76 76" width="{S}" height="{S}" style="display:block;border-radius:24px">'
            f'<rect x="-14" y="-14" width="76" height="76" fill="{NIGHT}"/><path fill="{CHALK}" d="{F.MARK[1][0][1]}"/>'
            f'<path fill="{SIGNAL}" d="{F.MARK[1][1][1]}"/>{over}</svg>')
    rows = [("Ground", "Night, flat, edge to edge"), ("Pin", "Chalk, from the mark file, 59.5% of the icon's height"),
            ("Dot", "Signal green at every size"),
            ("iOS", "One square master at 1024 px, plus dark and tinted versions. The system rounds the corners"),
            ("Android", "An adaptive icon. The pin stays inside the safe circle, so every launcher shape keeps it whole"),
            ("Web", "A favicon, and touch icons for phones and tablets")]
    li = "".join(f'<li><p class="z1 w6">{a}</p><p class="z1">{esc(b)}</p></li>' for a, b in rows)
    leg = lambda col, txt: f'<span class="lg"><i style="border-color:{col}"></i>{txt}</span>'
    body = (fx(icon, S, S, at(1, 5, 1, 5))
            + block(f'<div class="legend2 z0">{leg(SIGNAL, "Android safe circle")}{leg(MINT, "Corner the system draws")}{leg(CHALK, "The mark")}</div>',
                    at(1, 5, 6, 6), "end")
            + title("App icon spec", at(7, 12, 1, 1))
            + f'<ul class="ls kv2" style="{at(7, 12, 2, 6)}">{li}</ul>')
    K.DOC.add(body, "c", title="App icon spec", key="appspec")


def app_icon_devices_page():
    greys = ["#3A403C", "#4B524E", "#2F3532", "#59605B", "#434A46"]
    cells, n = "", 0
    for r in range(5):
        for c in range(4):
            if (r, c) == (1, 1):
                cells += f'<div class="hs">{rounded_icon(72)}<span style="font-size:14px;color:{CHALK}">ARENA</span></div>'
            else:
                cells += (f'<div class="hs"><div style="width:72px;height:72px;border-radius:16px;background:{greys[n % 5]}"></div>'
                          f'<span style="width:44px;height:8px;border-radius:4px;background:#3A403C;margin-top:6px"></span></div>')
                n += 1
    dock = "".join(f'<div style="width:72px;height:72px;border-radius:16px;background:{g}"></div>' for g in greys[:4])
    phone = (f'<div style="width:400px;height:820px;border-radius:64px;background:{BLACK};padding:14px;box-shadow:0 0 0 2px #2A2E2C">'
             f'<div style="position:relative;width:100%;height:100%;border-radius:50px;background:#1C211F;overflow:hidden">'
             f'<div style="display:flex;justify-content:space-between;padding:22px 36px 0;font-size:17px;font-weight:600;color:{CHALK}"><span>9:41</span><span style="opacity:.8">5G</span></div>'
             f'<div style="display:grid;grid-template-columns:repeat(4,72px);justify-content:space-between;row-gap:26px;padding:40px 28px 0">{cells}</div>'
             f'<div style="position:absolute;left:16px;right:16px;bottom:16px;height:108px;border-radius:36px;background:rgba(243,241,234,.08);display:flex;align-items:center;justify-content:space-around">{dock}</div></div></div>')

    def masked(r):
        return f'<div style="width:112px;height:112px;border-radius:{r};overflow:hidden">{F.appicon_svg(112, xmlns=False)}</div>'
    android = [(masked("50%"), "Circle"), (masked("32%"), "Squircle"), (masked("18%"), "Rounded square"), (masked("50% 50% 50% 14%"), "Teardrop")]
    ios = [(rounded_icon(112), "Default"), (rounded_icon(112, bg=BLACK), "Dark"), (rounded_icon(112, bg="#111111", body="#E6E6E6", dot="#E6E6E6"), "Tinted")]
    tab = (f'<div style="display:flex;align-items:center;gap:12px;height:56px;padding:0 20px;border-radius:16px 16px 0 0;background:#2A2E2C;'
           f'font-size:18px;color:{CHALK}">{F.appicon_svg(22, xmlns=False, bg=NIGHT)}ARENA, find a game</div>')
    stat = (f'<div style="display:flex;align-items:center;gap:12px;height:56px;padding:0 20px;border-radius:28px;background:#2A2E2C;font-size:18px;color:{CHALK}">'
            f'<span>9:41</span>{logo("mark", "chalk", h=24)}</div>')
    small = [(tab, "Browser tab"), (stat, "Android status bar")]

    def row(name, note, items):
        it = "".join(f'<div class="dv-i">{el}<span class="z0 mute">{esc(tx)}</span></div>' for el, tx in items)
        return f'<div class="dv"><div><p class="z1 w6">{name}</p><p class="z0 mute">{esc(note)}</p></div><div class="dv-r">{it}</div></div>'
    rows = (row("Android", "The launcher picks the shape. The pin fits in every one", android)
            + row("iOS", "Default, dark and tinted, all from one drawing", ios)
            + row("Small sizes", "One colour where the system asks for it", small))
    body = (fx(phone, 404, 824, at(1, 4, 1, 6))
            + title("App icon in use", at(5, 12, 1, 1))
            + block(rows, at(5, 12, 2, 6), "dvs"))
    K.DOC.add(body, "k", title="App icon in use", key="appdevices")


def icon_rules_page():
    S = 600
    u = S / 24
    lines = "".join(f'<line x1="{v}" y1="0" x2="{v}" y2="24" stroke="#D8D4CB" stroke-width="{1.2 / u:.3f}"/>'
                    f'<line x1="0" y1="{v}" x2="24" y2="{v}" stroke="#D8D4CB" stroke-width="{1.2 / u:.3f}"/>' for v in range(25))
    over = (f'<svg class="ab" style="left:0;top:0" viewBox="0 0 24 24" width="{S}" height="{S}">{lines}'
            f'<rect x="2" y="2" width="20" height="20" fill="none" stroke="{PITCH}" stroke-width="{2 / u:.3f}" stroke-dasharray=".3 .22"/></svg>')
    inner = over + ab(F.icon_svg("sports/football.svg", S, BLACK), 0, 0)
    rows = [("Grid", "24 by 24, drawn inside 2 to 22"), ("Stroke", "1.75 at 24 px, with round ends and corners"),
            ("Corners", "Radius 2, like the pin's rounded pitch"), ("Sports", "The court seen from above, like the pin"),
            ("Colour", "One colour, taken from the text beside it")]
    li = "".join(f'<li><p class="z1 w6">{a}</p><p class="z1">{esc(b)}</p></li>' for a, b in rows)
    ics = ["sports/football.svg", "navigation/search.svg", "amenities/floodlights.svg", "navigation/bookings.svg", "navigation/map.svg"]
    sz = "".join(f'<div class="isz"><span class="z0 w6 num">{s} px</span>' + "".join(f'<span class="ctr">{F.icon_svg(i, s, BLACK)}</span>' for i in ics) + "</div>"
                 for s in (16, 20, 24, 32))
    body = (fx(inner, S, S, at(1, 6, 1, 6))
            + title("Icon rules", at(7, 12, 1, 1))
            + f'<ul class="ls kv2" style="{at(7, 12, 2, 4)}">{li}</ul>'
            + block(sz, at(7, 12, 5, 6), "end hide-n"))
    K.DOC.add(body, "c", title="Icon rules", key="iconrules")


def icon_set_page():
    man = json.load(open(os.path.join(F.ICONS, "icons.json")))
    groups = [("sports", "Sports"), ("amenities", "Amenities"), ("navigation", "Navigation"), ("status", "Status")]
    out = ""
    for gk, gn in groups:
        items = [m for m in man if m["group"] == gk]
        cells = "".join(f'<div class="ic">{F.icon_svg(m["file"][4:], 56, CHALK)}<span class="z0 mute">{esc(m["label"].replace(" (5-a-side)", ""))}</span></div>'
                        for m in items)
        out += f'<div class="ig"><p class="z1 w6">{gn}</p><div class="ig-r">{cells}</div></div>'
    body = (title("Icon set", at(1, 6, 1, 1))
            + t("Thirty-two icons drawn to the same grid, stroke and corners as the pin, so they sit beside the logo without a seam.", 1,
                at(7, 12, 1, 1), cls="start mute")
            + block(out, at(1, 12, 2, 6), "igs"))
    K.DOC.add(body, "k", title="Icon set", key="iconset")


# ================================================================================================ 04 in use
def use_opener():
    src = pic("applications", "billboard.jpg", 2000, tag="billboard")
    body = (fig(src, at(0, 13, 0, 7), "4/5", "50% 0%", "bg bleed first last")
            + block(f'<div class="d z4 num" style="color:{NIGHT}">04</div><div class="d z4">In use</div>', at(1, 6, 1, 2), "start ink-b"))
    K.DOC.add(body, "k", foot=False, title="04 In use", key="s4", kind="ov opener op-light")


def product_page():
    shots = [("0144.png", "Find", "Every court near you on one map, with the live ones lit"),
             ("0288.png", "See who's playing", "Who's there, and how many slots are left"),
             ("0400.png", "Book", "Pick a time and pay in one tap"),
             ("0624.png", "Share", "The final score as a card, ready for the group chat")]
    body = (title("In the product", at(1, 6, 1, 1))
            + t("Frames from the launch film. Night maps, Chalk cards, and Signal only where something is live or needs a tap.", 1,
                at(7, 12, 1, 1), cls="start mute"))
    for i, (f, name, cap) in enumerate(shots):
        body += block(f'<div class="shot">{img(still(f), alt=name)}</div><p class="z1 w6" style="margin-top:20px">{name}</p>'
                      f'<p class="z0 mute">{esc(cap)}</p>', at(1 + 3 * i, 3 + 3 * i, 2, 6), "shotc")
    K.DOC.add(body, "k", title="In the product", key="product")


def notifications_page():
    ic = lambda s: rounded_icon(s)

    def note(head, text, key):
        return (f'<div style="display:flex;gap:16px;align-items:flex-start;background:rgba(243,241,234,.12);border-radius:28px;padding:18px 20px;color:{CHALK};margin-bottom:12px">{ic(52)}'
                f'<div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:16px;color:#B7CCBF"><span>ARENA</span><span>now</span></div>'
                f'<div style="display:flex;gap:8px;align-items:center;margin-top:4px"><span style="flex:none">{T.badge(key, 22)}</span><b style="font-size:20px">{esc(head)}</b></div>'
                f'<div style="font-size:18px;margin-top:4px;line-height:1.35;color:#DCE3DE">{esc(text)}</div></div></div>')
    pw, ph = 420, 840
    ios = (f'<div style="width:{pw}px;height:{ph}px;border-radius:64px;background:{BLACK};padding:14px;flex:none;box-shadow:0 0 0 2px #2A2E2C">'
           f'<div style="width:100%;height:100%;border-radius:50px;background:{NIGHT};padding:36px 16px;color:{CHALK}">'
           f'<div style="text-align:center;font-size:20px;color:#B7CCBF;margin-top:28px">Friday 18 December</div>'
           f'<div class="num" style="text-align:center;font-size:104px;font-weight:600;letter-spacing:-.02em;margin:0 0 56px;line-height:1.1">9:41</div>'
           f'{note("Live now", "8 people are playing basketball at Yaba Court, 1.2 km away", "live")}'
           f'{note("Booked", "Thursday, 7 pm, Pitch 2. See you there", "booked")}</div></div>')
    card = lambda key, head, text, big=True: (
        f'<div style="background:#262B28;border-radius:32px;padding:22px;margin-top:12px;color:{CHALK}">'
        f'<div style="display:flex;align-items:center;gap:10px;font-size:16px;color:#A3A8A5">{logo("mark", "chalk", h=18)}<span>ARENA</span><span>now</span></div>'
        f'<div style="display:flex;gap:14px;margin-top:10px;align-items:center"><div style="flex:1"><div style="display:flex;gap:8px;align-items:center">{T.badge(key, 22)}<b style="font-size:20px">{esc(head)}</b></div>'
        f'<div style="font-size:18px;color:#C9CDCA;margin-top:6px;line-height:1.35">{esc(text)}</div></div>{ic(56) if big else ""}</div></div>')
    android = (f'<div style="width:{pw}px;height:{ph}px;border-radius:56px;background:{BLACK};padding:14px;flex:none;box-shadow:0 0 0 2px #2A2E2C">'
               f'<div style="width:100%;height:100%;border-radius:42px;background:#171A18;padding:24px 16px">'
               f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:18px;color:{CHALK};padding:0 10px 20px">'
               f'<span style="display:flex;gap:10px;align-items:center">9:41 {logo("mark", "chalk", h=18)}</span><span style="color:#A3A8A5">5G</span></div>'
               f'{card("full", "Full tonight", "Yaba Court is fully booked. Ilupeju has a slot at 8 pm, 3.4 km away")}'
               f'{card("available", "A slot opened up", "Lekki Five, 6 pm, 5-a-side. Tap to book it")}'
               f'{card("closed", "Closed today", "Ajah Turf is closed till Friday", False)}</div></div>')
    body = (fx(ios, pw, ph, at(1, 4, 1, 6))
            + fx(android, pw, ph, at(5, 8, 1, 6))
            + title("Notifications", at(9, 12, 1, 1))
            + t("Every notification carries the app icon and the same status badge as the app, so people know what happened before they read a word.", 1,
                at(9, 12, 2, 4), cls="start")
            + t("On Android the status bar shows the mark in one colour, because the system asks for it", 0, at(9, 12, 6, 6), cls="end mute"))
    K.DOC.add(body, "n", title="Notifications", key="notify")


def photo_hero_page():
    srcs = [pic("photos", "ball_head.jpg", 1300, tag="ball_head_tall"), pic("photos", "hoop_shot.jpg", 1300, crop=(0, 0, 1, .74), tag="hoop_shot_top"),
            pic("photos", "phone_wall.jpg", 1300, tag="phone_wall_tall")]
    pos = ["50% 40%", "50% 40%", "50% 30%"]
    tri = "".join(f'<div class="tri-c">{img(s, p)}</div>' for s, p in zip(srcs, pos))
    body = (block(tri + scrim("bottom", .9, 55), at(0, 13, 0, 7), "tri bg bleed first last")
            + d("Real people,<br>real courts", 4, at(1, 12, 5, 6), cls="end"))
    K.DOC.add(body, "k", foot=False, title="Photography", key="photo", kind="ov")


def photo_mosaic_page():
    big = pic("photos", "hoop_night.jpg", 1400, crop=(0, 0, 1, .72), tag="hoop_night_top")
    a = pic("photos", "phone_wall.jpg", 1000, crop=(0, 0, 1, .7), tag="phone_wall_top")
    b = pic("photos", "hoop_dribble.jpg", 1000, crop=(0, .05, 1, .75), tag="hoop_dribble_top")
    rules = [("Lagos players, Lagos courts", "Beaches, rooftops, school pitches and floodlit cages"),
             ("Floodlight and evening", "Warm pools of light with dark around them. It's where the dark brand comes from"),
             ("Warm skin, never green", "Grade for true, warm skin. Green belongs to the brand, never to a face"),
             ("In the moment", "Mid-game or just after it. A portrait works when it's warm and direct")]
    li = "".join(f'<li><p class="z1 w6">{x}</p><p class="z1 mute">{esc(y)}</p></li>' for x, y in rules)
    body = (fig(big, at(1, 4, 1, 6), "2/3", "50% 50%", "r24")
            + fig(a, at(5, 7, 1, 3), "4/3", "50% 30%", "r24 hide-n")
            + fig(b, at(5, 7, 4, 6), "4/3", "50% 30%", "r24 hide-n")
            + title("Photography", at(8, 12, 1, 1))
            + f'<ul class="ls kv2" style="{at(8, 12, 2, 6)}">{li}</ul>')
    K.DOC.add(body, "k", title="Photography rules", key="photorules")


def _pixelate(im):
    w, h = im.size
    return im.resize((40, int(40 * h / w)), Image.BILINEAR).resize((w, h), Image.NEAREST)


def photo_donts_page():
    green = lambda im: Image.blend(im, Image.new("RGB", im.size, F.hex_rgb(PITCH)), .42)
    cold = lambda im: Image.blend(ImageEnhance.Color(im).enhance(.12), Image.new("RGB", im.size, (70, 90, 118)), .28)
    duo = lambda im: ImageOps.colorize(ImageOps.grayscale(im), F.hex_rgb(NIGHT), F.hex_rgb(SIGNAL))
    crush = lambda im: Image.blend(im, Image.new("RGB", im.size, F.hex_rgb(BLACK)), .84)
    items = [(pic("photos", "phone_wall.jpg", 900, crop=(0, .06, 1, .5), fn=green, tag="dont_green"), "Don't tint people green",
              "Green is the brand's colour, never a face's. Keep skin warm and true"),
             (pic("photos", "hoop_night.jpg", 900, crop=(.05, .1, .95, .46), fn=cold, tag="dont_cold"), "Don't grade it cold",
              "Our light is warm floodlight. Keep the warmth"),
             (pic("photos", "hoop_shot.jpg", 900, crop=(0, .1, 1, .5), fn=duo, tag="dont_duo"), "Don't make duotones",
              "Real colour for real people. A duotone turns them into a graphic"),
             (pic("photos", "phone_wall.jpg", 900, crop=(0, .14, 1, .36), tag="dont_cut"), "Don't crop through a face",
              "Keep the whole head in, or crop well clear of it"),
             (pic("photos", "ball_head.jpg", 900, crop=(0, .12, 1, .5), fn=_pixelate, tag="dont_pixel"), "Don't use small files",
              "Use a file at least twice the size it's shown at"),
             (pic("photos", "hoop_dribble.jpg", 900, crop=(0, .12, 1, .5), fn=crush, tag="dont_crush"), "Don't bury the picture",
              "A scrim sits under the logo only, and never darker than 72%")]
    body = (title("Photo don'ts", at(1, 3, 1, 2), z=3)
            + t("Six things that stop a picture feeling like ARENA. Each one is done wrong on purpose.", 1, at(1, 3, 3, 4), cls="start mute")
            + block(red_mark(96), at(1, 3, 6, 6), "end hide-n"))
    for i, (src, name, why) in enumerate(items):
        r, c = divmod(i, 3)
        well = f'<div class="mw">{img(src)}<div class="mk">{red_mark(48)}</div></div>'
        body += block(well + tilecap(name, why), at(4 + 3 * c, 6 + 3 * c, 1 + 3 * r, 3 + 3 * r), "mis")
    K.DOC.add(body, "c", title="Photo don'ts", key="photodont")


def _outer_contour():
    dd = F.MARK[1][0][1]
    return dd[:dd.index("Z") + 1]


def containers_page():
    p_rect = pic("photos", "ball_head.jpg", 900, crop=(0, .1, 1, .75), tag="cont_rect")
    p_pin = pic("photos", "phone_wall.jpg", 900, crop=(0, 0, 1, .82), tag="cont_pin")
    p_arch = pic("photos", "hoop_night.jpg", 900, crop=(.1, .04, .9, .62), tag="cont_arch")
    p_circ = pic("photos", "hoop_dribble.jpg", 900, crop=(.1, 0, .9, .55), tag="cont_circle")
    vb = F.MARK[0]
    ph = 420
    pin = (f'<svg viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" height="{ph}" width="{ph * vb[2] / vb[3]:.1f}" style="display:block">'
           f'<defs><clipPath id="pinclip"><path d="{_outer_contour()}"/></clipPath></defs>'
           f'<image href="{p_pin}" x="6" y="4" width="36" height="42.5" preserveAspectRatio="xMidYMid slice" clip-path="url(#pinclip)"/>'
           f'<path fill="{SIGNAL}" d="{F.MARK[1][1][1]}"/></svg>')
    shapes = [(f'<div style="width:360px;height:420px;border-radius:32px;overflow:hidden">{img(p_rect)}</div>', 360, 420, "Rounded rectangle",
               "The default. Radius 36 on a poster, 24 on panels, 16 on cards"),
              (pin, round(ph * vb[2] / vb[3]), ph, "Pin", "The pin's own outline, with its dot. Once per layout, and large"),
              (f'<div style="width:360px;height:420px;border-radius:180px 180px 0 0;overflow:hidden">{img(p_arch)}</div>', 360, 420, "Arch",
               "The pin's head as a window. For places: courts, pitches, skylines"),
              (f'<div style="width:380px;height:380px;border-radius:50%;overflow:hidden">{img(p_circ)}</div>', 380, 380, "Circle",
               "People and avatars, with the face in the middle third")]
    body = (title("Image containers", at(1, 8, 1, 1))
            + t("Four shapes hold every photo. The rounded rectangle is the default and the others come from the pin.", 1, at(8, 12, 1, 1), cls="start mute"))
    for i, (el, w, h, name, rule) in enumerate(shapes):
        body += block(fx(el, w, h, "", style="flex:1") + f'<p class="z1 w6" style="margin-top:24px">{name}</p><p class="z0 mute">{esc(rule)}</p>',
                      at(1 + 3 * i, 3 + 3 * i, 2, 6), "cont")
    K.DOC.add(body, "k", title="Image containers", key="containers")


def poster_system_page():
    src = K.A.jpg(os.path.join(F.POSTERS, "ARENA_poster_06_dark.png"), "posters/ARENA_poster_06_dark", 1000, q=86)
    ph = 888
    s = ph / 1800
    pw = 1200 * s
    Yp = lambda v: v * s
    ann = [(1, 96 + 40), (2, 520), (3, 1800 - 284 - 100), (4, 1800 - 284 + 40), (5, 1800 - 96 - 50)]
    over = f'<rect x="{Yp(96):.1f}" y="{Yp(96):.1f}" width="{Yp(1008):.1f}" height="{Yp(1608):.1f}" fill="none" stroke="{SIGNAL}" stroke-width="2" stroke-dasharray="6 6"/>'
    marks = "".join(ab(f'<div class="ctr num z0 w6" style="width:40px;height:40px;border-radius:20px;background:{SIGNAL};color:{BLACK}">{n}</div>',
                       pw + 16, Yp(y) - 20) for n, y in ann)
    inner = (f'<div style="position:absolute;left:0;top:0;width:{pw:.0f}px;height:{ph}px;border-radius:12px;overflow:hidden">{img(src)}'
             f'<svg class="ab" style="left:0;top:0" width="{pw:.0f}" height="{ph}">{over}</svg></div>' + marks)
    rows = [("Lockup", "Horizontal, 300 px wide, top left on the 96 px margins"),
            ("Picture", "One container, or no photo at all: the pin, a map or a bracket"),
            ("Headline", "Display capitals at 112 px, three to six words on two lines"),
            ("Support line", "Sora at 34 px. One sentence, no full stop"),
            ("Footer", "The app icon, a short line and the two store buttons")]
    li = "".join(f'<li><span class="num w6 sig">{n}</span><div><p class="z1 w6">{a}</p><p class="z1 mute">{esc(b)}</p></div></li>'
                 for n, (a, b) in enumerate(rows, 1))
    body = (fx(inner, round(pw + 64), ph, at(1, 4, 1, 6), style="justify-content:flex-start")
            + title("Poster system", at(6, 12, 1, 1))
            + t("Every poster is built from five parts on one grid, 1200 by 1800 px. Dark is the default, and each layout has a light version.", 1,
                at(6, 12, 2, 2), cls="start")
            + f'<ul class="ls parts" style="{at(6, 12, 3, 6)}">{li}</ul>')
    K.DOC.add(body, "k", title="Poster system", key="postersys")


# ------------------------------------------------------------------------------------------------ poster gallery
POSTER_NOTES = {
    1: "A person on their phone, inside the pin, with the live dot on its shoulder",
    9: "The pin at poster size, run off the edge, with the live dot as the hero",
    4: "A floodlit court in a circle, with the live dot on its rim",
    12: "A booked slot, with the Booked pill and a happy player",
    13: "A bracket at poster size: four Lagos teams, and the pin on the winner",
    16: "The pin standing on the centre spot",
}


def _poster(n, var, long=1000):
    f = f"ARENA_poster_{n:02d}_{var}.png"
    return K.A.jpg(os.path.join(F.POSTERS, f), f"posters/{f[:-4]}", long, q=86)


def _ptile(n, var, area, hl, cls=""):
    return fig(_poster(n, var), area, "2/3", "50% 50%", f"r8 {cls}".strip(), alt=f"Poster {n:02d}, {hl.lower()}")


def gallery_pages():
    by = {p["number"]: p for p in json.load(open(os.path.join(F.POSTERS, "posters.json")))["posters"]}

    def info(n, area, z=4):
        return block(f'<div class="d z{z} num sig">{n:02d}</div><p class="d z2" style="margin-top:32px">{esc(by[n]["headline"])}</p>'
                     f'<p class="z1 mute" style="margin-top:16px">{esc(POSTER_NOTES.get(n, ""))}</p>', area, "start")

    def pair_page(n, key=None, label="Dark, the default, and the light version"):
        ph = 820
        pw = ph * 2 / 3
        tiles = (f'<div class="pp">{img(_poster(n, "dark"), alt=f"Poster {n:02d}, dark")}</div>'
                 f'<div class="pp">{img(_poster(n, "light"), alt=f"Poster {n:02d}, light")}</div>')
        body = (info(n, at(1, 4, 1, 5))
                + t(label, 0, at(1, 4, 6, 6), cls="end mute")
                + block(tiles, at(5, 12, 1, 6), "pairs grid-n", f"--pw:{pw:.0f}px"))
        K.DOC.add(body, "g", title=f"Poster {n:02d}", key=key)

    pair_page(1, "gallery")
    walls = [2, 3, 5, 6, 7, 8, 10, 11, 13, 14, 15, 16]
    tiles = "".join(f'<div class="pp">{img(_poster(n, "dark", 700), alt=f"Poster {n:02d}")}</div>' for n in walls)
    K.DOC.add(block(tiles, at(1, 12, 1, 6), "wall12 grid-n", "--nc:3"), "g", title="Poster wall, dark", key="walldark")
    pair_page(9)
    four = "".join(f'<div><div class="pp">{img(_poster(n, v, 800), alt=f"Poster {n:02d}, {v}")}</div>'
                   f'<p class="z0 w6" style="margin-top:16px">{n:02d}, {"dark" if v == "dark" else "light"}</p></div>'
                   for n in (4, 12) for v in ("dark", "light"))
    K.DOC.add(block(four, at(1, 12, 1, 6), "four grid-n") , "g", title="Posters 04 and 12", key="g412")
    lights = [2, 3, 5, 6, 7, 8, 10, 14]
    lt = "".join(f'<div class="pp">{img(_poster(n, "light", 700), alt=f"Poster {n:02d}, light")}</div>' for n in lights)
    K.DOC.add(block('<p class="d z3">The light versions</p><p class="z1 mute" style="margin-top:24px">Chalk grounds for light walls, '
                    'print on paper and partners. Same grid, same parts.</p>', at(1, 3, 1, 3), "start")
              + block(lt, at(4, 12, 1, 6), "wall8 grid-n"), "g", title="Poster wall, light", key="walllight")
    solo = (f'<div class="pp">{img(_poster(13, "dark"), alt="Poster 13")}</div><div class="pp">{img(_poster(16, "dark"), alt="Poster 16")}</div>')
    K.DOC.add(info(13, at(1, 3, 1, 3), 3) + info(16, at(1, 3, 4, 6), 3)
              + block(solo, at(4, 12, 1, 6), "pairs grid-n"), "g", title="Posters 13 and 16", key="g1316")
    # the poster photos, for the credits
    pc = json.load(open(os.path.join(F.POSTERS, "credits.json")))["items"]
    return pc


def street_page():
    a = pic("street", "street_court.jpg", 1456, tag="street_court")
    b = pic("street", "street_dusk.jpg", 1456, tag="street_dusk")
    body = (fig(a, at(0, 6, 0, 7), "4/5", "35% 50%", "bleed first", inner=scrim("bottom", .85, 45)
                + '<div class="in"><h2 class="d z3">On the street</h2><p class="z1" style="margin-top:16px">Launch posters at the court, '
                  'where the people who play will see them</p></div>')
            + fig(b, at(7, 13, 0, 7), "4/5", "50% 50%", "bleed last", inner=f'<div class="in">{chip("At dusk the dark grounds still read")}</div>'))
    K.DOC.add(body, "k", foot=False, title="On the street", key="street")


def apps_pages():
    sh = pic("applications", "shelter_night.jpg", 1600, tag="shelter_night")
    st = pic("applications", "phone_story.jpg", 1600, tag="phone_story")
    K.DOC.add(fig(sh, at(0, 6, 0, 7), "4/5", "50% 50%", "bleed first", inner=f'<div class="in">{chip("A lit bus shelter at night")}</div>')
              + fig(st, at(7, 13, 0, 7), "4/5", "50% 50%", "bleed last", inner=f'<div class="in">{chip("A story on ARENA's own channel")}</div>'),
              "k", foot=False, title="Applications", key="apps")
    pa = pic("applications", "phone_app.jpg", 2000, tag="phone_app")
    K.DOC.add(fig(pa, at(0, 13, 0, 7), "4/3", "60% 50%", "bg bleed first last", inner=f'<div class="in">{chip("The map, in hand")}</div>'),
              "k", foot=False, title="The map, in hand", key="apps2")
    tee = pic("applications", "tee.jpg", 1600, tag="tee")
    tote = pic("applications", "tote.jpg", 1300, tag="tote")
    K.DOC.add(fig(tee, at(1, 7, 1, 6), "4/3", "50% 50%", "r24", inner=f'<div class="in">{chip("Tee, stacked lockup")}</div>')
              + fig(tote, at(8, 12, 1, 6), "4/5", "50% 50%", "r24", inner=f'<div class="in">{chip("Tote")}</div>'),
              "k", title="Merchandise", key="apps3")
    cap = pic("applications", "cap.jpg", 1600, tag="cap")
    sign = pic("applications", "verified_sign.jpg", 1400, tag="verified_sign")
    K.DOC.add(fig(cap, at(1, 7, 1, 6), "4/3", "50% 50%", "r24", inner=f'<div class="in">{chip("Cap, embroidered mark")}</div>')
              + fig(sign, at(8, 12, 1, 6), "4/5", "50% 40%", "r24", inner=f'<div class="in">{chip("The plaque for verified venues")}</div>'),
              "k", title="Cap and venue plaque", key="apps4")
    cards = pic("applications", "cards.jpg", 2000, tag="cards")
    K.DOC.add(fig(cards, at(0, 13, 0, 7), "4/3", "50% 50%", "bg bleed first last",
                  inner=f'<div class="in">{chip("Cards, Night on the front and Chalk on the back")}</div>'),
              "k", foot=False, title="Cards", key="apps5")


# ================================================================================================ 05 motion and voice
def motion_opener():
    rings = "".join(f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{BLACK}" stroke-opacity="{o}" stroke-width="10"/>'
                    for r, o in ((300, .5), (440, .3), (580, .16), (720, .08)))
    svg = (f'<svg width="1440" height="1440" viewBox="-720 -720 1440 1440" style="display:block">{rings}'
           f'<circle cx="0" cy="0" r="190" fill="{BLACK}"/></svg>')
    extra = fx(ab(svg, 1340 - 720 - X(7), 330 - 720 - M), round(W - X(7)), 1080 - M, at(7, 13, 1, 7), "hide-n",
               style="overflow:hidden;align-items:flex-start;justify-content:flex-start")
    opener("05", "Motion|and voice", "How ARENA moves, and how it talks", "s5", tone="s", extra=extra)


def lockup_frame(w=300, body_op=1.0, body_s=1.0, word_op=1.0, word_dx=0.0, dot_op=1.0, ring=False):
    vb, ps = F.LOCKUP
    bx0, by0, bx1, by1 = F.bounds("lockup", "body")
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    dx0, dy0, dx1, dy1 = F.bounds("lockup", "dot")
    dcx, dcy, dr = (dx0 + dx1) / 2, (dy0 + dy1) / 2, (dx1 - dx0) / 2
    h = w * vb[3] / vb[2]
    pad = 0.3 * vb[3]
    inner = (f'<g opacity="{body_op}" transform="translate({cx:.1f} {cy:.1f}) scale({body_s}) translate({-cx:.1f} {-cy:.1f})"><path fill="{CHALK}" d="{ps[0][1]}"/></g>'
             f'<path fill="{SIGNAL}" opacity="{dot_op}" d="{ps[1][1]}"/>'
             + (f'<circle cx="{dcx:.1f}" cy="{dcy:.1f}" r="{dr * 1.75:.1f}" fill="none" stroke="{SIGNAL}" stroke-opacity=".45" stroke-width="{dr * .22:.1f}"/>' if ring else "")
             + f'<g opacity="{word_op}" transform="translate({word_dx:.1f} 0)"><path fill="{CHALK}" d="{ps[2][1]}"/></g>')
    return (f'<svg viewBox="{vb[0]:.1f} {vb[1] - pad:.1f} {vb[2]:.1f} {vb[3] + 2 * pad:.1f}" width="{w}" height="{h * (vb[3] + 2 * pad) / vb[3]:.1f}" '
            f'style="display:block;overflow:hidden">{inner}</svg>')


def motion_page():
    C = F.WORD_CAP
    frames = [("0 ms", "The pin fades up", dict(body_op=.35, body_s=.9, word_op=0, dot_op=0)),
              ("250 ms", "The pin is set", dict(word_op=0, dot_op=0)),
              ("500 ms", "The wordmark slides in", dict(word_op=.5, word_dx=-.12 * C, dot_op=0)),
              ("750 ms", "The wordmark is set", dict(dot_op=0)),
              ("1000 ms", "The dot lights", dict(ring=True))]
    fr = "".join(f'<div><div class="mf ctr">{lockup_frame(280, **kw)}</div><p class="z0 w6 num sig" style="margin-top:16px">{tm}</p>'
                 f'<p class="z0">{name}</p></div>' for tm, name, kw in frames)
    durs = [("150", "Feedback, like a tap"), ("250", "A change on screen"), ("400", "Something that enters")]
    du = "".join(f'<div><div class="d z4 num">{a}<span class="z2" style="margin-left:12px">ms</span></div><p class="z1 mute" style="margin-top:12px">{b}</p></div>'
                 for a, b in durs)
    body = (title("Motion", at(1, 6, 1, 1))
            + t("Motion is the live dot coming on. Everything else moves as little as it can.", 1, at(7, 12, 1, 1), cls="start mute")
            + block(fr, at(1, 12, 2, 3), "row5 grid-n")
            + block(du, at(1, 9, 4, 5), "row3 grid-n end")
            + t("One easing for everything: a quick start and a long, soft stop. No bounce. The live dot pulses at most once every two seconds, "
                "and only while something is live. With reduced motion on, the dot stays lit and still.", 1, at(1, 9, 6, 6), cls="end mute"))
    K.DOC.add(body, "k", title="Motion", key="motion")


def explainer_frames():
    """Poster frames for the four explainers: a frame from the film once it exists, a still from the launch film until then."""
    out = []
    for n, name, line, look, ph in EXPLAINERS:
        f = explainer_file(n)
        if f:
            dst = os.path.join(K.ADIR, "stills", f"explainer_{n:02d}.jpg")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            import subprocess
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                       capture_output=True, text=True).stdout.strip() or 10)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{min(1.8, dur / 2):.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=720:-2",
                            "-q:v", "3", dst], check=True)
            out.append((n, name, line, look, f"assets/stills/explainer_{n:02d}.jpg", False))
        else:
            out.append((n, name, line, look, still(ph, 720), True))
    return out


def explainers_page():
    frames = explainer_frames()
    cells = "".join(f'<div><div class="shot">{img(src, alt=name)}</div><p class="d z1 num sig" style="margin-top:24px">{n:02d}</p>'
                    f'<p class="z1 w6">{name}</p><p class="z0 mute">{esc(line)}</p></div>' for n, name, line, look, src, ph_ in frames)
    body = (title("Explainer series", at(1, 6, 1, 1))
            + t("Four short films under one mark, each with its own look. Nine by sixteen, with voice-over and original music.", 1,
                at(7, 12, 1, 1), cls="start mute")
            + block(cells, at(1, 12, 2, 6), "row4 grid-n ex4"))
    K.DOC.add(body, "k", title="Explainer series", key="explainers")
    return frames


def launch_page():
    shots = [("0072.png", "Game tonight?"), ("0144.png", "Find a court"), ("0288.png", "See who's playing"), ("0456.png", "Book your slot"),
             ("0544.png", "Then go play"), ("0624.png", "Share the game"), ("0768.png", "End card")]
    cells = "".join(f'<div><div class="shot r16">{img(still(f, 560), alt=nm)}</div><p class="z0 w6 num sig" style="margin-top:12px">{i + 1:02d}</p>'
                    f'<p class="z0">{nm}</p></div>' for i, (f, nm) in enumerate(shots))
    body = (title("Launch film", at(1, 6, 1, 1))
            + t("Seven beats in 26 seconds: a question, the app in four steps, and the end card. There's a 15 second cut for stories and a "
                "12 second version for X.", 1, at(7, 12, 1, 1), cls="start mute")
            + block(cells, at(1, 12, 2, 4), "row7 grid-n", "--nc:4")
            + block("".join(f'<div><div class="d z4 num">{a}<span class="z2" style="margin-left:12px">s</span></div>'
                            f'<p class="z1 mute" style="margin-top:12px">{b}</p></div>' for a, b in
                            (("26", "The launch film, nine by sixteen"), ("15", "The cut for stories and ads"), ("12", "The version for X"))),
                    at(1, 12, 6, 6), "row4 grid-n end"))
    K.DOC.add(body, "k", title="Launch film", key="launch")


def voice_page():
    rules = [("Short", "Verb first, one idea per line", "Book a court"),
             ("Specific", "A place, a time, a distance or a score", "Yaba Court, 7 pm, 1.2 km"),
             ("Local", "Lagos names, Lagos time, Naira", "5-a-side in Surulere"),
             ("Calm", "Sure, fair and friendly. No shouting, no exclamation marks", "Your slot is locked in")]
    cells = "".join(f'<div class="rule"><p class="d z3">{a}</p><p class="z1" style="margin-top:16px">{esc(b)}</p>'
                    f'<p class="z1 w6" style="margin-top:12px;color:{PITCH}">{esc(c)}</p></div>' for a, b, c in rules)
    body = (title("Voice and tone", at(1, 6, 1, 1))
            + t("ARENA talks like the captain who organises the game: short, specific and on your side.", 3, at(1, 9, 2, 3), cls="start")
            + block(cells, at(1, 12, 4, 6), "row4 grid-n end"))
    K.DOC.add(body, "c", title="Voice and tone", key="voice")


def words_page():
    words = [("players", "users"), ("court, pitch", "facility"), ("book a slot", "make a reservation"), ("it's on", "event in progress"),
             ("near you", "in your vicinity"), ("7 pm", "19:00 hrs"), ("₦3,000", "NGN 3000.00"), ("your team", "your squad of sports enthusiasts")]
    li = "".join(f'<li><span class="z2 w6">{esc(a)}</span><span class="z2 mute strike">{esc(b)}</span></li>' for a, b in words)
    body = (title("Words we use", at(1, 6, 1, 1))
            + block('<p class="z0 w6 sig">Write</p><p class="z0 w6 mute">Not</p>', at(1, 12, 2, 2), "wl-h end")
            + f'<ul class="ls wl" style="{at(1, 12, 3, 6)}">{li}</ul>')
    K.DOC.add(body, "k", title="Words we use", key="words")


def copy_page():
    dos = ["Tap the green dot", "There's a game on near you", "It's on in Lekki", "Lights on at 8 tonight", "The game is 2.1 km away",
           "Your slot is locked in"]
    donts = [("The ultimate sports experience!", "Hype that could be anyone's"),
             ("Revolutionising recreation in Lagos", "Nobody talks like this"),
             ("Seamless booking for sports enthusiasts", "Company words. Say what happens"),
             ("Click here to sign up today.", "A weak ask, and a full stop on a headline")]
    dl = "".join(f'<li>{ok_mark(40)}<p class="d z2">{esc(a)}</p></li>' for a in dos)
    nl = "".join(f'<li>{red_mark(40)}<div><p class="z1 w6" style="color:#B7CCBF">{esc(a)}</p><p class="z0 mute">{esc(b)}</p></div></li>' for a, b in donts)
    body = (title("Headlines", at(1, 6, 1, 1))
            + t("Name a place, a time or an action. Keep it to six words, and let the capitals do the shouting.", 1, at(7, 12, 1, 1), cls="start mute")
            + f'<ul class="ls hl" style="{at(1, 7, 2, 6)}">{dl}</ul>'
            + f'<ul class="ls hl hl-n" style="{at(8, 12, 2, 6)}">{nl}</ul>')
    K.DOC.add(body, "n", title="Headlines", key="copy")


# ================================================================================================ 06 files
def files_opener():
    extra = fx(logo("mark", "colour-on-light", h=640), 600, 680, at(8, 12, 1, 6), "hide-n")
    opener("06", "Files", "The files, the credits and what comes next", "s6", tone="c", extra=extra)


def _folder_stats(path):
    n, size = 0, 0
    for root, _, files in os.walk(path):
        for f in files:
            n += 1
            size += os.path.getsize(os.path.join(root, f))
    return n, size


def files_page():
    what = [("logos", "Logos", "The mark, both lockups and the wordmark, as vectors and as pictures in three sizes"),
            ("app-icon", "App icon", "Every size for iOS, Android, the stores and the web"),
            ("status", "Status", "The six badges, and the mark carrying each one"),
            ("pins", "Pins", "The pin for each sport, on dark and light grounds"),
            ("icons", "Icons", "All 32 icons, as vectors and pictures in Black and Chalk"),
            ("tokens", "Design values", "Colours, type sizes and corner radii, ready for design files and code"),
            ("fonts", "Fonts", "Sora, as desktop and web files, with its licence")]
    cells = ""
    tn, ts = 0, 0
    for folder, name, w in what:
        n, s = _folder_stats(os.path.join(F.ASSETS, folder))
        tn += n
        ts += s
        cells += f'<div class="ft"><div class="d z4 num">{n}</div><p class="z1 w6">{name}</p><p class="z0 mute">{esc(w)}</p></div>'
    cells += ('<div class="ft ft-s"><div class="d z4">PDF</div><p class="z1 w6">This book</p>'
              '<p class="z0">As a PDF, and as a web page that works offline</p></div>')
    body = (title("Files", at(1, 6, 1, 1))
            + t(f"Everything in this book ships as a file: {tn} in all, {ts / 1e6:.0f} MB. Use the files as they are, and never redraw from a screenshot.", 1,
                at(7, 12, 1, 1), cls="start mute")
            + block(cells, at(1, 12, 2, 6), "files4 grid-n"))
    K.DOC.add(body, "c", title="Files", key="files")
    return tn, ts


def credits_page(poster_credits):
    rows = {}  # creator -> {"where": set(), "lic": str, "src": str}

    def add(creator, where, lic, src):
        r = rows.setdefault(creator, {"where": [], "lic": lic, "src": src})
        if where not in r["where"]:
            r["where"].append(where)
    srcs = {}
    for folder in ("photos", "scenes", "street", "applications"):
        for c in json.load(open(os.path.join(FINAL, folder, "credits.json")))["items"]:
            srcs[(folder, c["file"])] = c
    for (folder, file), pages in sorted(USED.items(), key=lambda kv: min(kv[1])):
        c = srcs.get((folder, file))
        if not c:
            continue
        pg = sorted(pages)
        add(c["creator"], ("page " if len(pg) == 1 else "pages ") + ", ".join(str(p) for p in pg), c["licence"], c["source"])
    for c in poster_credits:
        ps = sorted({int(m.group(1)) for u in c["used_in"] for m in [re.search(r"poster_(\d+)", u)] if m})
        add(c["creator"], ("poster " if len(ps) == 1 else "posters ") + ", ".join(f"{p:02d}" for p in ps), c["licence"], c["source"])
    items = ""
    for creator in sorted(rows, key=str.lower):
        r = rows[creator]
        where = "; ".join(r["where"])
        site = "Unsplash" if "unsplash" in r["src"] else "StockSnap"
        link = r["src"] if r["src"].startswith("http") else "https://stocksnap.io"
        items += (f'<li><p class="z1 w6">{esc(creator)}</p><p class="z0 mute">{esc(where.capitalize())}</p>'
                  f'<p class="z0"><a href="{link}">{site}</a>, {esc(r["lic"].replace("CC0 1.0", "public domain"))}</p></li>')
    body = (title("Photo credits", at(1, 6, 1, 1))
            + t("With thanks to every photographer. Unsplash photos are used under the Unsplash License, and StockSnap photos are public domain.", 1,
                at(7, 12, 1, 1), cls="start mute")
            + f'<ul class="ls cr" style="{at(1, 12, 2, 6)}">{items}</ul>')
    K.DOC.add(body, "c", title="Photo credits", key="credits")
    return rows


def fonts_page():
    nxt = [("The font is free to use", "The licence lets ARENA use Sora in the app, on the web, in print and in film, and ship it inside the app. "
            "It can't be sold on its own, and a changed version needs a new name."),
           ("Next step: trademark", "The name and the Live Pin haven't been searched or registered yet. A trademark search and registration, in Nigeria "
            "and anywhere else ARENA will launch, is the next step before launch."),
           ("The files win", "If this book and the files ever disagree, the files are right. Note the difference so the book can be fixed.")]
    nl = "".join(f'<div class="rule"><p class="z1 w6{" sig" if i == 1 else ""}">{a}</p><p class="z1" style="margin-top:8px">{esc(b)}</p></div>'
                 for i, (a, b) in enumerate(nxt))
    spec = ('<p class="d z4">Sora</p>'
            '<p class="z1 mute" style="margin-top:20px">ARENA\'s one typeface, for display and text. Copyright 2019 The Sora Project Authors. '
            'SIL Open Font License 1.1</p>')
    wts = "".join(f'<div><p class="{c}" style="font-weight:{w};line-height:1.2">{txt}</p><p class="z0 mute" style="margin-top:10px">{n}, {w}</p></div>'
                  for c, w, txt, n in (("d z2", 800, "ABCDEFGHIJKLM<br>NOPQRSTUVWXYZ<br>0123456789", "ExtraBold"),
                                       ("z2", 600, "Aa Bb Cc Dd Ee Ff<br>Gg Hh Ii Jj Kk Ll<br>0123456789", "SemiBold"),
                                       ("z2", 400, "Aa Bb Cc Dd Ee Ff<br>Gg Hh Ii Jj Kk Ll<br>0123456789", "Regular")))
    body = (title("Typeface and next steps", at(1, 8, 1, 1))
            + block(spec, at(1, 4, 2, 4), "start")
            + block(wts, at(5, 12, 2, 4), "row3 grid-n start")
            + block(nl, at(1, 12, 5, 6), "row3 grid-n end"))
    K.DOC.add(body, "k", title="Typeface and next steps", key="fonts")


def back_cover():
    w = 900
    body = (fx(logo("lockup", "colour-on-dark", w=w), w + 20, round(w / F.logo_aspect("lockup")) + 20, at(1, 12, 2, 4))
            + t("Find a game near you", 2, at(1, 12, 5, 5), cls="start ctr-t mute")
            + block(f'<p class="z0">Brand identity, final edition, December 2026</p>{designed_by(TONES_MUTE, 18)}', at(1, 12, 6, 6), "end back-by"))
    K.DOC.add(body, "k", foot=False, title="Back cover", key="back")


TONES_MUTE = "#A3A8A5"

CSS = f"""
.row6 {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 32px; }}
.row7 {{ display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 32px; align-content: start; }}
.row2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 32px; }}
.st-b {{ height: 176px; }}
.smks {{ align-content: stretch; }}
.smk {{ display: flex; flex-direction: column; align-items: center; gap: 16px; padding: 24px 8px; border-radius: 16px; background: {GRAPH}; }}
.pills {{ display: flex; flex-wrap: wrap; gap: 16px; align-content: end; }}
.pill {{ display: inline-flex; align-items: center; gap: 12px; font-weight: 600; white-space: nowrap; }}
.pins4 {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); grid-template-rows: repeat(2, minmax(0, 1fr)); gap: 32px; }}
.pt {{ display: flex; flex-direction: column; padding: 24px 28px 28px; border-radius: 24px; background: #0B3324; min-width: 0; }}
.pt-r {{ background: transparent; box-shadow: inset 0 0 0 2px #2B5543; }}
.kv2 {{ display: flex; flex-direction: column; gap: 24px; }}
.kv2 li {{ display: grid; grid-template-columns: 200px 1fr; gap: 32px; border-top: 2px solid var(--line); padding-top: 16px; }}
.legend2 {{ display: flex; gap: 32px; flex-wrap: wrap; }}
.lg {{ display: inline-flex; align-items: center; gap: 10px; }}
.lg i {{ width: 36px; height: 0; border-top: 3px dashed; display: inline-block; }}
.hs {{ display: flex; flex-direction: column; align-items: center; gap: 8px; }}
.dvs {{ display: flex; flex-direction: column; gap: 32px; }}
.dv {{ flex: 1; display: grid; grid-template-columns: 260px 1fr; gap: 32px; align-items: center; padding: 0 40px; border-radius: 24px; background: {GRAPH}; }}
.dv-r {{ display: flex; gap: 40px; align-items: center; flex-wrap: wrap; }}
.dv-i {{ display: flex; flex-direction: column; align-items: center; gap: 12px; }}
.isz {{ display: flex; align-items: center; gap: 32px; height: 56px; }}
.isz > span:first-child {{ width: 72px; }}
.isz > span {{ width: 48px; }}
.igs {{ display: flex; flex-direction: column; justify-content: space-between; }}
.ig {{ display: grid; grid-template-columns: {SP(2):.0f}px 1fr; gap: 32px; border-top: 2px solid var(--line); padding-top: 20px; }}
.ig-r {{ display: grid; grid-template-columns: repeat(10, minmax(0, 1fr)); gap: 16px 8px; }}
.ic {{ display: flex; flex-direction: column; align-items: center; gap: 10px; text-align: center; }}
.ic span {{ font-size: 15px; line-height: 1.25; }}
.ink-b {{ color: {BLACK}; }}
.shotc {{ display: flex; flex-direction: column; }}
.shot {{ position: relative; aspect-ratio: 9/16; border-radius: 24px; overflow: hidden; background: var(--panel); box-shadow: 0 0 0 2px #2A2E2C; }}
.shot.r16 {{ border-radius: 16px; }}
.shot > img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.shotc .shot {{ height: 560px; aspect-ratio: auto; width: 315px; }}
.tri {{ display: flex; }}
.tri-c {{ flex: 1 1 0; position: relative; overflow: hidden; }}
.tri-c > img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.cont {{ display: flex; flex-direction: column; }}
.cont > .fx {{ flex: 1; border-radius: 24px; background: var(--panel); }}
.pairs {{ display: flex; gap: 32px; justify-content: flex-end; align-items: center; }}
.pairs .pp {{ height: 820px; }}
.pp {{ position: relative; aspect-ratio: 2/3; border-radius: 8px; overflow: hidden; background: var(--panel); }}
.pp > img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.wall12 {{ display: grid; grid-template-columns: repeat(6, 266px); gap: 32px; justify-content: space-between; align-content: center; }}
.wall8 {{ display: grid; grid-template-columns: repeat(4, 280px); gap: 32px; justify-content: end; align-content: center; }}
.four {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 32px; align-content: center; }}
.chip {{ display: inline-flex; align-items: center; height: 48px; padding: 0 22px; border-radius: 24px; background: rgba(10,11,10,.72); color: {CHALK};
         -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px); }}
.mf {{ height: 200px; border-radius: 16px; background: {GRAPH}; }}
.ex4 .shot {{ height: 560px; width: auto; }}
.ex4 {{ align-content: start; }}
.strike {{ text-decoration: line-through; text-decoration-thickness: 2px; }}
.wl-h {{ display: grid; grid-template-columns: 1fr 1fr; gap: 32px; }}
.wl {{ display: grid; grid-template-columns: 1fr; align-content: space-between; }}
.wl li {{ display: grid; grid-template-columns: 1fr 1fr; gap: 32px; border-top: 2px solid var(--line); padding-top: 14px; }}
.hl {{ display: flex; flex-direction: column; justify-content: space-between; }}
.hl li {{ display: flex; gap: 24px; align-items: center; }}
.hl-n li {{ align-items: flex-start; }}
.hl-n li svg {{ margin-top: 2px; }}
.files4 {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); grid-template-rows: repeat(2, minmax(0, 1fr)); gap: 32px; }}
.ft {{ display: flex; flex-direction: column; justify-content: flex-end; gap: 6px; padding: 28px; border-radius: 24px; background: #FFFFFF; min-width: 0; }}
.ft .d {{ margin-bottom: auto; }}
.ft-s {{ background: {SIGNAL}; color: {BLACK}; }}
.cr {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 28px 32px; align-content: start; }}
.cr li {{ border-top: 2px solid var(--line); padding-top: 12px; }}
.cr a {{ text-decoration: underline; text-underline-offset: 3px; }}
.ctr-t {{ text-align: center; }}
.back-by {{ display: flex; justify-content: space-between; align-items: center; color: var(--mute); }}
.mapfx {{ align-items: flex-start; justify-content: flex-start; }}
"""

NARROW = """
@media screen and (max-width: 999px) {
  .pg .row6, .pg .row7, .pg .row2 { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px 16px; }
  .pg .st-b { height: auto; } .pg .st-b svg { width: 72px; height: 72px; }
  .pg .smk { padding: 12px 4px; } .pg .smk > div > div { transform: scale(.6); }
  .pg .pill { transform-origin: 0 50%; }
  .pg .pills { gap: 8px; } .pg .pills .pill { height: 40px !important; font-size: 15px !important; }
  .pg .pills .pill svg { width: 24px; height: 24px; }
  .pg .pins4, .pg .files4 { grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: none; gap: 12px; }
  .pg .pt { min-height: 200px; padding: 16px; } .pg .pt svg { width: 120px; height: 120px; }
  .pg .kv2 li { grid-template-columns: 1fr; gap: 4px; }
  .pg .dv { grid-template-columns: 1fr; padding: 16px; gap: 12px; } .pg .dv-r { gap: 16px; }
  .pg .dv-i > div { transform: scale(.6); margin: -20px; }
  .pg .ig { grid-template-columns: 1fr; gap: 12px; } .pg .igs { gap: 24px; }
  .pg .ig-r { grid-template-columns: repeat(4, minmax(0, 1fr)); } .pg .ic svg { width: 36px; height: 36px; }
  .pg .shotc .shot { width: 100%; height: auto; aspect-ratio: 9/16; }
  .pg .ex4 .shot { height: auto; aspect-ratio: 9/16; }
  .pg .tri-c { min-height: 100%; }
  .pg .cont > .fx { aspect-ratio: 1; }
  .pg .pairs { display: grid !important; } .pg .pairs .pp { height: auto; }
  .pg .wall12, .pg .wall8 { grid-template-columns: repeat(var(--nc, 2), minmax(0, 1fr)); gap: 12px; }
  .pg .chip { height: 34px; padding: 0 14px; }
  .pg .mf { height: 110px; } .pg .mf svg { width: 80%; height: auto; }
  .pg .wl li, .pg .wl-h { gap: 12px; } .pg .wl { gap: 12px; }
  .pg .hl { gap: 16px; } .pg .hl li { gap: 12px; } .pg .hl li > svg { width: 28px; height: 28px; }
  .pg .ft { padding: 16px; min-height: 160px; }
  .pg .cr { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
  .pg .back-by { flex-direction: column; align-items: flex-start; gap: 12px; }
  .pg .isz { gap: 12px; }
}
"""


def build_rest(doc):
    system_opener()
    status_page()
    status_mark_page()
    pins_page()
    app_icon_page()
    app_icon_spec_page()
    app_icon_devices_page()
    icon_rules_page()
    icon_set_page()

    use_opener()
    product_page()
    notifications_page()
    photo_hero_page()
    photo_mosaic_page()
    photo_donts_page()
    containers_page()
    poster_system_page()
    pc = gallery_pages()
    street_page()
    apps_pages()

    motion_opener()
    motion_page()
    global FRAMES
    FRAMES = explainers_page()
    launch_page()
    voice_page()
    words_page()
    copy_page()

    files_opener()
    global FILES
    FILES = files_page()
    global CREDITS
    CREDITS = credits_page(pc)
    fonts_page()
    back_cover()


FRAMES = []
FILES = (0, 0)
CREDITS = {}
