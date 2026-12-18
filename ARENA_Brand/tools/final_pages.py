"""Pages of the final ARENA brand identity document. Each function adds one or more pages to a final_kit.Doc.
Cross references are written as {{p:key}} and resolved once every page exists."""
import json
import math
import os
import re
import sys

from PIL import Image, ImageFilter, ImageEnhance, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_kit as K  # noqa: E402
import final_lib as F  # noqa: E402
import r2_tokens as T  # noqa: E402
from final_kit import (ML, MR, MT, G, TOP, BOT, W, H, X, SP, PAPER, PANEL, LINE, MUTE, DPANEL, DLINE, DMUTE, DSUB,  # noqa: E402
                       NSUB, esc, tidy, title, lede, box, label, cross, tick, designed_by)

BLACK, NIGHT, PITCH, LIVE, CHALK, MINT, STONE = F.BLACK, F.NIGHT, F.PITCH, F.LIVE, F.CHALK, F.MINT, F.STONE
logo = F.logo_svg


USED = {}  # photo file -> page numbers it appears on (for the credits page)


def photo(name, long=1600, crop=None, fn=None, tag=None):
    if K.DOC is not None:
        USED.setdefault(name, set()).add(len(K.DOC.pages) + 1)
    return K.A.jpg(os.path.join(F.PHOTOS, name), f"photos/{tag or name.rsplit('.', 1)[0]}", long, crop=crop, fn=fn)


def img(src, style=""):
    return f'<img src="{src}" alt="" style="display:block;width:100%;height:100%;object-fit:cover;{style}">'


def pref(key):
    return "{{p:" + key + "}}"


# ================================================================================================ front
def cover(doc):
    s = 960 / F.MARK[0][3]
    body = f"""
      <div class="a" style="left:740px;top:60px">{logo("mark", fills=(NIGHT, LIVE, NIGHT), h=960)}</div>
      <div class="a cap" style="left:{ML}px;top:{MT}px;color:{DMUTE}">December 2026</div>
      <div class="a" style="left:{ML}px;top:316px">{logo("lockup", "colour-on-dark", w=620)}</div>
      <div class="a d" style="left:{ML}px;top:520px;font-size:56px;line-height:1.08;color:{CHALK}">Brand identity<br><span style="color:{LIVE}">Final</span></div>
      <div class="a" style="left:{ML}px;bottom:56px">{designed_by(DMUTE)}</div>"""
    doc.add(body, "dark", foot=False, title="Cover", key="cover")


def contents(doc):
    doc.add("__TOC__", "light", title="Contents", key="contents")


def toc_html(doc, groups):
    cols = ["", "", ""]
    for ci, glist in enumerate(groups):
        out = ""
        for gi, (num, name, items) in enumerate(glist):
            head = (f'<div style="display:flex;gap:16px;align-items:baseline;margin:{0 if gi == 0 else 40}px 0 8px">'
                    f'<span class="d" style="font-size:24px;color:{PITCH};width:40px">{num}</span><span class="lab">{esc(name)}</span></div>')
            rows = "".join(f'<li style="display:flex;justify-content:space-between;gap:16px;padding:7px 0 7px 56px"><span>{esc(t)}</span>'
                           f'<span class="num mut">{doc.marks[k]:02d}</span></li>' for t, k in items)
            out += head + f'<ul class="rows" style="font-size:17px">{rows}</ul>'
        cols[ci] = out
    cw = SP(4)
    body = f"""{title("Contents")}
      <div class="a" style="left:{X(1):.0f}px;top:{TOP}px;width:{cw:.0f}px">{cols[0]}</div>
      <div class="a" style="left:{X(5):.0f}px;top:{TOP}px;width:{cw:.0f}px">{cols[1]}</div>
      <div class="a" style="left:{X(9):.0f}px;top:{TOP}px;width:{cw:.0f}px">{cols[2]}</div>
      {lede("Five parts: the logo, colour and type, the system, the brand in use, and voice with the files. ARENA is dark first, so most examples sit on black.")}"""
    return body


def brand_page(doc):
    verbs = [("Find", "navigation/search.svg", "Courts and pitches near you on a map, with the ones that are live right now"),
             ("Book", "navigation/bookings.svg", "A slot in two taps, at a price you can see before you pay"),
             ("Play", "sports/football.svg", "Turn up and play: 5-a-side, basketball, padel, tournaments and brackets"),
             ("Share", "navigation/live_feed.svg", "Post the score and the moment to the live feed, and bring your team")]
    tw = (SP(6) - G) / 2
    th = 200
    tiles = ""
    for i, (v, ic, t) in enumerate(verbs):
        r, c = divmod(i, 2)
        tiles += box(X(7) + c * (tw + G), TOP + r * (th + G), tw, th,
                     f'<div class="a" style="left:24px;top:24px">{F.icon_svg(ic, 32, LIVE)}</div>'
                     f'<div class="a d" style="left:24px;top:76px;font-size:24px;color:{CHALK}">{v}</div>'
                     f'<p class="a" style="left:24px;right:24px;top:112px;font-size:14px;line-height:1.45;color:{DSUB}">{esc(t)}</p>', bg=BLACK)
    attrs = [("Live", "Real time and lit up: it's on now"), ("Trusted", "Verified venues, clear prices, no surprises"),
             ("Communal", "The regulars, the crowd, the group chat"), ("Competitive", "Fair games and results that count"),
             ("Effortless", "Two taps from where to booked")]
    aw = (SP(12) - 4 * G) / 5
    arow = "".join(f'<div style="width:{aw:.0f}px;border-top:1px solid {LINE};padding-top:16px"><div class="lab">{a}</div>'
                   f'<div class="cap" style="margin-top:4px">{esc(b)}</div></div>' for a, b in attrs)
    blocks = [("Purpose", "Get more people playing, by making every local court easy to find, easy to book and visibly alive"),
              ("Personality", "The confident captain. Organises the game, knows every court, keeps it fair and doesn't shout about it"),
              ("Voice", "Short, verb-first and specific. A distance, a time or a score says more than an adjective")]
    left = "".join(f'<div style="margin-bottom:28px"><div class="cap">{a}</div><p class="h24" style="margin-top:6px;font-weight:500">{esc(b)}</p></div>'
                   for a, b in blocks)
    body = f"""{title("The brand in one page")}
      {lede("ARENA is the home of local sport in Lagos. It helps people find a game, book it, play it and share it.")}
      <div class="a" style="left:{ML}px;top:{TOP}px;width:{SP(5):.0f}px">{left}</div>
      {tiles}
      <div class="a" style="left:{ML}px;top:{BOT - 112}px;display:flex;gap:{G}px">{arow}</div>"""
    doc.add(body, "light", title="The brand in one page", key="brand")


