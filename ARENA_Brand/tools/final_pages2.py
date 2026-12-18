"""Pages for parts 02 to 05 of the final ARENA brand identity: colour and type, the system, the brand in use, and
voice with the files. Same kit and rules as final_pages.py. Logos, pins and icons are only drawn from their files."""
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
from final_kit import (ML, MR, MT, G, TOP, BOT, W, H, X, SP, PAPER, PANEL, LINE, MUTE, DPANEL, DLINE, DMUTE, DSUB,  # noqa: E402
                       NSUB, GRAPH, esc, tidy, title, lede, box, label, cross, tick, designed_by)
from final_pages import photo, img, pref, logo, BLACK, NIGHT, PITCH, LIVE, CHALK, MINT, STONE  # noqa: E402

HAIR = f"box-shadow:inset 0 0 0 1px {DLINE}"
HAIRL = f"box-shadow:inset 0 0 0 1px {LINE}"
SPORTS = [("football", "Football (5-a-side)"), ("basketball", "Basketball"), ("tennis", "Tennis"), ("padel", "Padel"),
          ("volleyball", "Volleyball"), ("track", "Track and field"), ("swimming", "Swimming")]
_uid = [0]


def uid(p="u"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def kv(rows, key_w=120, size=17, keycls="cap"):
    return "".join(f'<li class="kv" style="grid-template-columns:{key_w}px 1fr"><span class="{keycls}">{esc(a)}</span>'
                   f'<span style="font-size:{size}px">{esc(b)}</span></li>' for a, b in rows)


def pin_svg(sport, h=48, body=CHALK, dot=True):
    """A sport pin from 06_Brand_Elements/icons/pins_by_sport, recoloured. Without the dot its cut stays."""
    s = open(os.path.join(F.PINS, f"pin_{sport}_night.svg")).read()
    ps = re.findall(r'<path fill="([^"]*)" d="([^"]*)"', s)
    out = f'<path fill="{body}" d="{ps[0][1]}"/>' + (f'<path fill="{LIVE}" d="{ps[1][1]}"/>' if dot else "")
    return f'<svg viewBox="0 0 48 48" width="{h}" height="{h}" style="display:block">{out}</svg>'


def pill(key, text, bg=CHALK, fg=BLACK, h=36, fs=14, b=20):
    return (f'<span style="display:inline-flex;align-items:center;gap:8px;height:{h}px;padding:0 {h * .44:.0f}px 0 {(h - b) / 2:.0f}px;'
            f'border-radius:{h / 2:.0f}px;background:{bg};color:{fg};font-size:{fs}px;font-weight:600;white-space:nowrap">'
            f'<span style="flex:none">{T.badge(key, b)}</span>{esc(text)}</span>')


def still(name, long=720):
    return K.A.jpg(os.path.join(F.STILLS, name), f"stills/{name.rsplit('.', 1)[0]}", long, q=84)


def rounded_icon(size, r=0.2237, **kw):
    return (f'<div style="width:{size}px;height:{size}px;border-radius:{size * r:.1f}px;overflow:hidden;flex:none">'
            f'{F.appicon_svg(size, xmlns=False, **kw)}</div>')


# ================================================================================================ 02 colour and type
def colour_hero():
    bands = [("Live", LIVE, 3, BLACK), ("Mint", MINT, 4, BLACK), ("Pitch", PITCH, 6, BLACK), ("Chalk", CHALK, 12, BLACK),
             ("Night", NIGHT, 20, CHALK)]
    y = 495.0
    out = f'<div class="a num" style="left:40px;top:{y - 36:.0f}px;font-size:14px;font-weight:600;color:{DSUB}">Black 55%</div>'
    for name, c, pct, ink in bands:
        h = 900 * pct / 100
        out += (f'<div class="a" style="left:0;right:0;top:{y:.0f}px;height:{h + .5:.0f}px;background:{c}">'
                f'<span class="a num" style="left:40px;top:{(h - 20) / 2:.0f}px;font-size:14px;line-height:20px;font-weight:600;color:{ink}">{name} {pct}%</span></div>')
        y += h
    spec = (f'<div class="a" style="left:40px;top:104px;display:flex;gap:56px;align-items:flex-end">'
            f'<div><div class="d" style="font-size:248px;line-height:.8;color:{CHALK}">A</div><div class="cap" style="margin-top:28px;color:{DMUTE}">Archivo Expanded, display</div></div>'
            f'<div><div style="font-family:T;font-weight:600;font-size:248px;line-height:.8;letter-spacing:-.02em;color:{CHALK}">Aa</div>'
            f'<div class="cap" style="margin-top:28px;color:{DMUTE}">Inter Tight, text</div></div></div>')
    return out + spec


def palette_page(doc):
    tw = (SP(12) - 6 * G) / 7
    kw = {"Black": "Base", "Night": "Second ground", "Pitch": "Courts and states", "Live": "Signal", "Chalk": "Type, light ground",
          "Mint": "Light panels", "Stone": "Secondary text"}
    out = ""
    for i, (name, hx, role, ink) in enumerate(F.PALETTE):
        left = ML + i * (tw + G)
        out += box(left, TOP, tw, 296, f'<div class="a" style="left:16px;bottom:14px;font-size:14px;font-weight:600;color:{ink}">{kw[name]}</div>',
                   bg=hx, cls="tile", extra=HAIR if hx == BLACK else "")
        r, g, b = F.hex_rgb(hx)
        c, m, y, k = F.cmyk(hx)
        rows = [("HEX", hx), ("RGB", f"{r} {g} {b}"), ("CMYK", f"{c} {m} {y} {k}")]
        li = "".join(f'<li class="kv" style="grid-template-columns:44px 1fr;gap:8px;padding:8px 0"><span class="cap">{a}</span>'
                     f'<span class="num" style="font-size:14px">{v}</span></li>' for a, v in rows)
        out += (f'<div class="a" style="left:{left:.0f}px;top:{TOP + 316}px;width:{tw:.0f}px"><div class="lab">{name}</div>'
                f'<ul class="rows" style="margin-top:10px">{li}</ul><p class="cap" style="margin-top:12px">{esc(tidy(role))}</p></div>')
    body = f"""{title("Colour palette")}
      {lede("Seven colours. Black is the base and Night the second ground, and Live green is kept for signals. The CMYK values are a starting point, so check a printed proof before every run.")}
      {out}"""
    doc.add(body, "dark", title="Colour palette", key="palette")


def verdict(r):
    if r >= 7:
        return "Any size, AAA"
    if r >= 4.5:
        return "Any size, AA"
    if r >= 3:
        return "24 px and larger only"
    return "Never for text"


def dark_first_page(doc):
    ratio = [("Black", BLACK, 55), ("Night", NIGHT, 20), ("Chalk", CHALK, 12), ("Pitch", PITCH, 6), ("Mint", MINT, 4), ("Live", LIVE, 3)]
    bw = SP(12)
    segs = "".join(f'<div style="width:{bw * p / 100:.1f}px;height:100%;background:{c};flex:none"></div>' for _, c, p in ratio)
    bar = (f'<div class="a" style="left:{ML}px;top:{TOP}px;width:{bw:.0f}px;height:88px;border-radius:16px;overflow:hidden;display:flex;'
           f'outline:1px solid {DLINE}">{segs}</div>')
    legend = "".join(f'<span style="display:inline-flex;align-items:center;gap:8px"><span style="width:12px;height:12px;border-radius:3px;background:{c};'
                     f'outline:1px solid {DLINE}"></span><span class="num">{n} {p}%</span></span>' for n, c, p in ratio)
    legend = f'<div class="a" style="left:{ML}px;top:{TOP + 104}px;display:flex;gap:32px;font-size:14px;color:{DSUB}">{legend}<span style="color:{DMUTE}">Share of a typical screen, poster or video frame</span></div>'
    pairs = [("Chalk on Black", CHALK, BLACK, "Headlines, body text and the logo"),
             ("Chalk on Night", CHALK, NIGHT, "Cards, panels and the app icon"),
             ("Stone on Black", STONE, BLACK, "Secondary text and captions"),
             ("Live on Black", LIVE, BLACK, "Live labels and big numbers"),
             ("Black on Chalk", BLACK, CHALK, "The light variant"),
             ("Black on Pitch", BLACK, PITCH, "Available and booked pills"),
             ("Black on Live", BLACK, LIVE, "Live badges and the main button"),
             ("Live on Chalk", LIVE, CHALK, "The dot only. Never text")]
    tw, th = SP(3), 124
    out = f'<div class="a lab" style="left:{ML}px;top:{TOP + 168}px">Text on each ground, checked for contrast</div>'
    for i, (name, ink, bg, use) in enumerate(pairs):
        r_, c_ = divmod(i, 4)
        left, top = ML + c_ * (tw + G), TOP + 208 + r_ * (th + 76)
        ratio_v = T.contrast(ink, bg)
        inner = (f'<div class="a" style="left:20px;top:18px;color:{ink}"><div style="font-size:24px;font-weight:600;line-height:1.25">Kick-off 7 pm</div>'
                 f'<div style="font-size:17px;margin-top:4px">Yaba Court, 1.2 km away</div></div>'
                 f'<div class="a num" style="right:20px;top:20px;font-size:17px;font-weight:600;color:{ink}">{ratio_v:.1f} : 1</div>')
        out += box(left, top, tw, th, inner, bg=bg, cls="tile", extra=HAIR if bg == BLACK else "")
        out += (f'<div class="a" style="left:{left:.0f}px;top:{top + th + 12}px;width:{tw:.0f}px"><div class="lab" style="font-size:14px">{name}</div>'
                f'<div class="cap">{verdict(ratio_v)}. {esc(use)}</div></div>')
    body = f"""{title("Dark first")}
      {lede("ARENA's base is dark. Black and Night carry most of every screen, poster and video, and Chalk is the secondary ground for the light variant.")}
      {bar}{legend}{out}"""
    doc.add(body, "dark", title="Dark first", key="darkfirst")


def display_type_page(doc):
    rows = [("Typeface", "Archivo, at the expanded width (125)"), ("Weight", "800, the only weight for display"),
            ("Case", "Capitals, always. Type in sentence case and let the style set the caps"),
            ("Tracking", "−0.5% from 40 to 56 px, −1.2% at poster size"), ("Leading", "1.0 to 1.08, and 0.94 on posters"),
            ("Use it for", "Headlines, scores, prices, distances, video titles"), ("Not for", "Body text, labels or anything under 20 px"),
            ("Licence", "SIL Open Font License 1.1")]
    body = f"""{title("Display type")}
      {lede("Archivo Expanded in capitals: wide, heavy and calm, like the lettering on a scoreboard. It carries every headline.")}
      <div class="a d" style="left:{ML}px;top:{TOP}px;width:{SP(8):.0f}px;font-size:80px;line-height:.98;letter-spacing:-.01em;color:{CHALK}">There's a game on near you</div>
      <div class="a d" style="left:{ML}px;top:{TOP + 236}px;width:{SP(8):.0f}px;font-size:40px;line-height:1.16;color:{DSUB};letter-spacing:.01em">ABCDEFGHIJKLM<br>NOPQRSTUVWXYZ<br>0123456789 ₦ &amp; ’ , . – ?</div>
      <div class="a" style="left:{ML}px;top:{TOP + 444}px;display:flex;gap:56px;align-items:baseline">
        <span class="d num" style="font-size:56px;color:{LIVE}">7–5</span><span class="d num" style="font-size:56px;color:{CHALK}">₦3,000</span>
        <span class="d num" style="font-size:56px;color:{CHALK}">1.2 km</span><span class="d num" style="font-size:56px;color:{CHALK}">7 pm</span></div>
      <div class="a cap" style="left:{ML}px;top:{TOP + 524}px">Numbers set in display: a score, a price, a distance, a time</div>
      <ul class="rows a" style="left:{X(9):.0f}px;top:{TOP - 12}px;width:{SP(4):.0f}px">{kv(rows, 104, 17)}</ul>"""
    doc.add(body, "dark", title="Display type", key="display")


def text_type_page(doc):
    rows = [("Typeface", "Inter Tight"), ("Weights", "400 for text, 500 for labels and buttons, 600 for titles and emphasis"),
            ("Case", "Sentence case everywhere"), ("Figures", "Tabular in lists, prices, times and scores"),
            ("Money", "₦ before the number, no space: ₦3,000"), ("Time", "7 pm, 7:30 pm, Thursday 18 December"),
            ("Licence", "SIL Open Font License 1.1")]
    wts = "".join(f'<div style="width:{SP(2) + 40:.0f}px"><div style="font-size:24px;font-weight:{w};line-height:1.25">Book a court</div>'
                  f'<div class="cap" style="margin-top:4px">{n} {w}</div></div>' for n, w in (("Regular", 400), ("Medium", 500), ("SemiBold", 600)))
    body = f"""{title("Text type")}
      {lede("Inter Tight for everything you read, from a 14 px caption to a long paragraph. It sits close to the display face.")}
      <div class="a" style="left:{ML}px;top:{TOP}px;width:{SP(8):.0f}px">
        <div style="font-size:40px;font-weight:600;line-height:1.1;letter-spacing:-.015em">Yaba Court, basketball, floodlit</div>
        <p style="font-size:20px;line-height:1.45;margin-top:20px;width:{SP(6):.0f}px">8 people are playing right now, 1.2 km away. Two slots are left at 7 pm, ₦3,000 each. Book one and bring your team.</p>
        <div style="display:flex;gap:{G}px;margin-top:40px">{wts}</div>
        <div class="num" style="font-size:40px;font-weight:500;margin-top:40px;display:flex;gap:48px;letter-spacing:-.01em"><span>₦3,000</span><span>7:00 pm</span><span>1.2 km</span><span>4–3</span></div>
        <div class="cap" style="margin-top:6px">Tabular figures, so prices and scores line up in a list</div>
        <div style="font-size:20px;line-height:1.5;margin-top:28px;color:{MUTE}">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz 0123456789 ₦ &amp; @ ( ) , . : – ’</div></div>
      <ul class="rows a" style="left:{X(9):.0f}px;top:{TOP - 12}px;width:{SP(4):.0f}px">{kv(rows, 88, 17)}</ul>"""
    doc.add(body, "light", title="Text type", key="text")


def type_scale_page(doc):
    rows = [(56, "d", "Find a game", "Archivo 800, caps, leading 1.04", "Section openers, poster subheads"),
            (40, "d", "Book your slot", "Archivo 800, caps, leading 1.08", "Page titles"),
            (24, "t600", "Yaba Court, 7 pm tonight", "Inter Tight 600, leading 1.25", "Card titles and key lines"),
            (20, "t400", "Two slots left at 7 pm, ₦3,000 each", "Inter Tight 400, leading 1.45", "Intros and ledes"),
            (17, "t400", "8 people are playing right now, 1.2 km away", "Inter Tight 400 and 600, leading 1.5", "Body text and labels"),
            (14, "t400", "Basketball, floodlit, open till 11 pm", "Inter Tight 400, leading 1.45", "Captions, meta and footnotes")]
    li = ""
    for size, kind, sample, spec, use in rows:
        st = (f'font-size:{size}px;line-height:1.05' if kind == "d" else
              f'font-size:{size}px;font-weight:{kind[1:]};line-height:1.3')
        cls = ' class="d"' if kind == "d" else ""
        li += (f'<li style="display:grid;grid-template-columns:72px {SP(7) - 72 - G:.0f}px 1fr;gap:{G}px;align-items:center;padding:11px 0">'
               f'<span class="num" style="font-size:17px;font-weight:600">{size}</span><span{cls} style="{st};white-space:nowrap">{esc(sample)}</span>'
               f'<span><span style="font-size:14px;font-weight:600">{esc(spec)}</span><br><span class="cap">{esc(use)}</span></span></li>')
    rules = [("Capitals for display", "Archivo is always in capitals. Type it in sentence case and let the style set the caps"),
             ("No full stop on one line", "Headlines, captions and buttons end without one. Paragraphs keep theirs"),
             ("45 to 75 characters", "Keep lines of body text in that range. Wide columns get a max width, not bigger type"),
             ("Fallbacks", "Archivo, then system-ui, then sans-serif. Inter Tight the same. Both fonts are in 07_Final_Assets/fonts")]
    rl = "".join(f'<div style="width:{SP(3):.0f}px;border-top:1px solid {LINE};padding-top:12px"><div class="lab">{a}</div>'
                 f'<div class="cap" style="margin-top:4px">{esc(b)}</div></div>' for a, b in rules)
    body = f"""{title("Type scale")}
      {lede("Six sizes, nothing in between. Sizes are in px at 1600 px wide and scale with the layout.")}
      <ul class="rows a" style="left:{ML}px;top:{TOP - 16}px;width:{SP(12):.0f}px">{li}</ul>
      <div class="a" style="left:{ML}px;top:{BOT - 112}px;display:flex;gap:{G}px">{rl}</div>"""
    doc.add(body, "light", title="Type scale", key="scale")


# ================================================================================================ 03 system
def pins_hero():
    roads = [("M-40 180 C 200 220, 420 150, 840 210", 22), ("M120 -20 C 160 300, 90 600, 180 940", 18),
             ("M-40 600 C 260 560, 520 650, 840 590", 26), ("M520 -20 C 480 260, 600 520, 560 940", 16),
             ("M-40 410 L 840 380", 10), ("M300 -20 L 380 940", 8), ("M-40 820 C 300 780, 600 860, 840 800", 12),
             ("M700 -20 C 660 300, 760 600, 720 940", 8)]
    svg = "".join(f'<path d="{d}" fill="none" stroke="{CHALK}" stroke-opacity=".07" stroke-width="{w}" stroke-linecap="round"/>' for d, w in roads)
    pins = [("football", 236, 236, 168, True), ("basketball", 520, 96, 104, False), ("tennis", 64, 470, 104, False),
            ("padel", 470, 470, 128, False), ("volleyball", 620, 700, 88, False), ("swimming", 176, 700, 88, False),
            ("track", 380, 330, 72, False)]
    out = f'<div class="a" style="inset:0;background:{NIGHT}"></div><svg class="a" style="left:0;top:0" width="788" height="900">{svg}</svg>'
    for sport, x, y, h, live in pins:
        out += f'<div class="a" style="left:{x}px;top:{y}px">{pin_svg(sport, h, CHALK, dot=live)}</div>'
    out += f'<div class="a" style="left:420px;top:262px">{pill("live", "Live now, Yaba Court", h=40, fs=14, b=22)}</div>'
    return out


def status_page(doc):
    tw = (SP(12) - 5 * G) / 6
    glyphs = {"live": "Pulse, a dot in a ring", "available": "Open ring", "booked": "Tick", "full": "Three rising bars",
              "ask": "Question mark", "closed": "Bar"}
    out = ""
    for i, (key, name, fill, g, outline, meaning) in enumerate(T.STATUS):
        left = ML + i * (tw + G)
        out += box(left, TOP, tw, 196, f'<div class="a center" style="inset:0">{T.badge(key, 64)}</div>', bg=PANEL, cls="tile")
        out += box(left, TOP + 208, tw, 100, f'<div class="a center" style="inset:0">{T.badge(key, 44)}</div>', bg=BLACK, cls="tile")
        out += (f'<div class="a" style="left:{left:.0f}px;top:{TOP + 328}px;width:{tw:.0f}px"><div class="lab">{name}</div>'
                f'<div class="cap" style="margin-top:2px">{esc(meaning)}</div>'
                f'<ul class="rows" style="margin-top:12px">'
                f'<li class="kv" style="grid-template-columns:48px 1fr;gap:8px;padding:8px 0"><span class="cap">Fill</span><span class="num" style="font-size:14px">{fill}{", ring" if outline else ""}</span></li>'
                f'<li class="kv" style="grid-template-columns:48px 1fr;gap:8px;padding:8px 0"><span class="cap">Glyph</span><span style="font-size:14px">{glyphs[key]}</span></li></ul></div>')
    rules = [("Never colour alone", "Each status has its own glyph, so it reads in greyscale and for people who don't see red and green apart"),
             ("Badges only", "Status colours appear on badges and pills. Never on the pin, the wordmark, buttons or backgrounds"),
             ("One at a time", "A pin or a card shows one status: the most urgent one. Live beats Booked, Booked beats Available")]
    rl = "".join(f'<div style="width:{SP(4):.0f}px;border-top:1px solid {LINE};padding-top:12px"><div class="lab">{a}</div>'
                 f'<div class="cap" style="margin-top:4px">{esc(b)}</div></div>' for a, b in rules)
    body = f"""{title("Status system")}
      {lede("Six statuses tell people what's happening at a court before they tap. Each is a colour and a glyph, drawn as a round badge.")}
      {out}
      <div class="a" style="left:{ML}px;top:{BOT - 100}px;display:flex;gap:{G}px">{rl}</div>"""
    doc.add(body, "light", title="Status system", key="status")


def status_mark_page(doc):
    tw, th = (SP(12) - 5 * G) / 6, 200
    texts = {"live": "Live, 8 playing", "available": "Available at 6 pm", "booked": "Booked, Thu 7 pm", "full": "Full tonight",
             "ask": "Ask the venue", "closed": "Closed till Friday"}
    out = ""
    for r, (bg, scheme, ink, extra) in enumerate(((BLACK, "colour-on-dark", CHALK, HAIR), (CHALK, "colour-on-light", BLACK, ""))):
        for i, s in enumerate(T.STATUS):
            inner = (f'<div class="a center" style="left:0;right:0;top:4px;bottom:44px">{F.mark_status_html(s[0], 104, scheme, bg)}</div>'
                     f'<div class="a" style="left:20px;bottom:16px;font-size:17px;font-weight:600;color:{ink}">{s[1]}</div>')
            out += box(ML + i * (tw + G), TOP + r * (th + G), tw, th, inner, bg=bg, cls="tile", extra=extra)
    for r, (bg, pbg, fg, extra) in enumerate(((DPANEL, DLINE, CHALK, ""), (CHALK, PANEL, BLACK, ""))):
        pills = "".join(pill(s[0], texts[s[0]], pbg, fg) for s in T.STATUS)
        out += box(ML, TOP + 2 * (th + G) + r * (72 + 16), SP(12), 72,
                   f'<div class="a" style="left:24px;right:24px;top:0;bottom:0;display:flex;align-items:center;justify-content:space-between">{pills}</div>',
                   bg=bg, cls="tile", extra=extra)
    body = f"""{title("Status on the mark")}
      {lede("On the mark, a status badge takes the live dot's place, inside its cut, with a ring in the ground colour. The pin never changes. In lists and cards, the badge leads a pill.")}
      {out}"""
    doc.add(body, "dark", title="Status on the mark", key="statusmark")


def pins_page(doc):
    tw, th = SP(3), (BOT - TOP - G) / 2
    out = ""
    for i, (sport, name) in enumerate(SPORTS):
        r, c = divmod(i, 4)
        inner = (f'<div class="a center" style="left:0;right:0;top:8px;bottom:72px">{pin_svg(sport, 172, CHALK)}</div>'
                 + label(name, f"pins/pin-{sport}-chalk.svg", CHALK, NSUB, bottom=20))
        out += box(ML + c * (tw + G), TOP + r * (th + G), tw, th, inner, bg=NIGHT, cls="tile")
    rule = (f'<div class="a" style="left:24px;right:24px;top:24px"><div class="lab">Adding a sport</div>'
            f'<p style="font-size:17px;line-height:1.5;color:{DSUB};margin-top:8px">Keep the head, the point and the dot. Draw the court from above '
            f'in the 22 × 13 window where the pitch was, with lines 1.6 units thick. Never a ball or a player instead.</p></div>'
            f'<div class="a cap" style="left:24px;right:24px;bottom:20px">Map pins at 32 to 48 px. Below 32, use the plain mark</div>')
    out += box(ML + 3 * (tw + G), TOP + th + G, tw, th, rule, bg=DPANEL, cls="tile", extra=HAIR)
    body = f"""{title("Pins by sport")}
      {lede("One pin for every sport. The head, the point and the dot never change. Only the court inside does, seen from above like the pitch.")}
      {out}"""
    doc.add(body, "dark", title="Pins by sport", key="pins")


def app_icon_page(doc):
    S = 456
    u = S / 76  # px per unit
    grid = "".join(f'<line x1="{v}" y1="-14" x2="{v}" y2="62" stroke="{CHALK}" stroke-opacity=".10" stroke-width=".12"/>'
                   f'<line x1="-14" y1="{v}" x2="62" y2="{v}" stroke="{CHALK}" stroke-opacity=".10" stroke-width=".12"/>' for v in range(-14, 63, 4))
    over = (grid + f'<rect x="6" y="1.25" width="38.75" height="45.25" fill="none" stroke="{CHALK}" stroke-width=".22" stroke-dasharray=".8 .8"/>'
            f'<circle cx="24" cy="24" r="{66 / 72 * 38:.2f}" fill="none" stroke="{LIVE}" stroke-width=".25" stroke-dasharray="1.2 1"/>'
            f'<rect x="-14" y="-14" width="76" height="76" rx="{76 * .2237:.2f}" fill="none" stroke="{MINT}" stroke-width=".25" stroke-dasharray="1.2 1"/>')
    icon = (f'<svg viewBox="-14 -14 76 76" width="{S}" height="{S}" style="display:block;border-radius:16px">'
            f'<rect x="-14" y="-14" width="76" height="76" fill="{NIGHT}"/><path fill="{CHALK}" d="{F.MARK[1][0][1]}"/>'
            f'<path fill="{LIVE}" d="{F.MARK[1][1][1]}"/>{over}</svg>')
    pw, ph = SP(6), BOT - TOP
    ox, oy = (pw - S) / 2, 56
    leg = lambda col, t: (f'<span style="display:inline-flex;align-items:center;gap:8px"><span style="width:32px;height:16px;border-radius:4px;background:{NIGHT};'
                          f'display:inline-flex;align-items:center;justify-content:center"><span style="width:20px;border-top:2px dashed {col}"></span></span>{t}</span>')
    inner = (f'<div class="a" style="left:{ox:.0f}px;top:{oy}px">{icon}</div>'
             f'<div class="a cap" style="left:{ox:.0f}px;top:{oy + S + 20}px;display:flex;gap:24px;flex-wrap:wrap;width:{S}px;color:{MUTE}">'
             f'{leg(LIVE, "Android safe circle, 66 dp")}{leg(MINT, "iOS corner, drawn by the system")}{leg(CHALK, "The mark box")}</div>')
    rows = [("Ground", "Night, flat, edge to edge"), ("Pin", "Chalk, from the mark file, centred on its 48-unit grid in a 76-unit square"),
            ("Dot", "Live green, at every size"), ("Pin height", "59.5% of the icon"),
            ("iOS", "One 1024 px square with no corners. Dark and tinted versions too"),
            ("Android", "108 dp adaptive icon. The pin stays inside the 66 dp safe circle"),
            ("Web", "favicon.svg and .ico, 16 to 48 px, 180 px touch icon, 192 and 512 px"),
            ("Files", "07_Final_Assets/app-icon")]
    sizes = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px;justify-content:flex-end">{rounded_icon(s)}'
                    f'<span class="cap num">{s}</span></div>' for s in (120, 80, 60, 40, 29))
    body = f"""{title("App icon")}
      {lede("The mark on Night, with the dot lit. One master drawing makes every size for iOS, Android and the web.")}
      {box(ML, TOP, pw, ph, inner, bg=PANEL)}
      <ul class="rows a" style="left:{X(7):.0f}px;top:{TOP - 12}px;width:{SP(6):.0f}px">{kv(rows, 96, 17)}</ul>
      <div class="a" style="left:{X(7):.0f}px;bottom:{H - BOT}px;display:flex;gap:32px;align-items:flex-end">{sizes}</div>"""
    doc.add(body, "light", title="App icon", key="appicon")