# ================================================================================================ section openers
def opener(doc, num, name, line, items, hero, key):
    rows = "".join(f'<li style="display:flex;justify-content:space-between;padding:8px 0"><span>{esc(t)}</span>'
                   f'<span class="num" style="color:{DMUTE}">{pref(k)}</span></li>' for t, k in items)
    body = f"""
      <div class="a d" style="left:{ML - 6}px;top:{MT - 8}px;font-size:160px;color:{LIVE}">{num}</div>
      <div class="a d" style="left:{ML}px;top:300px;width:{SP(6):.0f}px;font-size:56px;line-height:1.04;color:{CHALK}">{esc(name)}</div>
      <p class="a" style="left:{ML}px;top:{300 + 56 * (1 + name.count('|')) + 40}px;width:{SP(5):.0f}px;font-size:20px;line-height:1.45;color:#B9BDBA">{esc(tidy(line))}</p>
      <ul class="rows a" style="left:{ML}px;bottom:{H - BOT}px;width:{SP(5):.0f}px;font-size:17px;color:{DSUB}">{rows}</ul>
      <div class="a" style="left:{X(7):.0f}px;top:0;right:0;bottom:0;overflow:hidden">{hero}</div>"""
    doc.add(body.replace("|", "<br>"), "dark", foot="narrow", title=name.replace("|", " "), section=num, key=key)


# ================================================================================================ 01 logo
def mark_page(doc):
    h = 440
    x0, y0, bw, bh = F.MARK[0]
    s = h / bh
    pw, ph = SP(7), BOT - TOP
    mw = bw * s
    ox, oy = (pw - mw) / 2 - 10, (ph - h) / 2
    P = lambda gx, gy: (ox + (gx - x0) * s, oy + (gy - y0) * s)
    # callouts: point on the mark -> marker position
    calls = [(1, P(9.2, 8.5), (ox - 70, oy + 10)), (2, P(16.5, 17.5), (ox - 70, P(0, 17.5)[1])),
             (3, P(44.75, 5.5), (ox + mw + 56, P(0, 5.5)[1])), (4, P(24, 46.5), (ox + mw + 56, P(0, 46.5)[1]))]
    lines = ""
    marks = ""
    for n, (px, py), (mx, my) in calls:
        lines += f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{mx:.1f}" y2="{my:.1f}" stroke="{STONE}" stroke-width="1.5"/><circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{STONE}"/>'
        marks += (f'<div class="a center num" style="left:{mx - 16:.0f}px;top:{my - 16:.0f}px;width:32px;height:32px;border-radius:16px;'
                  f'background:{CHALK};color:{NIGHT};font-size:14px;font-weight:600">{n}</div>')
    inner = (f'<div class="a" style="left:{ox:.0f}px;top:{oy:.0f}px">{logo("mark", "colour-on-dark", h=h)}</div>'
             f'<svg class="a" style="left:0;top:0" width="{pw:.0f}" height="{ph:.0f}">{lines}</svg>{marks}')
    parts = [("The head", "A stadium seen from above: a rectangle with round ends, 4 wide to 3 high. It makes this ARENA's pin and not any map pin"),
             ("The pitch", "The field of play inside the stadium, seen from the stands. It says this pin is a place to play"),
             ("The live dot", "Live green, cut into the shoulder. Someone is playing there right now. It's always this green"),
             ("The point", "Drops the pin on the map. The game is here, near you")]
    li = "".join(f'<li style="display:grid;grid-template-columns:48px 1fr;gap:0;padding:20px 0">'
                 f'<span class="num" style="font-size:17px;font-weight:600;color:{LIVE}">{n}</span>'
                 f'<div><div class="lab">{a}</div><p style="font-size:17px;line-height:1.5;color:{DSUB};margin-top:4px">{esc(b)}</p></div></li>'
                 for n, (a, b) in enumerate(parts, 1))
    body = f"""{title("The Live Pin")}
      {lede("There's a game near you, and it's on now. One shape that works on a map, on a phone and on a wall.")}
      {box(ML, TOP, pw, ph, inner, bg=NIGHT)}
      <ul class="rows a" style="left:{X(8) + 24:.0f}px;top:{TOP - 12}px;width:{SP(5) - 24:.0f}px">{li}</ul>"""
    doc.add(body, "dark", title="The Live Pin", key="mark")


def _guide_svg(step, size):
    """Small construction diagrams: the mark from its file, faint, with one guide drawn over it from recipe.json."""
    st = f'stroke="{BLACK}" stroke-width="0.45" fill="none"'
    g = {
        1: f'<rect x="6" y="4" width="36" height="27" rx="13.5" {st}/>',
        2: f'<path d="M8.607 25.475L24 46.5L39.393 25.475" {st}/><circle cx="19.5" cy="17.5" r="13.5" {st} stroke-dasharray="1 1"/><circle cx="28.5" cy="17.5" r="13.5" {st} stroke-dasharray="1 1"/>',
        3: f'<rect x="12" y="10.5" width="24" height="14" rx="7" {st}/>',
        4: f'<rect x="16.5" y="15" width="15" height="5" rx="2.5" {st}/>',
        5: f'<circle cx="40.5" cy="5.5" r="4.25" {st}/><circle cx="40.5" cy="5.5" r="6.5" {st} stroke-dasharray="1 1"/>',
    }[step]
    return (f'<svg viewBox="0 0 48 48" width="{size}" height="{size}" style="display:block">'
            f'<g opacity=".16">{"".join(f"<path fill=\"{BLACK}\" d=\"{d}\"/>" for _, d in F.MARK[1])}</g>{g}</svg>')