def app_icon_devices_page(doc):
    # home screen: neutral tiles, ARENA among them
    greys = ["#3A403C", "#4B524E", "#2F3532", "#59605B", "#434A46"]
    cells = ""
    n = 0
    for r in range(5):
        for c in range(4):
            if (r, c) == (1, 1):
                cells += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px">{rounded_icon(56)}'
                          f'<span style="font-size:11px;color:{CHALK}">ARENA</span></div>')
            else:
                cells += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px"><div style="width:56px;height:56px;border-radius:12.5px;background:{greys[n % 5]}"></div>'
                          f'<span style="width:34px;height:6px;border-radius:3px;background:#3A403C;margin-top:4px"></span></div>')
                n += 1
    dock = "".join(f'<div style="width:56px;height:56px;border-radius:12.5px;background:{g}"></div>' for g in greys[:4])
    phone = (f'<div style="width:300px;height:608px;border-radius:48px;background:{BLACK};padding:10px;box-shadow:0 0 0 1px {DLINE}">'
             f'<div style="position:relative;width:100%;height:100%;border-radius:38px;background:#1C211F;overflow:hidden">'
             f'<div style="display:flex;justify-content:space-between;padding:16px 28px 0;font-size:13px;font-weight:600;color:{CHALK}"><span>9:41</span><span style="opacity:.8">5G</span></div>'
             f'<div style="display:grid;grid-template-columns:repeat(4,56px);justify-content:space-between;row-gap:18px;padding:28px 22px 0">{cells}</div>'
             f'<div style="position:absolute;left:12px;right:12px;bottom:12px;height:84px;border-radius:28px;background:rgba(243,241,234,.08);display:flex;align-items:center;justify-content:space-around">{dock}</div></div></div>')
    pw = SP(5)
    left = box(ML, TOP, pw, BOT - TOP, f'<div class="a center" style="inset:0">{phone}</div>', bg=DPANEL)
    rw = SP(7)
    ph = (BOT - TOP - 2 * G) / 3

    def row(i, name, note, items):
        cells = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:10px">{el}<span class="cap">{esc(t)}</span></div>' for el, t in items)
        return box(X(6), TOP + i * (ph + G), rw, ph,
                   f'<div class="a" style="left:24px;top:24px;width:200px"><div class="lab">{name}</div><div class="cap" style="margin-top:4px">{esc(note)}</div></div>'
                   f'<div class="a" style="left:248px;right:24px;top:0;bottom:0;display:flex;align-items:center;gap:40px">{cells}</div>', bg=DPANEL)

    def masked(r):
        return f'<div style="width:88px;height:88px;border-radius:{r};overflow:hidden">{F.appicon_svg(88, xmlns=False)}</div>'
    android = [(masked("50%"), "Circle"), (masked("32%"), "Squircle"), (masked("18%"), "Rounded square"), (masked("50% 50% 50% 14%"), "Teardrop")]
    ios = [(rounded_icon(88), "Default"), (rounded_icon(88, bg=BLACK), "Dark"),
           (rounded_icon(88, bg="#111111", body="#E6E6E6", dot="#E6E6E6"), "Tinted")]
    tab = (f'<div style="display:flex;align-items:center;gap:10px;height:40px;padding:0 16px;border-radius:12px 12px 0 0;background:#2A2E2C;'
           f'font-size:14px;color:{CHALK}">{F.appicon_svg(16, xmlns=False, bg=NIGHT)}ARENA, find a game near you</div>')
    stat = (f'<div style="display:flex;align-items:center;gap:10px;height:40px;padding:0 16px;border-radius:20px;background:#2A2E2C;font-size:14px;color:{CHALK}">'
            f'<span>9:41</span>{logo("mark", "chalk", h=18)}</div>')
    small = [(tab, "Browser tab, favicon"), (stat, "Android status bar, one colour")]
    body = f"""{title("App icon in use")}
      {lede("On the home screen the dot is the only bright point in a row of icons. The system crops the corners, so the master stays square.")}
      {left}
      {row(0, "Android", "The launcher picks the shape. The pin sits inside every one", android)}
      {row(1, "iOS", "Default, dark and tinted, all from the same drawing", ios)}
      {row(2, "Small sizes", "One colour where the system asks for it", small)}"""
    doc.add(body, "dark", title="App icon in use", key="appdevices")


def icon_rules_page(doc):
    S = 432
    u = S / 24
    lines = "".join(f'<line x1="{v}" y1="0" x2="{v}" y2="24" stroke="{LINE}" stroke-width="{1 / u:.3f}"/>'
                    f'<line x1="0" y1="{v}" x2="24" y2="{v}" stroke="{LINE}" stroke-width="{1 / u:.3f}"/>' for v in range(25))
    over = (f'<svg class="a" style="left:0;top:0" viewBox="0 0 24 24" width="{S}" height="{S}">{lines}'
            f'<rect x="2" y="2" width="20" height="20" fill="none" stroke="{PITCH}" stroke-width="{1.5 / u:.3f}" stroke-dasharray=".25 .2"/></svg>')
    pw, ph = SP(6), BOT - TOP
    ox, oy = (pw - S) / 2, 64
    inner = (f'<div class="a" style="left:{ox:.0f}px;top:{oy}px;width:{S}px;height:{S}px">{over}'
             f'<div class="a" style="left:0;top:0">{F.icon_svg("sports/football.svg", S, BLACK)}</div></div>'
             f'<div class="a cap" style="left:{ox:.0f}px;top:{oy + S + 20}px;width:{S}px;display:flex;justify-content:space-between">'
             f'<span>Football, 24-unit grid at 18 ×</span><span style="color:{PITCH}">Live area, 2 to 22</span></div>')
    rows = [("Grid", "24 × 24. Draw inside 2 to 22"), ("Stroke", "1.75 at 24 px, round caps and round joins"),
            ("Corners", "Radius 2 on rectangles, like the pin's rounded pitch"), ("Dots", "Radius 1.25 or larger, so they hold at 16 px"),
            ("Sports", "The court or pitch seen from above, like the pin"),
            ("Colour", "One colour, from the text beside it. Status icons keep their own colours"),
            ("Sizes", "16, 20, 24 and 32 px. Bigger than 32, set the icon in a tile instead")]
    ics = ["sports/football.svg", "navigation/search.svg", "amenities/floodlights.svg", "navigation/bookings.svg", "navigation/map.svg"]
    sz = "".join(f'<div style="display:flex;align-items:center;gap:20px;height:40px"><span class="cap num" style="width:40px">{s} px</span>'
                 + "".join(f'<span style="width:40px;display:flex;justify-content:center">{F.icon_svg(i, s, BLACK)}</span>' for i in ics) + "</div>"
                 for s in (16, 20, 24, 32))
    body = f"""{title("Icon rules")}
      {lede("Thirty-two icons drawn to the same grid, stroke and corners as the pin, so they sit next to the logo without a seam.")}
      {box(ML, TOP, pw, ph, inner, bg=PANEL)}
      <ul class="rows a" style="left:{X(7):.0f}px;top:{TOP - 12}px;width:{SP(6):.0f}px">{kv(rows, 88, 17)}</ul>
      <div class="a" style="left:{X(7):.0f}px;bottom:{H - BOT}px">{sz}</div>"""
    doc.add(body, "light", title="Icon rules", key="iconrules")