def construction_page(doc):
    src = K.A.file(os.path.join(F.BUILD, "construction.svg"), "logo/construction.svg")
    steps = [("Stadium", "36 × 27 units, ends r 13.5. The head"),
             ("Flanks", "Straight tangents from each end circle to the tip at (24, 46.5)"),
             ("Pitch cut", "24 × 14, r 7, centred in the head"),
             ("Centre bar", "15 × 5, r 2.5, 4.5 units clear of the cut all round"),
             ("Live dot", "r 4.25 at (40.5, 5.5), with a 2.25 cut ring into the head")]
    rows = "".join(f'<li style="display:grid;grid-template-columns:88px 1fr;gap:{G}px;align-items:center;padding:12px 0">'
                   f'<div class="tile" style="width:88px;height:88px;background:{PAPER}">{_guide_svg(i, 88)}</div>'
                   f'<div><div class="lab"><span class="num" style="color:{PITCH};margin-right:10px">{i}</span>{a}</div><div class="cap" style="margin-top:2px">{esc(b)}</div></div></li>'
                   for i, (a, b) in enumerate(steps, 1))
    body = f"""{title("Construction")}
      {lede("Built on a 48-unit grid from five parts. This drawing is for checking the files. Never rebuild the pin from it.")}
      {box(ML, TOP, SP(6), BOT - TOP, f'<img src="{src}" alt="Construction drawing of the pin on its grid" style="position:absolute;left:{(SP(6) - 560) / 2:.0f}px;top:{(BOT - TOP - 560) / 2:.0f}px;width:560px;height:560px">', bg=PANEL)}
      <ul class="rows a" style="left:{X(7):.0f}px;top:{TOP}px;width:{SP(6):.0f}px">{rows}</ul>"""
    doc.add(body, "light", title="Construction", key="construction")


def proportions_page(doc):
    s = 10.5
    gx0, gy0 = 130, 64
    pw, ph = SP(7), BOT - TOP
    U = lambda v: v * s
    px = lambda gx: gx0 + U(gx)
    py = lambda gy: gy0 + U(gy)
    grid = "".join(f'<line x1="{px(i)}" y1="{py(0)}" x2="{px(i)}" y2="{py(48)}" stroke="{CHALK}" stroke-opacity="{.16 if i % 6 == 0 else .06}" stroke-width="1"/>'
                   f'<line x1="{px(0)}" y1="{py(i)}" x2="{px(48)}" y2="{py(i)}" stroke="{CHALK}" stroke-opacity="{.16 if i % 6 == 0 else .06}" stroke-width="1"/>'
                   for i in range(49))
    m = (f'<g transform="translate({gx0} {gy0}) scale({s})">' + "".join(f'<path fill="{c}" d="{d}"/>' for c, d in zip((CHALK, LIVE), [d for _, d in F.MARK[1]])) + "</g>")
    dim = f'stroke="{LIVE}" stroke-width="1.25"'

    def hdim(x1, x2, y, text, above=True, tc=CHALK):
        ty = py(y) - 10 if above else py(y) + 20
        return (f'<line x1="{px(x1)}" y1="{py(y)}" x2="{px(x2)}" y2="{py(y)}" {dim}/>'
                f'<line x1="{px(x1)}" y1="{py(y) - 5}" x2="{px(x1)}" y2="{py(y) + 5}" {dim}/><line x1="{px(x2)}" y1="{py(y) - 5}" x2="{px(x2)}" y2="{py(y) + 5}" {dim}/>'
                f'<text x="{(px(x1) + px(x2)) / 2}" y="{ty}" fill="{tc}" font-weight="600" font-size="14" text-anchor="middle" font-family="T">{text}</text>')

    def vdim(x, y1, y2, text, left=True):
        tx = px(x) - 10 if left else px(x) + 10
        return (f'<line x1="{px(x)}" y1="{py(y1)}" x2="{px(x)}" y2="{py(y2)}" {dim}/>'
                f'<line x1="{px(x) - 5}" y1="{py(y1)}" x2="{px(x) + 5}" y2="{py(y1)}" {dim}/><line x1="{px(x) - 5}" y1="{py(y2)}" x2="{px(x) + 5}" y2="{py(y2)}" {dim}/>'
                f'<text x="{tx}" y="{(py(y1) + py(y2)) / 2 + 5}" fill="{CHALK}" font-size="14" text-anchor="{"end" if left else "start"}" font-family="T">{text}</text>')
    dims = (hdim(6, 42, -1.6, "36") + vdim(2.5, 4, 31, "27") + vdim(50.5, 4, 46.5, "42.5", left=False) +
            f'<line x1="{px(24)}" y1="{py(-0.5)}" x2="{px(24)}" y2="{py(48)}" stroke="{CHALK}" stroke-opacity=".5" stroke-dasharray="4 4"/>' +
            hdim(12, 36, 34.5, "24", above=False, tc=BLACK) + hdim(16.5, 31.5, 38.5, "15", above=False, tc=BLACK) +
            f'<line x1="{px(12)}" y1="{py(24.5)}" x2="{px(12)}" y2="{py(34.5)}" stroke="{CHALK}" stroke-opacity=".35" stroke-dasharray="3 3"/>'
            f'<line x1="{px(36)}" y1="{py(24.5)}" x2="{px(36)}" y2="{py(34.5)}" stroke="{CHALK}" stroke-opacity=".35" stroke-dasharray="3 3"/>'
            f'<line x1="{px(16.5)}" y1="{py(20)}" x2="{px(16.5)}" y2="{py(38.5)}" stroke="{CHALK}" stroke-opacity=".35" stroke-dasharray="3 3"/>'
            f'<line x1="{px(31.5)}" y1="{py(20)}" x2="{px(31.5)}" y2="{py(38.5)}" stroke="{CHALK}" stroke-opacity=".35" stroke-dasharray="3 3"/>'
            f'<circle cx="{px(40.5)}" cy="{py(5.5)}" r="{U(6.5)}" fill="none" stroke="{LIVE}" stroke-width="1.25" stroke-dasharray="3 3"/>'
            f'<line x1="{px(46.6)}" y1="{py(5.5)}" x2="{px(52)}" y2="{py(5.5)}" {dim}/>'
            f'<text x="{px(52.6)}" y="{py(5.5) + 5}" fill="{CHALK}" font-size="14" font-family="T">ø 8.5, ring 2.25</text>')
    svg = f'<svg class="a" style="left:0;top:0" width="{pw:.0f}" height="{ph:.0f}">{grid}{m}{dims}</svg>'
    rows = [("Grid", "48 × 48 units"), ("Mark box", "38.75 × 45.25 (with the dot)"), ("Head", "36 × 27, ends r 13.5, a 4 : 3 stadium"),
            ("Pitch cut", "24 × 14, r 7: two thirds of the head's width"), ("Centre bar", "15 × 5, r 2.5, 4.5 clear on every side"),
            ("Walls", "6 at the sides, 6.5 at the top and bottom"), ("Point", "Tip at 46.5, on the centre line x 24"),
            ("Live dot", "ø 8.5 at (40.5, 5.5), cut ring 2.25"), ("At 16 px", "Walls 2.17 px, the pitch stays open")]
    li = "".join(f'<li class="kv" style="grid-template-columns:120px 1fr"><span class="cap" style="color:{DMUTE}">{a}</span><span class="num">{b}</span></li>' for a, b in rows)
    body = f"""{title("Proportions")}
      {lede("The key measures in grid units. Scale the mark as one piece. These numbers are for checking, never for redrawing.")}
      {box(ML, TOP, pw, ph, svg, bg=DPANEL)}
      <ul class="rows a" style="left:{X(8) + 24:.0f}px;top:{TOP}px;width:{SP(5) - 24:.0f}px">{li}</ul>"""
    doc.add(body, "dark", title="Proportions", key="proportions")