def icon_set_page(doc):
    man = json.load(open(os.path.join(F.ICONS, "icons.json")))
    groups = [("sports", "Sports"), ("amenities", "Amenities"), ("navigation", "Navigation"), ("status", "Status")]
    out = ""
    y = TOP
    for gk, gn in groups:
        items = [m for m in man if m["group"] == gk]
        cells = "".join(f'<div style="width:116px;display:flex;flex-direction:column;align-items:center;gap:10px">'
                        f'{F.icon_svg(m["file"][4:], 40, CHALK)}<span style="font-size:14px;line-height:1.3;text-align:center;color:{DMUTE}">{esc(m["label"])}</span></div>'
                        for m in items)
        out += (f'<div class="a" style="left:{ML}px;right:{MR}px;top:{y}px;display:flex;align-items:flex-start;border-top:1px solid {DLINE};padding-top:20px">'
                f'<div style="width:{SP(2) + G:.0f}px;flex:none"><div class="lab">{gn}</div><div class="cap num">{len(items)} icons</div></div>'
                f'<div style="display:flex;flex-wrap:wrap;gap:16px 0">{cells}</div></div>')
        y += 152
    body = f"""{title("Icon set")}
      {lede("The full set, in Chalk on Black as it appears in the app. Status icons are the badges, with their own colours.")}
      {out}"""
    doc.add(body, "dark", title="Icon set", key="iconset")


# ================================================================================================ 04 in use
def product_page(doc):
    shots = [("0144.png", "Find", "Every court near you on one map, with the live ones lit"),
             ("0288.png", "See who's playing", "Who's there, how many slots are left and what else is on"),
             ("0400.png", "Book", "Pick a time and pay in one tap: Book 7 pm, ₦3,000"),
             ("0624.png", "Share", "The final score as a card, ready for the group chat")]
    out = ""
    sw, sh = 300, 533
    for i, (f, name, cap) in enumerate(shots):
        left = X(1 + 3 * i) + (SP(3) - sw) / 2
        out += (f'<div class="a" style="left:{left:.0f}px;top:{TOP}px;width:{sw}px;height:{sh}px;border-radius:24px;overflow:hidden;{HAIR}">{img(still(f))}</div>'
                f'<div class="a" style="left:{left:.0f}px;top:{TOP + sh + 16}px;width:{sw}px"><div class="lab">{name}</div><div class="cap" style="margin-top:2px">{esc(cap)}</div></div>')
    body = f"""{title("In the product")}
      {lede("Frames from the launch explainer. Night maps, Chalk cards, and Live green only where something is live or needs a tap.")}
      {out}"""
    doc.add(body, "dark", title="In the product", key="product")


def notifications_page(doc):
    ic = lambda s: rounded_icon(s)

    def note(head, text, key):
        return (f'<div style="display:flex;gap:12px;align-items:flex-start;background:rgba(243,241,234,.12);border-radius:20px;padding:12px 14px;color:{CHALK};margin-bottom:8px">{ic(36)}'
                f'<div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:12px;color:{NSUB}"><span>ARENA</span><span>now</span></div>'
                f'<div style="display:flex;gap:6px;align-items:center;margin-top:2px"><span style="flex:none">{T.badge(key, 16)}</span><b style="font-size:14px">{esc(head)}</b></div>'
                f'<div style="font-size:13px;margin-top:2px;line-height:1.35;color:#DCE3DE">{esc(text)}</div></div></div>')
    pw, ph = 280, 560
    ios = (f'<div style="width:{pw}px;height:{ph}px;border-radius:48px;background:{BLACK};padding:10px;flex:none;box-shadow:0 0 0 1px {DLINE}">'
           f'<div style="width:100%;height:100%;border-radius:38px;background:{NIGHT};padding:24px 12px;color:{CHALK}">'
           f'<div style="text-align:center;font-size:14px;color:{NSUB};margin-top:24px">Friday 18 December</div>'
           f'<div class="num" style="text-align:center;font-size:72px;font-weight:600;letter-spacing:-.02em;margin:0 0 40px">9:41</div>'
           f'{note("Live now", "8 people are playing basketball at Yaba Court, 1.2 km away", "live")}'
           f'{note("Booked", "Thursday, 7 pm, Pitch 2. See you there", "booked")}</div></div>')
    card = lambda key, head, text, big=True: (
        f'<div style="background:#262B28;border-radius:24px;padding:16px;margin-top:8px;color:{CHALK}">'
        f'<div style="display:flex;align-items:center;gap:8px;font-size:12px;color:{DMUTE}">{logo("mark", "chalk", h=14)}<span>ARENA</span><span>now</span></div>'
        f'<div style="display:flex;gap:12px;margin-top:8px;align-items:center"><div style="flex:1"><div style="display:flex;gap:6px;align-items:center">{T.badge(key, 16)}<b style="font-size:14px">{esc(head)}</b></div>'
        f'<div style="font-size:13px;color:{DSUB};margin-top:4px;line-height:1.35">{esc(text)}</div></div>{ic(40) if big else ""}</div></div>')
    android = (f'<div style="width:{pw}px;height:{ph}px;border-radius:40px;background:{BLACK};padding:10px;flex:none;box-shadow:0 0 0 1px {DLINE}">'
               f'<div style="width:100%;height:100%;border-radius:30px;background:#171A18;padding:16px 12px">'
               f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:13px;color:{CHALK};padding:0 8px 16px">'
               f'<span style="display:flex;gap:8px;align-items:center">9:41 {logo("mark", "chalk", h=14)}</span><span style="color:{DMUTE}">5G</span></div>'
               f'{card("full", "Full tonight", "Yaba Court is fully booked. Ilupeju Arena has a slot at 8 pm, 3.4 km away")}'
               f'{card("available", "A slot opened up", "Lekki Five, 6 pm, 5-a-side. Tap to book it")}'
               f'{card("closed", "Closed today", "Ajah Turf is closed till Friday", False)}</div></div>')
    cap = lambda t: f'<div style="width:184px;font-size:14px;line-height:1.45;color:{DMUTE}">{esc(tidy(t))}</div>'
    body = f"""{title("Notifications")}
      {lede("Notifications carry the app icon and the same status badges as the app, so people know what happened before they read a word.")}
      {box(ML, TOP, SP(6), BOT - TOP, f'<div class="a center" style="inset:0;gap:32px">{ios}{cap("iOS: the full-colour icon, and the status badge in front of the title")}</div>', bg=DPANEL)}
      {box(X(7), TOP, SP(6), BOT - TOP, f'<div class="a center" style="inset:0;gap:32px">{android}{cap("Android: the one-colour mark in the status bar, which Android asks for, and the full icon on the right")}</div>', bg=DPANEL)}"""
    doc.add(body, "dark", title="Notifications", key="notify")


def photography_page(doc):
    big = photo("hoop_night.jpg", 1400, crop=(0.1, 0.06, 0.9, 0.6), tag="hoop_night_do")
    small = [photo("ball_beach.jpg", 800, crop=(0, 0.2, 1, 0.78), tag="ball_beach_do"),
             photo("phone_smile.jpg", 800, crop=(0.05, 0.02, 0.95, 0.66), tag="phone_smile_do"),
             photo("ball_head.jpg", 800, crop=(0, 0.06, 1, 0.74), tag="ball_head_do"),
             photo("phone_wall.jpg", 800, crop=(0, 0.04, 1, 0.78), tag="phone_wall_do")]
    out = box(ML, TOP, SP(5), BOT - TOP, img(big), bg=BLACK)
    tw, th = (SP(4) - G) / 2, (BOT - TOP - G) / 2
    for i, s in enumerate(small):
        r, c = divmod(i, 2)
        out += box(X(6) + c * (tw + G), TOP + r * (th + G), tw, th, img(s), bg=BLACK, cls="tile")
    rules = [("Real people, real courts", "Lagos players on Lagos courts, beaches, rooftops and school pitches"),
             ("Floodlight and evening", "Warm pools of light with dark around them. It's where the dark brand comes from"),
             ("Warm skin, never green", "Grade for true, warm skin. Green belongs to the brand, never to a face"),
             ("In the moment", "Mid-game or just after it. A portrait works when it's warm and direct")]
    rl = "".join(f'<li style="padding:16px 0"><div class="lab">{a}</div><div class="cap" style="margin-top:4px">{esc(b)}</div></li>' for a, b in rules)
    body = f"""{title("Photography")}
      {lede("Pictures of people playing, at night, in Lagos. They sit on dark grounds, so look for dark edges and a warm light.")}
      {out}
      <ul class="rows a" style="left:{X(10):.0f}px;top:{TOP - 16}px;width:{SP(3):.0f}px">{rl}</ul>"""
    doc.add(body, "dark", title="Photography", key="photo")


def _pixelate(im):
    w, h = im.size
    return im.resize((40, int(40 * h / w)), Image.BILINEAR).resize((w, h), Image.NEAREST)


def photo_donts_page(doc):
    green = lambda im: Image.blend(im, Image.new("RGB", im.size, F.hex_rgb(PITCH)), .42)
    cold = lambda im: Image.blend(ImageEnhance.Color(im).enhance(.12), Image.new("RGB", im.size, (70, 90, 118)), .28)
    duo = lambda im: ImageOps.colorize(ImageOps.grayscale(im), F.hex_rgb(NIGHT), F.hex_rgb(LIVE))
    crush = lambda im: Image.blend(im, Image.new("RGB", im.size, F.hex_rgb(BLACK)), .84)
    items = [(photo("phone_smile.jpg", 900, crop=(0, .08, 1, .52), fn=green, tag="dont_green"), "Don't tint people green", "Green is the brand's colour, never a face's. Keep skin warm and true"),
             (photo("hoop_night.jpg", 900, crop=(.05, .1, .95, .46), fn=cold, tag="dont_cold"), "Don't grade it cold and grey", "Our light is warm floodlight. Keep the warmth"),
             (photo("ball_beach.jpg", 900, crop=(0, .22, 1, .6), fn=duo, tag="dont_duo"), "Don't turn photos into duotones", "Real colour for real people. A duotone makes them a graphic"),
             (photo("phone_wall.jpg", 900, crop=(0, .14, 1, .36), tag="dont_cut"), "Don't crop through a face", "Leave the whole head in, or crop well clear of it"),
             (photo("ball_head.jpg", 900, crop=(0, .12, 1, .5), fn=_pixelate, tag="dont_pixel"), "Don't use small files", "Use a file at least twice the size it's shown at"),
             (photo("hoop_dribble.jpg", 900, crop=(0, .12, 1, .5), fn=crush, tag="dont_crush"), "Don't bury the picture", "A scrim sits under the logo only, at 72% at most")]
    tw, th = SP(4), (BOT - TOP - G) / 2
    out = ""
    for i, (src, name, why) in enumerate(items):
        r, c = divmod(i, 3)
        left, top = ML + c * (tw + G), TOP + r * (th + G)
        well = f'<div class="a" style="left:8px;right:8px;top:8px;height:184px;border-radius:16px;overflow:hidden">{img(src)}</div>'
        cap = (f'<div class="a" style="left:24px;right:24px;top:212px"><div style="display:flex;gap:8px;align-items:center">{cross(BLACK)}'
               f'<span class="lab">{esc(name)}</span></div><div class="cap" style="margin-top:4px;padding-left:24px">{esc(tidy(why))}</div></div>')
        out += box(left, top, tw, th, well + cap, bg=PANEL)
    body = f"""{title("Photography, don'ts")}
      {lede("Six things that make a picture stop feeling like ARENA. Each one here is done wrong on purpose.")}
      {out}"""
    doc.add(body, "light", title="Photography, don'ts", key="photodont")


def _outer_contour():
    d = F.MARK[1][0][1]
    return d[:d.index("Z") + 1]