def lockups_page(doc):
    tw, th = SP(6), (BOT - TOP - G) / 2
    items = [("lockup", "Horizontal lockup", "The default. Headers, posters, the website, documents and anywhere with room to the side", 520, None),
             ("stacked", "Stacked lockup", "Square and tall spaces: title cards, the end of a video, merchandise", None, 196),
             ("mark", "Mark", "Small spaces and places that already say ARENA: the app icon, map, avatars, favicon", None, 170),
             ("wordmark", "Wordmark", "Only when the pin is already on the page, or in a line of text such as a legal footer", 420, None)]
    out = ""
    for i, (kind, name, use, w, h) in enumerate(items):
        r, c = divmod(i, 2)
        inner = (f'<div class="a center" style="left:0;right:0;top:0;bottom:84px">{logo(kind, "colour-on-dark" if kind != "wordmark" else "chalk", w=w, h=h)}</div>'
                 + label(name, use, CHALK, DMUTE))
        out += box(ML + c * (tw + G), TOP + r * (th + G), tw, th, inner, bg=BLACK, extra=f"box-shadow:inset 0 0 0 1px {DLINE}")
    body = f"""{title("Lockups")}
      {lede("Four ways to sign. Use the horizontal lockup by default and the mark alone once ARENA is already named nearby.")}
      {out}"""
    doc.add(body, "dark", title="Lockups", key="lockups")


def lockup_geometry_page(doc):
    # horizontal lockup with its measures in cap heights (C)
    vb = F.LOCKUP[0]
    cap = 687.54
    wpx = 900
    s = wpx / vb[2]
    pw, ph1 = SP(12), 300
    ox, oy = 120, 56
    xs = lambda x: ox + (x - vb[0]) * s
    ys = lambda y: oy + (y - vb[1]) * s
    gl = lambda y, t: (f'<line x1="{ox - 40}" y1="{ys(y)}" x2="{ox + wpx + 40}" y2="{ys(y)}" stroke="{PITCH}" stroke-width="1" stroke-dasharray="4 4"/>'
                       f'<text x="{ox + wpx + 52}" y="{ys(y) + 5}" font-size="14" fill="{MUTE}" font-family="T">{t}</text>')
    bx0, by0, bx1, by1 = F.bounds("lockup", "body")
    dx0, dy0, dx1, dy1 = F.bounds("lockup", "dot")
    wx0 = F.bounds("lockup", "word")[0]
    ann = (gl(-cap, "cap height, C") + gl(0, "baseline") + gl(dy0, "mark top, 1.75 C above the tip") + gl(by1, "tip, 0.37 C below the baseline")
           + gl(-512.13, "pitch centre, 0.75 C"))
    gapy = ys(-cap) - 18
    ann += (f'<line x1="{xs(dx1)}" y1="{gapy}" x2="{xs(wx0)}" y2="{gapy}" stroke="{BLACK}" stroke-width="1.25"/>'
            f'<line x1="{xs(dx1)}" y1="{gapy - 5}" x2="{xs(dx1)}" y2="{gapy + 5}" stroke="{BLACK}" stroke-width="1.25"/>'
            f'<line x1="{xs(wx0)}" y1="{gapy - 5}" x2="{xs(wx0)}" y2="{gapy + 5}" stroke="{BLACK}" stroke-width="1.25"/>'
            f'<text x="{xs(wx0) + 8}" y="{gapy + 5}" font-size="14" fill="{BLACK}" font-family="T">0.57 C</text>')
    svg1 = (f'<svg class="a" style="left:0;top:0" width="{pw}" height="{ph1}">{ann}</svg>'
            f'<div class="a" style="left:{ox}px;top:{oy}px">{logo("lockup", "colour-on-light", w=wpx)}</div>')
    # stacked
    vb2 = F.STACKED[0]
    h2 = 196
    s2 = h2 / vb2[3]
    w2 = vb2[2] * s2
    pw2, ph2 = SP(6), BOT - TOP - ph1 - G
    o2x, o2y = (pw2 - w2) / 2 - 40, (ph2 - h2) / 2
    y2 = lambda y: o2y + (y - vb2[1]) * s2
    tip = F.bounds("stacked", "body")[3]
    ann2 = (f'<line x1="{o2x + w2 + 20}" y1="{y2(tip)}" x2="{o2x + w2 + 20}" y2="{y2(-cap)}" stroke="{BLACK}" stroke-width="1.25"/>'
            f'<line x1="{o2x + w2 + 15}" y1="{y2(tip)}" x2="{o2x + w2 + 25}" y2="{y2(tip)}" stroke="{BLACK}" stroke-width="1.25"/>'
            f'<line x1="{o2x + w2 + 15}" y1="{y2(-cap)}" x2="{o2x + w2 + 25}" y2="{y2(-cap)}" stroke="{BLACK}" stroke-width="1.25"/>'
            f'<text x="{o2x + w2 + 34}" y="{(y2(tip) + y2(-cap)) / 2 + 5}" font-size="14" fill="{BLACK}" font-family="T">1.0 C</text>'
            f'<line x1="{o2x + w2 / 2}" y1="{o2y - 10}" x2="{o2x + w2 / 2}" y2="{o2y + h2 + 10}" stroke="{PITCH}" stroke-dasharray="4 4"/>')
    svg2 = (f'<svg class="a" style="left:0;top:0" width="{pw2:.0f}" height="{ph2:.0f}">{ann2}</svg>'
            f'<div class="a" style="left:{o2x:.0f}px;top:{o2y:.0f}px">{logo("stacked", "colour-on-light", h=h2)}</div>')
    specs = [("Wordmark", "Archivo Expanded, weight 800, width 125, tracking +30, drawn as outlines"),
             ("Width", "The wordmark is 6.89 C wide"),
             ("Horizontal", "Mark 1.75 C tall. 0.57 C from the dot to the A"),
             ("Stacked", "Mark 2.2 C tall, 1.0 C above the caps, its box centred on the word"),
             ("Rule", "Use the files. Never re-space or re-align the parts by eye")]
    li = "".join(f'<li class="kv" style="grid-template-columns:112px 1fr"><span class="cap">{a}</span><span>{esc(b)}</span></li>' for a, b in specs)
    body = f"""{title("Lockup geometry")}
      {lede("Every measure is in C, the height of the capitals. The parts are locked together in the files.")}
      {box(ML, TOP, pw, ph1, svg1, bg=PANEL)}
      {box(ML, TOP + ph1 + G, pw2, ph2, svg2, bg=PANEL)}
      <ul class="rows a" style="left:{X(7):.0f}px;top:{TOP + ph1 + G - 12}px;width:{SP(6):.0f}px">{li}</ul>"""
    doc.add(body, "light", title="Lockup geometry", key="lockgeo")


def colour_versions_page(doc):
    big = box(ML, TOP, SP(6), BOT - TOP,
              f'<div class="a center" style="left:0;right:0;top:0;bottom:84px">{logo("lockup", "colour-on-dark", w=520)}</div>'
              + label("Primary: colour on Black", "Chalk, with the live dot in Live green. Use it wherever you can", CHALK, DMUTE),
              bg=BLACK, extra=f"box-shadow:inset 0 0 0 1px {DLINE}")
    tiles = [("Colour on Night", "colour-on-dark", NIGHT, NSUB, "Second dark ground"),
             ("Chalk on Black", "chalk", BLACK, DMUTE, "One colour, dark"),
             ("Colour on Chalk", "colour-on-light", CHALK, MUTE, "The light variant"),
             ("Black on Chalk", "black", CHALK, MUTE, "One colour, light"),
             ("Chalk on Night", "chalk", NIGHT, NSUB, "One colour on Night"),
             ("Black on Mint", "black", MINT, "#56615A", "Quiet light panels")]
    tw, th = (SP(6) - G) / 2, (BOT - TOP - 2 * G) / 3
    out = ""
    for i, (name, way, bg, sub, use) in enumerate(tiles):
        r, c = divmod(i, 2)
        ink = CHALK if bg in (BLACK, NIGHT) else BLACK
        hair = f"box-shadow:inset 0 0 0 1px {DLINE}" if bg == BLACK else ""
        out += box(X(7) + c * (tw + G), TOP + r * (th + G), tw, th,
                   f'<div class="a center" style="left:0;right:0;top:0;bottom:56px">{logo("lockup", way, w=230)}</div>'
                   + label(name, use, ink, sub, bottom=20, size=17), bg=bg, cls="tile", extra=hair)
    body = f"""{title("Colour versions")}
      {lede("ARENA is dark first. Chalk with the live dot on Black or Night is the primary logo. The light versions are the secondary variant, for light grounds only.")}
      {big}{out}"""
    doc.add(body, "dark", title="Colour versions", key="versions")