def containers_page(doc):
    tw, th = SP(3), 440
    p_rect = photo("ball_beach.jpg", 900, crop=(0, .2, 1, .72), tag="cont_rect")
    p_pin = photo("phone_wall.jpg", 900, crop=(0, 0, 1, .82), tag="cont_pin")
    p_arch = photo("hoop_night.jpg", 900, crop=(.1, .04, .9, .62), tag="cont_arch")
    p_circ = photo("phone_smile.jpg", 900, crop=(0, .02, 1, .7), tag="cont_circle")
    cid = uid("pinclip")
    vb = F.MARK[0]
    pin = (f'<svg viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" height="340" width="{340 * vb[2] / vb[3]:.1f}" style="display:block">'
           f'<defs><clipPath id="{cid}"><path d="{_outer_contour()}"/></clipPath></defs>'
           f'<image href="{p_pin}" x="6" y="4" width="36" height="42.5" preserveAspectRatio="xMidYMid slice" clip-path="url(#{cid})"/>'
           f'<path fill="{LIVE}" d="{F.MARK[1][1][1]}"/></svg>')
    shapes = [(f'<div style="width:290px;height:340px;border-radius:24px;overflow:hidden">{img(p_rect)}</div>', "Rounded rectangle, the default",
               "Radius 36 on a 1200 px poster, 24 on panels, 16 on cards, 8 on thumbnails"),
              (pin, "Pin", "The pin's own outline from the mark file, with its dot. Once per layout, large, the face inside the head"),
              (f'<div style="width:290px;height:340px;border-radius:145px 145px 0 0;overflow:hidden">{img(p_arch)}</div>', "Arch",
               "The pin's head as a window: round on top, square below. For places: courts, pitches, skylines"),
              (f'<div style="width:290px;height:290px;border-radius:50%;overflow:hidden">{img(p_circ)}</div>', "Circle",
               "People and avatars. The face in the middle third, the dot on the rim if it's live")]
    out = ""
    for i, (el, name, rule) in enumerate(shapes):
        left = ML + i * (tw + G)
        out += box(left, TOP, tw, th, f'<div class="a center" style="inset:0">{el}</div>', bg=DPANEL)
        out += (f'<div class="a" style="left:{left:.0f}px;top:{TOP + th + 16}px;width:{tw:.0f}px"><div class="lab">{name}</div>'
                f'<div class="cap" style="margin-top:4px">{esc(rule)}</div></div>')
    note = (f'<div class="a" style="left:{ML}px;top:{BOT - 48}px;width:{SP(12):.0f}px;border-top:1px solid {DLINE};padding-top:12px;font-size:17px;color:{DSUB}">'
            f'Every container reads as its shape at a glance: whole, large and upright. No slivers, blobs or shapes cut by the edge of the page.</div>')
    body = f"""{title("Image containers")}
      {lede("Four shapes hold every photo. The rounded rectangle is the default, and the others come from the pin.")}
      {out}{note}"""
    doc.add(body, "dark", title="Image containers", key="containers")


def poster_system_page(doc):
    src = os.path.join(F.POSTERS, "ARENA_poster_06_dark.png")
    p = K.A.jpg(src, "posters/ARENA_poster_06_dark", 1000, q=86)
    ph = BOT - TOP + 40
    s = ph / 1800
    pw = 1200 * s
    ox, oy = ML, TOP - 20
    Y = lambda v: v * s
    ann = [(1, 96, 96, "Lockup"), (2, 300, 500, "Picture"), (3, 96, 1800 - 284 - 120, "Headline"), (4, 96, 1800 - 284 + 40, "Support line"),
           (5, 96, 1800 - 96 - 50, "Footer")]
    over = (f'<rect x="{Y(96):.1f}" y="{Y(96):.1f}" width="{Y(1008):.1f}" height="{Y(1608):.1f}" fill="none" stroke="{LIVE}" stroke-width="1" stroke-dasharray="4 4"/>')
    marks = ""
    for n, x, y, _ in ann:
        marks += (f'<div class="a center num" style="left:{ox + pw + 12:.0f}px;top:{oy + Y(y) - 14:.0f}px;width:28px;height:28px;border-radius:14px;'
                  f'background:{CHALK};color:{NIGHT};font-size:14px;font-weight:600">{n}</div>'
                  f'<div class="a" style="left:{ox + Y(1104):.0f}px;top:{oy + Y(y):.0f}px;width:{pw - Y(1104) + 12:.0f}px;border-top:1px solid {CHALK}"></div>')
    rows = [("1  Lockup", "Horizontal, 300 px wide, top left on the 96 px margins"),
            ("2  Picture", "One container from the previous page, radius 36. Or no photo at all: the pin, a map or a bracket"),
            ("3  Headline", "Archivo 800 caps, 112 px, leading 0.94, tracking −1.2%. Two lines of 3 to 6 words, 284 px from the bottom"),
            ("4  Support line", "Inter Tight 500, 34 px, up to 960 px wide. One sentence, no full stop"),
            ("5  Footer", "App icon 100 px, ARENA and a short line, then App Store and Google Play pills, 76 px tall"),
            ("Grid", "1200 × 1800 px, 2 : 3. Scale it up for print and keep the proportions"),
            ("Grounds", "Dark is the default: Black or Night. The light version swaps in Chalk, same layout"),
            ("Pills", "One status pill at most, with its badge: Live now, Available or Booked")]
    body = f"""{title("Poster system")}
      {lede("Every poster is built from the same five parts on one grid, so a new one takes an afternoon, not a redesign.")}
      <div class="a" style="left:{ox}px;top:{oy}px;width:{pw:.0f}px;height:{ph}px;border-radius:8px;overflow:hidden">{img(p)}
        <svg class="a" style="left:0;top:0" width="{pw:.0f}" height="{ph}">{over}</svg></div>{marks}
      <ul class="rows a" style="left:{X(5) + 24:.0f}px;top:{TOP - 12}px;width:{SP(8) - 24:.0f}px">{kv(rows, 136, 17, "lab")}</ul>"""
    doc.add(body, "dark", title="Poster system", key="postersys")


def gallery_pages(doc):
    man = json.load(open(os.path.join(F.POSTERS, "posters.json")))["posters"]
    by = {p["number"]: p for p in man}
    cred = {os.path.basename(c["file"]): c["creator"] for c in json.load(open(os.path.join(F.PHOTOS, "credits.json")))["items"]}
    pages = []
    done = set()
    pair_of = {11: 13, 15: 16}
    for n in sorted(by):
        if n in done:
            continue
        if len(by[n]["variants"]) == 2:
            pages.append([n])
        else:
            m = pair_of.get(n)
            pages.append([n, m] if m else [n])
            done.add(m)
        done.add(n)
    PH = 708
    PW = PH * 2 / 3
    top = (H - PH) / 2 + 6
    first = True
    for grp in pages:
        tiles = []
        if len(grp) == 1:
            p = by[grp[0]]
            tiles = [(p["variants"]["dark"], "Dark, the default"), (p["variants"]["light"], "Light")]
        else:
            tiles = [(by[k]["variants"]["dark"], f"{k:02d}, dark") for k in grp]
        out = ""
        for i, (f, lab) in enumerate(tiles):
            left = X(5) + i * (PW + G)
            src = K.A.jpg(os.path.join(F.POSTERS, f), f"posters/{f.rsplit('.', 1)[0]}", 1000, q=86)
            out += (f'<div class="a cap" style="left:{left:.0f}px;top:{top - 30:.0f}px;color:{DMUTE}">{lab}</div>'
                    f'<div class="a" style="left:{left:.0f}px;top:{top:.0f}px;width:{PW:.0f}px;height:{PH}px;border-radius:8px;overflow:hidden">{img(src)}</div>')
        info = f'<div class="a cap" style="left:{ML}px;top:{MT}px;color:{DMUTE}">Poster gallery</div>'
        blocks = []
        for k in grp:
            p = by[k]
            who = ", ".join(dict.fromkeys(cred[x] for x in p.get("photos", []) if x in cred))
            blocks.append((k, p["headline"], p["layout"], who))
        if len(grp) == 1:
            k, hl, lay, who = blocks[0]
            info += (f'<div class="a" style="left:{ML}px;top:{MT + 48}px;width:{SP(4) - G:.0f}px">'
                     f'<div class="d num" style="font-size:120px;color:{LIVE};margin-left:-6px">{k:02d}</div>'
                     f'<div class="d" style="font-size:24px;line-height:1.12;margin-top:40px;color:{CHALK};text-wrap:balance">{esc(hl)}</div>'
                     f'<p style="font-size:17px;line-height:1.5;color:{DSUB};margin-top:16px">{esc(tidy(lay))}</p>'
                     + (f'<p class="cap" style="margin-top:16px">Photo: {esc(who)}</p>' if who else "") + "</div>")
            info += (f'<div class="a cap" style="left:{ML}px;bottom:{H - BOT}px;width:{SP(4) - G:.0f}px">Dark is the default for every poster. '
                     f'The light version is for light walls, print on paper and partners</div>')
        else:
            for j, (k, hl, lay, who) in enumerate(blocks):
                info += (f'<div class="a" style="left:{ML}px;top:{MT + 48 + j * 300}px;width:{SP(4) - G:.0f}px">'
                         f'<div class="d num" style="font-size:72px;color:{LIVE};margin-left:-4px">{k:02d}</div>'
                         f'<div class="d" style="font-size:24px;line-height:1.12;margin-top:24px;color:{CHALK};text-wrap:balance">{esc(hl)}</div>'
                         f'<p style="font-size:17px;line-height:1.5;color:{DSUB};margin-top:12px">{esc(tidy(lay))}</p></div>')
            info += (f'<div class="a cap" style="left:{ML}px;bottom:{H - BOT}px;width:{SP(4) - G:.0f}px">These layouts are dark only: '
                     f"they're built on the dark ground</div>")
        names = " and ".join(f"{k:02d}" for k in grp)
        doc.add(info + out, "graph", title=f"Poster {names}", key="gallery" if first else None)
        for k in grp:
            for ph_ in by[k].get("photos", []):
                from final_pages import USED
                USED.setdefault(ph_, set()).add(len(doc.pages))
        first = False


def street_pages(doc):
    for pi, (ks, t, line) in enumerate((((1, 3), "On the street", "Launch posters at the court, where the people who play will see them"),
                                        ((2, 4), "On the street, at dusk", "As the light goes, the dark grounds and the green dot still read from across the court"))):
        out = ""
        for i, k in enumerate(ks):
            src = K.A.jpg(os.path.join(F.STREET, f"D4_LivePin_street_{k}.jpg"), f"street/street_{k}", 1456, q=86)
            out += box(X(1 + 6 * i), TOP, SP(6), BOT - TOP, img(src), bg=BLACK)
        bg = "court_player.jpg" if pi == 0 else "court_dusk.jpg"
        from final_pages import USED
        USED.setdefault(bg, set()).add(len(doc.pages) + 1)
        doc.add(f"""{title(t)}
          {lede(line)}
          {out}""", "dark", title=t, key="street" if pi == 0 else None)


def lockup_frame(w=208, body_op=1.0, body_s=1.0, word_op=1.0, word_dx=0.0, dot_op=1.0, ring=False):
    vb, ps = F.LOCKUP
    bx0, by0, bx1, by1 = F.bounds("lockup", "body")
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    dx0, dy0, dx1, dy1 = F.bounds("lockup", "dot")
    dcx, dcy, dr = (dx0 + dx1) / 2, (dy0 + dy1) / 2, (dx1 - dx0) / 2
    h = w * vb[3] / vb[2]
    pad = 0.3 * vb[3]
    inner = (f'<g opacity="{body_op}" transform="translate({cx:.1f} {cy:.1f}) scale({body_s}) translate({-cx:.1f} {-cy:.1f})"><path fill="{CHALK}" d="{ps[0][1]}"/></g>'
             f'<path fill="{LIVE}" opacity="{dot_op}" d="{ps[1][1]}"/>'
             + (f'<circle cx="{dcx:.1f}" cy="{dcy:.1f}" r="{dr * 1.75:.1f}" fill="none" stroke="{LIVE}" stroke-opacity=".45" stroke-width="{dr * .22:.1f}"/>' if ring else "")
             + f'<g opacity="{word_op}" transform="translate({word_dx:.1f} 0)"><path fill="{CHALK}" d="{ps[2][1]}"/></g>')
    return (f'<svg viewBox="{vb[0]:.1f} {vb[1] - pad:.1f} {vb[2]:.1f} {vb[3] + 2 * pad:.1f}" width="{w}" height="{h * (vb[3] + 2 * pad) / vb[3]:.1f}" '
            f'style="display:block;overflow:hidden">{inner}</svg>')


def motion_page(doc):
    C = 687.54
    frames = [("0 ms", "The pin fades up", dict(body_op=.35, body_s=.9, word_op=0, dot_op=0)),
              ("250 ms", "The pin is set", dict(word_op=0, dot_op=0)),
              ("500 ms", "The wordmark slides in", dict(word_op=.5, word_dx=-.12 * C, dot_op=0)),
              ("750 ms", "The wordmark is set", dict(dot_op=0)),
              ("1000 ms", "The dot lights", dict(ring=True))]
    tw = (SP(12) - 4 * G) / 5
    out = ""
    for i, (t, name, kw) in enumerate(frames):
        left = ML + i * (tw + G)
        out += box(left, TOP, tw, 180, f'<div class="a center" style="inset:0">{lockup_frame(208, **kw)}</div>', bg=BLACK, cls="tile", extra=HAIR)
        out += (f'<div class="a" style="left:{left:.0f}px;top:{TOP + 196}px;width:{tw:.0f}px"><div class="num" style="font-size:14px;color:{LIVE};font-weight:600">{t}</div>'
                f'<div class="lab" style="margin-top:2px">{name}</div></div>')
    rules = [("The live dot", "Pulses at most once every 2 seconds, and only while something is live. Scale 1 to 1.3 and back with a fading ring, 800 ms"),
             ("One easing", "cubic-bezier(0.22, 1, 0.36, 1) for everything. No bounce, no overshoot, no spring"),
             ("Three durations", "150 ms for feedback, 250 ms for a change, 400 ms for something that enters"),
             ("The reveal", "Pin first, then the wordmark, then the dot lights. One second in all"),
             ("What moves", "Opacity and position, by a few pixels. Never the pin's shape, colour or angle"),
             ("Reduced motion", "The dot stays lit and still, and cuts replace slides")]
    cw = SP(6)
    rl = ""
    for i, (a, b) in enumerate(rules):
        r, c = divmod(i, 2)
        rl += (f'<div class="a" style="left:{ML + c * (cw + G):.0f}px;top:{TOP + 288 + r * 104}px;width:{cw:.0f}px;border-top:1px solid {DLINE};padding-top:14px">'
               f'<div class="lab">{a}</div><div class="cap" style="margin-top:4px;font-size:17px;line-height:1.5;color:{DSUB}">{esc(b)}</div></div>')
    body = f"""{title("Motion")}
      {lede("Motion is the live dot coming on. Everything else moves as little as it can, on one easing curve.")}
      {out}{rl}"""
    doc.add(body, "dark", title="Motion", key="motion")


def motion_stills_page(doc):
    shots = [("0072.png", "Game tonight?"), ("0144.png", "Find a court"), ("0288.png", "See who's playing"), ("0456.png", "Book your slot"),
             ("0544.png", "Then go play"), ("0624.png", "Share the game"), ("0768.png", "End card")]
    tw = (SP(12) - 6 * G) / 7
    sh = tw * 16 / 9
    out = ""
    for i, (f, name) in enumerate(shots):
        left = ML + i * (tw + G)
        out += (f'<div class="a" style="left:{left:.0f}px;top:{TOP}px;width:{tw:.0f}px;height:{sh:.0f}px;border-radius:16px;overflow:hidden;{HAIR}">{img(still(f, 560))}</div>'
                f'<div class="a" style="left:{left:.0f}px;top:{TOP + sh + 12:.0f}px;width:{tw:.0f}px"><div class="num cap" style="color:{LIVE}">{i + 1:02d}</div><div class="lab" style="font-size:14px">{name}</div></div>')
    rows = [("ARENA_explainer_livepin.mp4", "26 seconds, 9 : 16, 1080 × 1920, with voice-over and music"),
            ("ARENA_explainer_livepin_15s.mp4", "The 15-second cut, for stories and ads"),
            ("Folder", "06_Brand_Elements/motion/launch_videos/out/arena-final")]
    body = f"""{title("Launch explainer")}
      {lede("Seven beats from the launch video: a question, the app in four steps, and the end card. New stills drop into this page as the films grow.")}
      {out}
      <ul class="rows a" style="left:{ML}px;top:{BOT - 150}px;width:{SP(12):.0f}px">{kv(rows, 320, 17)}</ul>"""
    doc.add(body, "dark", title="Launch explainer", key="explainer")


# ================================================================================================ 05 voice and files
def voice_hero():
    return (f'<div class="a" style="inset:0;background:{NIGHT}"></div>'
            f'<div class="a d" style="left:64px;top:300px;width:640px;font-size:72px;line-height:.98;letter-spacing:-.01em;color:{CHALK}">There\'s a game on near you</div>'
            f'<div class="a" style="left:64px;top:560px">{pill("live", "Live now, Yaba Court, 1.2 km", h=44, fs=17, b=24)}</div>')


def voice_page(doc):
    rules = [("Short", "Verb first, one idea per line. “Book a court” beats “Court booking is now available”"),
             ("Specific", "A place, a time, a distance or a score. “Yaba Court, 7 pm, 1.2 km” says more than “great courts near you”"),
             ("Local", "Lagos names and Lagos time. 5-a-side, Naira, and the courts people already know"),
             ("Calm", "The confident captain: sure, fair and friendly. No shouting and no exclamation marks")]
    rl = "".join(f'<li style="display:grid;grid-template-columns:{SP(2):.0f}px 1fr;gap:{G}px;padding:20px 0;align-items:baseline">'
                 f'<span class="d" style="font-size:24px">{a}</span><span style="font-size:20px;line-height:1.45">{esc(b)}</span></li>' for a, b in rules)
    words = [("players", "users"), ("court, pitch", "facility, venue"), ("book a slot", "make a reservation"), ("it's on", "event in progress"),
             ("near you", "in your vicinity"), ("7 pm", "19:00 hrs"), ("₦3,000", "NGN 3000.00"), ("5-a-side", "small-sided football"),
             ("your team", "your squad of sports enthusiasts")]
    head = f'<li style="display:grid;grid-template-columns:1fr 1fr;gap:{G}px;padding:0 0 10px;border-top:0"><span class="cap">Write</span><span class="cap">Not</span></li>'
    wl = head + "".join(f'<li style="display:grid;grid-template-columns:1fr 1fr;gap:{G}px;padding:10px 0"><span style="font-weight:600">{esc(a)}</span>'
                        f'<span class="mut">{esc(b)}</span></li>' for a, b in words)
    body = f"""{title("Voice and tone")}
      {lede("ARENA talks like the captain who organises the game: short, specific and on your side.")}
      <ul class="rows a" style="left:{ML}px;top:{TOP - 20}px;width:{SP(7):.0f}px">{rl}</ul>
      <ul class="rows a" style="left:{X(9):.0f}px;top:{TOP}px;width:{SP(4):.0f}px;font-size:17px">{wl}</ul>"""
    doc.add(body, "light", title="Voice and tone", key="voice")