def _lum_under(path, crop, region, scrim=None):
    """Mean relative luminance of a region of a cropped photo, optionally under a Black scrim (alpha 0..1 ramp)."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    w, h = im.size
    reg = im.crop((int(region[0] * w), int(region[1] * h), int(region[2] * w), int(region[3] * h))).resize((64, 64))
    px = list(reg.getdata())
    lums = []
    for i, (r, g, b) in enumerate(px):
        a = 0
        if scrim:
            yy = (i // 64) / 63
            y_abs = region[1] + yy * (region[3] - region[1])
            a = scrim(y_abs)
        c = [v * (1 - a) + 10 * a for v in (r, g, b)]
        lums.append(F.T.lum("#%02X%02X%02X" % tuple(int(v) for v in c)))
    lums.sort()
    return lums[int(len(lums) * .9)]  # the bright end (90th percentile) is what the logo has to beat


def photography_logo_page(doc):
    tw, th = (SP(12) - 2 * G) / 3, BOT - TOP - 120
    # 1 calm area: night court, logo on the dark wall above the floodlight halo
    c1 = (0, 0.24, 1, 0.66)
    p1 = photo("hoop_night.jpg", 1200, crop=c1, tag="hoop_night_mid")
    # 2 busy daylight photo with a scrim at the bottom
    c2 = (0, 0.18, 1, 0.66)
    p2 = photo("ball_beach.jpg", 1200, crop=c2, tag="ball_beach_mid")
    scrim = lambda y: max(0.0, min(0.72, (y - 0.45) / 0.55 * 0.72 * 1.4))
    l1 = _lum_under(os.path.join(F.PHOTOS, "hoop_night.jpg"), c1, (0.08, 0.06, 0.72, 0.2))
    l2a = _lum_under(os.path.join(F.PHOTOS, "ball_beach.jpg"), c2, (0.08, 0.78, 0.72, 0.92))
    l2 = _lum_under(os.path.join(F.PHOTOS, "ball_beach.jpg"), c2, (0.08, 0.78, 0.72, 0.92), scrim)
    ch = F.T.lum(CHALK)
    r1, r2a, r2 = (ch + .05) / (l1 + .05), (ch + .05) / (l2a + .05), (ch + .05) / (l2 + .05)
    lw = tw * .6
    cell = lambda src, extra: (f'{img(src)}{extra}')
    t1 = cell(p1, f'<div class="a" style="left:24px;top:28px">{logo("lockup", "colour-on-dark", w=lw)}</div>')
    t2 = cell(p2, f'<div class="a" style="left:0;right:0;bottom:0;height:55%;background:linear-gradient(180deg,rgba(10,11,10,0) 0%,rgba(10,11,10,.72) 72%,rgba(10,11,10,.72) 100%)"></div>'
              f'<div class="a" style="left:24px;bottom:28px">{logo("lockup", "colour-on-dark", w=lw)}</div>')
    # 3 the scrim spec, drawn
    spec = (f'<div class="a" style="left:24px;right:24px;top:24px;bottom:24px;border-radius:8px;overflow:hidden;background:{STONE}">'
            f'<div class="a" style="left:0;right:0;bottom:0;height:55%;background:linear-gradient(180deg,rgba(10,11,10,0) 0%,rgba(10,11,10,.72) 72%,rgba(10,11,10,.72) 100%)"></div>'
            f'<div class="a" style="left:0;right:0;top:45%;border-top:1px dashed {CHALK}"></div>'
            f'<div class="a cap" style="left:16px;top:calc(45% + 8px);color:{CHALK}">0%</div>'
            f'<div class="a" style="left:0;right:0;top:84.6%;border-top:1px dashed {CHALK}"></div>'
            f'<div class="a cap" style="left:16px;top:calc(84.6% - 26px);color:{CHALK}">72% from here down</div>'
            f'<div class="a" style="left:16px;bottom:16px">{logo("lockup", "colour-on-dark", w=lw * .7)}</div></div>')
    caps = [("Calm area, no scrim", f"Chalk against the dark wall: {r1:.1f} : 1 at the brightest point under the logo"),
            ("Busy area, with the scrim", f"{r2a:.1f} : 1 without it, {r2:.1f} : 1 with it. The scrim brings the brightest point under the logo past 4.5 : 1"),
            ("The scrim", "Black, from 0% to 72% over the lower 55% of the picture, flat for the last 15%. Same at the top, mirrored")]
    out = ""
    for i, (src, (a, b)) in enumerate(zip((t1, t2, spec), caps)):
        left = ML + i * (tw + G)
        out += box(left, TOP, tw, th, src, bg=DPANEL if i == 2 else BLACK)
        out += f'<div class="a" style="left:{left:.0f}px;top:{TOP + th + 16}px;width:{tw:.0f}px"><div class="lab">{a}</div><div class="cap" style="margin-top:4px">{esc(b)}</div></div>'
    body = f"""{title("On photography")}
      {lede("Put the logo on a calm, dark part of the picture. If it's busy or bright, add a Black scrim so chalk keeps at least 4.5 : 1.")}
      {out}"""
    doc.add(body, "dark", title="On photography", key="onphoto")


def clear_space_page(doc):
    items = [("mark", "Mark", "X = 0.29 × the mark's height", 140, None),
             ("stacked", "Stacked lockup", "X = 0.5 × the cap height", 150, None),
             ("lockup", "Horizontal lockup", "X = 0.5 × the cap height", None, 560)]
    cw = [SP(3), SP(3), SP(6)]
    ph = BOT - TOP - 96
    out = ""
    left = ML
    for (kind, name, rule, h, w), pw in zip(items, cw):
        vb = F.LOGOS[kind][0]
        k = 1.0 if kind == "mark" else (F.bounds(kind, "body")[2] - F.bounds(kind, "body")[0]) / 36
        Xu = 13 * k
        if h:
            s = h / vb[3]
        else:
            s = w / vb[2]
        lw, lh = vb[2] * s, vb[3] * s
        xp = Xu * s
        ox, oy = (pw - lw) / 2, (ph - lh) / 2
        ring = (f'<div class="a" style="left:{ox - xp:.1f}px;top:{oy - xp:.1f}px;width:{lw + 2 * xp:.1f}px;height:{lh + 2 * xp:.1f}px;'
                f'background:{MINT};outline:1px dashed {PITCH};outline-offset:-1px"></div>'
                f'<div class="a" style="left:{ox:.1f}px;top:{oy:.1f}px;width:{lw:.1f}px;height:{lh:.1f}px;background:{PANEL}"></div>')
        unit = lambda x, y: (f'<svg class="a" style="left:{x:.1f}px;top:{y:.1f}px" width="{xp:.1f}" height="{xp:.1f}" viewBox="0 0 13 13">'
                             f'<circle cx="6.5" cy="6.5" r="6.1" fill="none" stroke="{PITCH}" stroke-width="{0.8 / s * 13 / xp * s:.2f}" stroke-dasharray="1 1"/>'
                             f'<circle cx="6.5" cy="6.5" r="4.25" fill="{PITCH}"/></svg>')
        marks = unit(ox - xp, oy + lh / 2 - xp / 2) + unit(ox + lw, oy + lh / 2 - xp / 2) + unit(ox + lw / 2 - xp / 2, oy - xp) + unit(ox + lw / 2 - xp / 2, oy + lh)
        inner = ring + marks + f'<div class="a" style="left:{ox:.1f}px;top:{oy:.1f}px">{logo(kind, "colour-on-light", w=lw)}</div>'
        out += box(left, TOP, pw, ph, inner, bg=PANEL)
        out += f'<div class="a" style="left:{left:.0f}px;top:{TOP + ph + 16}px;width:{pw:.0f}px"><div class="lab">{name}</div><div class="cap" style="margin-top:2px">{rule}</div></div>'
        left += pw + G
    body = f"""{title("Clear space")}
      {lede("X is the live dot with its ring. Keep X clear on every side, so the space grows with the logo. Nothing enters the mint zone.")}
      {out}"""
    doc.add(body, "light", title="Clear space", key="clearspace")


def min_sizes_page(doc):
    items = [("mark", "Mark", 16, None, "16 px tall", "6 mm tall", "Below 24 px, use the app icon tile instead"),
             ("lockup", "Horizontal lockup", None, 96, "96 px wide", "25 mm wide", "The pitch reads down to here"),
             ("stacked", "Stacked lockup", None, 64, "64 px wide", "18 mm wide", "Use the horizontal lockup if it gets smaller"),
             ("wordmark", "Wordmark", None, 64, "64 px wide", "18 mm wide", "Caps are 9.3 px tall at this size")]
    cw = SP(3)
    out = ""
    for i, (kind, name, h, w, scr, prt, note) in enumerate(items):
        left = ML + i * (cw + G)
        way = "chalk" if kind == "wordmark" else "colour-on-dark"
        way_l = "black" if kind == "wordmark" else "colour-on-light"
        a1 = box(0, 0, cw, 150, f'<div class="a center" style="inset:0">{logo(kind, way, w=w, h=h)}</div><div class="a cap" style="left:16px;top:12px;color:{DMUTE}">Actual size</div>', bg=BLACK, cls="tile")
        a2 = box(0, 162, cw, 176, f'<div class="a center" style="left:0;right:0;top:36px;bottom:8px">{logo(kind, way_l, w=w and w * 3, h=h and h * 3)}</div><div class="a cap" style="left:16px;top:12px">3 × for reading</div>', bg=PAPER, cls="tile")
        spec = (f'<div class="a" style="left:0;right:0;top:366px"><div class="lab">{name}</div>'
                f'<ul class="rows" style="margin-top:12px"><li class="kv" style="grid-template-columns:72px 1fr"><span class="cap">Screen</span><span class="num">{scr}</span></li>'
                f'<li class="kv" style="grid-template-columns:72px 1fr"><span class="cap">Print</span><span class="num">{prt}</span></li>'
                f'<li><span class="cap">{esc(note)}</span></li></ul></div>')
        out += f'<div class="a" style="left:{left:.0f}px;top:{TOP}px;width:{cw:.0f}px;height:{BOT - TOP}px">{a1}{a2}{spec}</div>'
    body = f"""{title("Minimum sizes")}
      {lede("Below these sizes the pitch and the dot start to close up. Pixels on screen, millimetres in print.")}
      {out}"""
    doc.add(body, "light", title="Minimum sizes", key="minsize")


# ------------------------------------------------------------------------------------------------ misuse
def _misuse(kind):
    h = 120
    if kind == "stretch":
        return f'<div style="transform:scaleX(1.55)">{logo("mark", "colour-on-dark", h=h)}</div>'
    if kind == "rotate":
        return f'<div style="transform:rotate(-24deg)">{logo("mark", "colour-on-dark", h=h)}</div>'
    if kind == "dot":
        return logo("mark", fills=(CHALK, "#3D7BFF", CHALK), h=h)
    if kind == "move":
        x0, y0, bw, bh = F.MARK[0]
        s = h / bh
        return (f'<div style="position:relative">{logo("mark", "colour-on-dark", h=h, nodot=True)}'
                f'<div class="a" style="left:{(24 - 4.25 - x0) * s:.1f}px;top:{(-6 - y0) * s:.1f}px;width:{8.5 * s:.1f}px;height:{8.5 * s:.1f}px;border-radius:50%;background:{LIVE}"></div></div>')
    if kind == "redraw":
        src = open(os.path.join(F.BR, "04_Directions", "R2", "D4_LivePin", "pin_A_round_colour.svg")).read()
        src = src.replace(f'fill="{NIGHT}"', f'fill="{CHALK}"')
        vb = re.search(r'viewBox="([^"]+)"', src).group(1)
        inner = src[src.index(">") + 1:src.rindex("</svg>")]
        return f'<svg viewBox="{vb}" height="{h * 48 / 45.25:.0f}" width="{h * 48 / 45.25:.0f}" style="display:block">{inner}</svg>'
    if kind == "outline":
        vb = F.MARK[0]
        ps = "".join(f'<path fill="none" stroke="{CHALK}" stroke-width="0.6" d="{d}"/>' for _, d in F.MARK[1])
        return f'<svg viewBox="{" ".join(map(str, vb))}" height="{h}" width="{h * vb[2] / vb[3]:.1f}" style="display:block">{ps}</svg>'
    if kind == "shadow":
        return f'<div style="filter:drop-shadow(0 0 14px rgba(34,226,122,.9)) drop-shadow(8px 12px 6px rgba(0,0,0,.9))">{logo("mark", "colour-on-dark", h=h)}</div>'
    if kind == "gradient":
        vb = F.MARK[0]
        return (f'<svg viewBox="{" ".join(map(str, vb))}" height="{h}" width="{h * vb[2] / vb[3]:.1f}" style="display:block">'
                f'<defs><linearGradient id="gm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{LIVE}"/><stop offset="1" stop-color="#2F6BFF"/></linearGradient></defs>'
                f'<path fill="url(#gm)" d="{F.MARK[1][0][1]}"/><path fill="{LIVE}" d="{F.MARK[1][1][1]}"/></svg>')
    if kind == "font":
        return (f'<div style="display:flex;align-items:center;gap:14px">{logo("mark", "colour-on-dark", h=64)}'
                f'<span style="font-family:T;font-weight:400;font-size:52px;letter-spacing:-.02em;color:{CHALK}">Arena</span></div>')
    if kind == "status":
        return logo("mark", fills=("#E5484D", LIVE, CHALK), h=h)
    if kind == "contrast":
        return logo("mark", fills=(NIGHT, NIGHT, NIGHT), h=h)
    return ""


MISUSE = [
    ("stretch", "Don't stretch or squash it", "Scale it as one piece. The head is a 4 : 3 stadium"),
    ("rotate", "Don't rotate it", "The point always faces straight down, like a pin on a map"),
    ("dot", "Don't recolour the dot", "The dot is always Live green. Any other colour reads as a different signal"),
    ("move", "Don't move the dot", "It sits in its cut at the right shoulder, nowhere else"),
    ("redraw", "Don't redraw or round the pin", "A round head is any map pin. Use the files, never a copy"),
    ("outline", "Don't outline it", "The pin is solid. An outline loses the pitch at small sizes"),
    ("shadow", "Don't add shadows or glows", "Flat colour only, on screen and in print"),
    ("gradient", "Don't fill it with a gradient", "One flat colour for the body, Live green for the dot"),
    ("photo", "Don't put it on a busy photo without a scrim", "Find a calm area or use the Black scrim, see " + pref("onphoto")),
    ("font", "Don't set the name in another font", "The wordmark is drawn. Use the lockup file, never typed text"),
    ("status", "Don't use a status colour on the pin", "Status colours live on badges only. The pin never turns red or amber"),
    ("contrast", "Don't use a low-contrast ground", "Night on Black disappears. Stick to the approved pairs"),
]


def misuse_pages(doc):
    tw, th = SP(4), (BOT - TOP - G) / 2
    busy = photo("ball_beach.jpg", 900, crop=(0, 0.18, 1, 0.5), tag="ball_beach_busy")
    for pi in range(2):
        out = ""
        for i, (kind, name, why) in enumerate(MISUSE[pi * 6:(pi + 1) * 6]):
            r, c = divmod(i, 3)
            left, top = ML + c * (tw + G), TOP + r * (th + G)
            if kind == "photo":
                well = (f'<div class="a" style="left:8px;right:8px;top:8px;height:184px;border-radius:16px;overflow:hidden">{img(busy)}'
                        f'<div class="a center" style="inset:0">{logo("lockup", "colour-on-dark", w=220)}</div></div>')
            else:
                bg = BLACK
                well = (f'<div class="a center" style="left:8px;right:8px;top:8px;height:184px;border-radius:16px;background:{bg};overflow:hidden">{_misuse(kind)}</div>')
            cap = (f'<div class="a" style="left:24px;right:24px;top:212px"><div style="display:flex;gap:8px;align-items:center">{cross(BLACK)}'
                   f'<span class="lab">{esc(name)}</span></div><div class="cap" style="margin-top:4px;padding-left:24px">{esc(tidy(why))}</div></div>')
            out += box(left, top, tw, th, well + cap, bg=PANEL)
        body = f"""{title("Misuse" if pi == 0 else "Misuse, continued")}
          {lede("Each of these is drawn wrong on purpose. Use the files as they are, and if a layout seems to need one of these, change the layout.") if pi == 0 else lede("If you're unsure, use the primary logo on Black. It's always right.")}
          {out}"""
        doc.add(body, "light", title="Misuse", key=f"misuse{pi + 1}")


# ================================================================================================ order
def build(doc):
    import final_pages2 as Q
    cover(doc)
    contents(doc)
    brand_page(doc)
    opener(doc, "01", "Logo", "The Live Pin: what it means, how it's built and how to use it well.",
           [("The Live Pin", "mark"), ("Construction", "construction"), ("Lockups", "lockups"), ("Colour versions", "versions"),
            ("Clear space", "clearspace"), ("Misuse", "misuse1")],
           f'<div class="center" style="position:absolute;inset:0;background:{NIGHT}">{logo("mark", "colour-on-dark", h=520)}</div>', "s1")
    mark_page(doc)
    construction_page(doc)
    proportions_page(doc)
    lockups_page(doc)
    lockup_geometry_page(doc)
    colour_versions_page(doc)
    photography_logo_page(doc)
    clear_space_page(doc)
    min_sizes_page(doc)
    misuse_pages(doc)

    opener(doc, "02", "Colour|and type", "Dark first. Seven colours, two typefaces and a short list of rules.",
           [("Colour palette", "palette"), ("Dark first", "darkfirst"), ("Display type", "display"), ("Text type", "text"), ("Type scale", "scale")],
           Q.colour_hero(), "s2")
    Q.palette_page(doc)
    Q.dark_first_page(doc)
    Q.display_type_page(doc)
    Q.text_type_page(doc)
    Q.type_scale_page(doc)

    opener(doc, "03", "System", "Status badges, pins for every sport, the app icon and the icon set: the parts the app is built from.",
           [("Status system", "status"), ("Status on the mark", "statusmark"), ("Pins by sport", "pins"), ("App icon", "appicon"),
            ("Icon rules", "iconrules"), ("Icon set", "iconset")],
           Q.pins_hero(), "s3")
    Q.status_page(doc)
    Q.status_mark_page(doc)
    Q.pins_page(doc)
    Q.app_icon_page(doc)
    Q.app_icon_devices_page(doc)
    Q.icon_rules_page(doc)
    Q.icon_set_page(doc)

    street = K.A.jpg(os.path.join(F.STREET, "D4_LivePin_street_1.jpg"), "street/street_1_hero", 1456, q=86)
    opener(doc, "04", "In use", "The app, notifications, photography, posters and motion, all on the same dark ground.",
           [("In the product", "product"), ("Photography", "photo"), ("Image containers", "containers"), ("Poster system", "postersys"),
            ("Poster gallery", "gallery"), ("Motion", "motion")],
           img(street, "object-position:8% 50%"), "s4")
    Q.product_page(doc)
    Q.notifications_page(doc)
    Q.photography_page(doc)
    Q.photo_donts_page(doc)
    Q.containers_page(doc)
    Q.poster_system_page(doc)
    Q.gallery_pages(doc)
    Q.street_pages(doc)
    Q.motion_page(doc)
    Q.motion_stills_page(doc)

    opener(doc, "05", "Voice|and files", "How ARENA talks, every file in the package, and the credits.",
           [("Voice and tone", "voice"), ("Headlines", "copy"), ("Files and downloads", "files"), ("Photo credits", "credits"),
            ("Fonts and next steps", "fonts")],
           Q.voice_hero(), "s5")
    Q.voice_page(doc)
    Q.copy_page(doc)
    Q.files_page(doc)
    Q.credits_pages(doc)
    Q.back_cover(doc)
    return [[("", "Start", [("The brand in one page", "brand")]),
             ("01", "Logo", [("The Live Pin", "mark"), ("Construction", "construction"), ("Proportions", "proportions"), ("Lockups", "lockups"),
                             ("Lockup geometry", "lockgeo"), ("Colour versions", "versions"), ("On photography", "onphoto"),
                             ("Clear space", "clearspace"), ("Minimum sizes", "minsize"), ("Misuse", "misuse1")])],
            [("02", "Colour and type", [("Colour palette", "palette"), ("Dark first", "darkfirst"), ("Display type", "display"),
                                        ("Text type", "text"), ("Type scale", "scale")]),
             ("03", "System", [("Status system", "status"), ("Status on the mark", "statusmark"), ("Pins by sport", "pins"),
                               ("App icon", "appicon"), ("App icon in use", "appdevices"), ("Icon rules", "iconrules"), ("Icon set", "iconset")])],
            [("04", "In use", [("In the product", "product"), ("Notifications", "notify"), ("Photography", "photo"),
                               ("Image containers", "containers"), ("Poster system", "postersys"), ("Poster gallery", "gallery"),
                               ("On the street", "street"), ("Motion", "motion"), ("Launch explainer", "explainer")]),
             ("05", "Voice and files", [("Voice and tone", "voice"), ("Headlines", "copy"), ("Files and downloads", "files"),
                                        ("Credits", "credits")])]]