def copy_page(doc):
    dos = [("Tap the green dot", "An instruction in four words, about the brand's own signal"),
           ("There's a game on near you", "The promise, the way people say it"),
           ("It's on in Lekki", "A place people know"),
           ("Lights on at 8 tonight", "A time you can plan around"),
           ("The game is 2.1 km away", "A distance, not an adjective"),
           ("Your slot is locked in", "A confirmation that sounds like a teammate")]
    donts = [("The ultimate sports experience!", "Hype that could be anyone's, with an exclamation mark"),
             ("Revolutionising recreation in Lagos", "Abstract. Nobody talks like this"),
             ("Seamless booking for sports enthusiasts", "Company words. Say “Book a court in two taps”"),
             ("Click here to sign up today.", "A weak call to action, and a full stop on a headline")]
    dl = "".join(f'<li style="display:flex;gap:16px;align-items:flex-start;padding:10px 0"><span style="margin-top:4px">{tick(LIVE, 18)}</span>'
                 f'<div><div class="d" style="font-size:24px;line-height:1.1">{esc(a)}</div><div class="cap" style="margin-top:6px">{esc(b)}</div></div></li>' for a, b in dos)
    nl = "".join(f'<li style="display:flex;gap:16px;align-items:flex-start;padding:10px 0"><span style="margin-top:4px">{cross(STONE, 18)}</span>'
                 f'<div><div style="font-size:24px;line-height:1.2;font-weight:600;color:{STONE}">{esc(a)}</div><div class="cap" style="margin-top:6px">{esc(b)}</div></div></li>' for a, b in donts)
    moments = [("live", "Live", "8 playing at Yaba Court, 1.2 km away"), ("booked", "Booked", "Thursday, 7 pm, Pitch 2. See you there"),
               ("full", "Full", "Full tonight. Ilupeju Arena has a slot at 8 pm"), ("closed", "Closed", "Closed till Friday. We'll tell you when it opens")]
    mw = (SP(12) - 3 * G) / 4
    ml = "".join(box(ML + i * (mw + G), BOT - 96, mw, 96,
                     f'<div class="a" style="left:20px;top:18px;display:flex;gap:8px;align-items:center">{T.badge(k, 18)}<span class="lab" style="font-size:14px">{n}</span></div>'
                     f'<div class="a" style="left:20px;right:20px;top:46px;font-size:14px;line-height:1.45;color:{DSUB}">{esc(t)}</div>', bg=DPANEL, cls="tile")
                 for i, (k, n, t) in enumerate(moments))
    body = f"""{title("Headlines")}
      {lede("Poster and screen headlines name a place, a time or an action. Set in display, they read in capitals, so keep them to six words.")}
      <div class="a lab" style="left:{ML}px;top:{TOP - 16}px;color:{LIVE}">Write like this</div>
      <ul class="rows a" style="left:{ML}px;top:{TOP + 12}px;width:{SP(6):.0f}px">{dl}</ul>
      <div class="a lab" style="left:{X(8):.0f}px;top:{TOP - 16}px;color:{STONE}">Not like this</div>
      <ul class="rows a" style="left:{X(8):.0f}px;top:{TOP + 12}px;width:{SP(5):.0f}px">{nl}</ul>
      <div class="a lab" style="left:{ML}px;top:{BOT - 132}px">In the moment, the same voice</div>
      {ml}"""
    doc.add(body, "dark", title="Headlines", key="copy")


def _folder_stats(path):
    n, size = 0, 0
    for root, _, files in os.walk(path):
        for f in files:
            n += 1
            size += os.path.getsize(os.path.join(root, f))
    return n, size


def files_page(doc):
    what = [("logos", "Mark, lockups and wordmark. SVG, and PNG at 512, 1024 and 2048 px",
             "Anything that signs with ARENA"),
            ("app-icon", "iOS with dark and tinted, Android adaptive layers, store and web icons",
             "App builds, the stores and the website"),
            ("status", "The six badges, and the mark carrying each one on Black and Chalk", "App screens, maps, posters"),
            ("pins", "The pin for each sport in Night, Black and Chalk, and on a Night tile", "Maps, sport filters, venue cards"),
            ("icons", "All 32 icons as SVG, and PNG in Black and Chalk at 24, 48 and 96 px", "The app, the website, signage"),
            ("tokens", "Colours, type, radii and status colours as JSON and CSS", "Design files and code"),
            ("fonts", "Archivo and Inter Tight with their licences", "Installing the type")]
    li = ""
    total_n, total_s = 0, 0
    for folder, w, use in what:
        n, s = _folder_stats(os.path.join(F.ASSETS, folder))
        total_n += n
        total_s += s
        li += (f'<li style="display:grid;grid-template-columns:{SP(2):.0f}px 96px {SP(6):.0f}px 1fr;gap:{G}px;align-items:baseline;padding:12px 0">'
               f'<span style="font-weight:600">{folder}/</span><span class="num mut" style="font-size:14px">{n} files</span>'
               f'<span style="font-size:17px">{esc(w)}</span><span class="cap">{esc(use)}</span></li>')
    head = (f'<li style="display:grid;grid-template-columns:{SP(2):.0f}px 96px {SP(6):.0f}px 1fr;gap:{G}px;padding:0 0 10px;border-top:0">'
            f'<span class="cap">Folder</span><span class="cap">Files</span><span class="cap">What</span><span class="cap">For</span></li>')
    docs = [("This document", "05_Logo_Book/ARENA_Brand_Identity_Final.pdf, and the web version in 05_Logo_Book/final, which opens offline"),
            ("Asset package", f"07_Final_Assets, {total_n} files, {total_s / 1e6:.1f} MB. README.md lists every file and when to use it"),
            ("Rebuild", "tools/final_assets.py makes the package, tools/final_doc.py this document")]
    dl = "".join(f'<li class="kv" style="grid-template-columns:{SP(2):.0f}px 1fr"><span class="cap">{a}</span><span>{esc(b)}</span></li>' for a, b in docs)
    body = f"""{title("Files and downloads")}
      {lede("Everything on these pages ships as a file. Use the files as they are and never redraw from a screenshot.")}
      <ul class="rows a" style="left:{ML}px;top:{TOP}px;width:{SP(12):.0f}px">{head}{li}</ul>
      <ul class="rows a" style="left:{ML}px;top:{BOT - 150}px;width:{SP(12):.0f}px">{dl}</ul>"""
    doc.add(body, "light", title="Files and downloads", key="files")
    return total_n, total_s


def credits_pages(doc):
    from final_pages import USED
    cr = json.load(open(os.path.join(F.PHOTOS, "credits.json")))["items"]
    fin = json.load(open(os.path.join(F.POSTERS, "credits.json")))["items"]
    posters = {}
    for c in fin:
        for u in c["used_in"]:
            m = re.search(r"poster_(\d+)", u)
            if m:
                posters.setdefault(os.path.basename(c["file"]), set()).add(int(m.group(1)))
    rows = []
    for c in cr:
        f = c["file"]
        where = []
        if f in posters:
            where.append(("poster " if len(posters[f]) == 1 else "posters ") + ", ".join(f"{n:02d}" for n in sorted(posters[f])))
        pgs = sorted(USED.get(f, set()))
        if pgs:
            where.append(("page " if len(pgs) == 1 else "pages ") + ", ".join(f"{p:02d}" for p in pgs))
        if not where:
            continue
        rows.append((c["creator"], "; ".join(where).capitalize(), c["licence"], c["source"].replace("https://", "")))
    grid = f"display:grid;grid-template-columns:{SP(3):.0f}px {SP(4):.0f}px {SP(2):.0f}px 1fr;gap:{G}px;align-items:baseline"
    head = (f'<li style="{grid};padding:0 0 10px;border-top:0"><span class="cap">Photographer</span><span class="cap">Where</span>'
            f'<span class="cap">Licence</span><span class="cap">Source</span></li>')
    li = "".join(f'<li style="{grid};padding:11px 0"><span style="font-weight:600">{esc(a)}</span><span>{esc(u)}</span>'
                 f'<span>{esc(lc)}</span><span class="cap">{esc(s)}</span></li>' for a, u, lc, s in rows)
    doc.add(f"""{title("Photo credits")}
      {lede("Unsplash photos are used under the Unsplash License, with thanks to each photographer. StockSnap photos are CC0.")}
      <ul class="rows a" style="left:{ML}px;top:{TOP}px;width:{SP(12):.0f}px">{head}{li}</ul>""", "light", title="Photo credits", key="credits")

    fonts = [("Archivo", "Display. Copyright 2020 The Archivo Project Authors. SIL Open Font License 1.1"),
             ("Inter Tight", "Text. Copyright 2022 The Inter Project Authors. SIL Open Font License 1.1")]
    fl = "".join(f'<li class="kv" style="grid-template-columns:{SP(2):.0f}px 1fr"><span style="font-weight:600">{a}</span><span>{esc(b)}</span></li>' for a, b in fonts)
    blocks = [("The fonts are free to use", "The Open Font License lets ARENA use both fonts in the app, on the web, in print and in video, and ship them inside the app. The fonts can't be sold on their own, and a changed version needs a new name. The licence files are in 07_Final_Assets/fonts."),
              ("Next step: trademark", "The name and the Live Pin haven't been searched or registered yet. A trademark search and registration, in Nigeria and anywhere else ARENA will launch, is the next step for ARENA before launch."),
              ("The files win", "If this document and the files in 07_Final_Assets ever disagree, the files are right. Note the difference so the document can be fixed.")]
    bl = "".join(f'<div style="width:{SP(4):.0f}px;border-top:1px solid {LINE};padding-top:14px"><div class="lab">{a}</div>'
                 f'<p style="font-size:17px;line-height:1.5;margin-top:6px;color:{MUTE}">{esc(b)}</p></div>' for a, b in blocks)
    doc.add(f"""{title("Fonts and next steps")}
      {lede("Both typefaces are open source. The one thing left before launch is legal, not design.")}
      <ul class="rows a" style="left:{ML}px;top:{TOP}px;width:{SP(12):.0f}px">{fl}</ul>
      <div class="a" style="left:{ML}px;top:{TOP + 168}px;display:flex;gap:{G}px">{bl}</div>""", "light", title="Fonts and next steps", key="fonts")


def back_cover(doc):
    body = f"""
      <div class="a center" style="left:0;right:0;top:0;bottom:0;flex-direction:column;gap:32px">
        {logo("lockup", "colour-on-dark", w=560)}
        <div style="font-size:20px;color:{DSUB}">Find a game near you</div></div>
      <div class="a cap" style="left:{ML}px;bottom:56px;color:{DMUTE}">ARENA brand identity, final, December 2026</div>
      <div class="a" style="right:{MR}px;bottom:56px">{designed_by(DMUTE)}</div>"""
    doc.add(body, "dark", foot=False, title="Back cover", key="back")
