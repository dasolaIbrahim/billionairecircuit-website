"""Pages of the final ARENA brand identity: the front, 01 Logo and 02 Colour and type.

Every page sits on the 12-column grid from final_kit (1920 x 1080, 96 px margins, 32 px gutters, six rows).
Blocks are placed with at(); pictures that bleed run to column 0 or 13 and row 0 or 7.
Cross references are written {{p:key}} and resolved once every page exists.
The pin, lockups and wordmark are only ever drawn from their build files (final_lib), never redrawn."""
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
from final_kit import (at, d, t, title, fig, fx, ab, img, block, esc, tidy, red_mark, scrim, designed_by, dw,  # noqa: E402
                       BLACK, NIGHT, PITCH, SIGNAL, CHALK, MINT, STONE, GRAPH, RED, TONES, X, SP, Y, SPR, M, G, W, H)

logo = F.logo_svg
FINAL = os.path.join(F.BR, "08_Mockups", "Final")
USED = {}  # (folder, file) -> pages the photo appears on, for the credits page


def page_no():
    return len(K.DOC.pages) + 1


def pic(folder, file, long=1600, crop=None, fn=None, tag=None, q=82):
    """A photo from 08_Mockups/Final/<folder>, downsized into the web folder, and noted for the credits."""
    USED.setdefault((folder, file), set()).add(page_no())
    name = f"{folder}/{tag or file.rsplit('.', 1)[0]}"
    return K.A.jpg(os.path.join(FINAL, folder, file), name, long, q=q, crop=crop, fn=fn)


def pref(key):
    return "{{p:" + key + "}}"


def lab(text, cls="", area=""):
    """A small label: Sora 600 at 18 px."""
    return block(esc(text), area, f"z0 w6 {cls}".strip())


def tilecap(name, why):
    return f'<div class="tc"><p class="z1 w6">{esc(tidy(name))}</p><p class="z0 mute">{esc(tidy(why))}</p></div>'


def opener(num, name, line, key, bg=None, pos="50% 50%", tone="k", side="left", strength=.86, reach=70, ar="4/5", extra=""):
    """A part opener: a full-bleed photo (or a colour field) with the part number and name in big capitals."""
    lines = name.split("|")
    size = 5 if max(dw(s, K.SIZES[5]) for s in lines) <= SP(12) else 4
    ink_num = SIGNAL if tone in ("k", "n", "g") else (BLACK if tone == "s" else NIGHT)
    if tone == "c":
        ink_num = PITCH
    head = (f'<div class="d z{size} num" style="color:{ink_num}">{num}</div>'
            + "".join(f'<div class="d z{size}">{esc(s)}</div>' for s in lines)
            + f'<p class="z2 opl">{esc(tidy(line))}</p>')
    body = ""
    if bg:
        body += fig(bg, at(0, 13, 0, 7), ar, pos, "bg bleed first last", inner=scrim(side, strength, reach))
    body += extra
    body += block(head, at(1, 12, 1, 6), "end opn")
    doc_title = " ".join(lines).title().replace("And", "and")
    K.DOC.add(body, tone, foot=False, title=f"{num} {doc_title}", key=key, kind="ov opener" if bg else "opener")


# ================================================================================================ front
def cover():
    ph = 1200
    area_x = X(5)
    pin = ab(logo("mark", fills=(BLACK, SIGNAL, BLACK), h=ph, ring=BLACK), 780 - area_x, 150 - M)
    body = (block(logo("wordmark", fills=(BLACK, BLACK, BLACK), w=430), at(1, 4, 1, 1), "start")
            + fx(pin, round(W - area_x), 984, at(5, 13, 1, 7), "cov-pin", style="align-items:flex-start")
            + d("Brand<br>identity", 4, at(1, 5, 4, 5), cls="end")
            + block(f'<p class="z1 w5">Final edition, December 2026</p>{designed_by(BLACK, 18)}', at(1, 5, 6, 6), "end cov-by"))
    K.DOC.add(body, "s", foot=False, title="Cover", key="cover", kind="cover")


PARTS = [  # number, name, one line, first page key
    ("01", "Logo", "The Live Pin, how it's built and how to use it", "s1"),
    ("02", "Colour and type", "Signal green on a dark base, and one typeface", "s2"),
    ("03", "System", "Status, pins for every sport, the app icon and the icons", "s3"),
    ("04", "In use", "The app, photography, posters and the brand out in the city", "s4"),
    ("05", "Motion and voice", "How ARENA moves and how it talks", "s5"),
    ("06", "Files", "The files, the credits and what comes next", "s6"),
]


def contents():
    out = title("Contents", at(1, 6, 1, 1))
    out += t(f'<span class="mute">Start with</span> <a href="#p{{{{p:brand}}}}">the brand in one page, page {pref("brand")}</a>', 1,
             at(7, 12, 1, 1), cls="start")
    for i, (num, name, line, key) in enumerate(PARTS):
        r, c = divmod(i, 3)
        area = at(1 + 4 * c, 4 + 4 * c, 2 + 2 * r, 3 + 3 * r) + (";margin-top:72px" if r else "")
        inner = (f'<a class="toc-a" href="#p{pref(key)}"><div class="d z4 num sig">{num}</div>'
                 f'<div class="d z2" style="margin-top:28px">{esc(name)}</div>'
                 f'<p class="z1 mute" style="margin-top:12px">{esc(line)}</p>'
                 f'<p class="z0 w6 num" style="margin-top:16px">Page {pref(key)}</p></a>')
        out += block(inner, area, "rule start")
    K.DOC.add(out, "k", title="Contents", key="contents")


def intro():
    src = pic("scenes", "court_floodlight.jpg", 2000, tag="court_floodlight")
    body = (fig(src, at(0, 13, 0, 7), "4/5", "38% 50%", "bg bleed first last", inner=scrim("bottom", .9, 58))
            + d("The home of<br>local sport", 4, at(5, 12, 5, 6), cls="end", style="text-align:right"))
    K.DOC.add(body, "k", foot=False, title="The home of local sport", key="intro", kind="ov")


def brand_page():
    attrs = [("Live", "It's on now, and you can see it"), ("Trusted", "Real venues, clear prices, no surprises"),
             ("Communal", "The regulars, the crowd, the group chat"), ("Competitive", "Fair games and results that count"),
             ("Effortless", "From where to booked in two taps")]
    body = (lab("The brand in one page", "mute start", at(1, 6, 1, 1))
            + d("Get more people<br>playing", 4, at(1, 12, 1, 2), cls="end")
            + t("ARENA is the home of local sport in Lagos. It makes every court easy to find, easy to book and easy to see when a game is on.",
                2, at(1, 7, 3, 4), cls="start")
            + block(f'{lab("Personality", "mute")}<p class="d z2" style="margin-top:16px">The confident captain</p>'
                    f'<p class="z1" style="margin-top:12px">Organises the game, knows every court, keeps it fair and doesn\'t shout about it.</p>',
                    at(9, 12, 3, 4), "start rule"))
    cells = "".join(f'<div><p class="z1 w6">{a}</p><p class="z0 mute" style="margin-top:4px">{esc(b)}</p></div>' for a, b in attrs)
    body += block(f'{lab("What it feels like", "mute")}<div class="row5" style="margin-top:20px">{cells}</div>', at(1, 12, 6, 6), "end rule")
    K.DOC.add(body, "n", title="The brand in one page", key="brand")


def verbs_page():
    tiles = [("Find", ("applications", "phone_app.jpg"), "Every court near you on one map, with the live ones lit", "62% 40%", None),
             ("Book", ("photos", "phone_wall.jpg"), "A slot in two taps, at a price you see before you pay", "50% 30%", None),
             ("Play", ("photos", "hoop_shot.jpg"), "Turn up and play, from 5-a-side to a full tournament", "50% 40%", (0, 0, 1, .74)),
             ("Share", ("photos", "hoop_night.jpg"), "Post the score, then bring the whole team next time", "50% 40%", (0, 0, 1, .72))]
    body = ""
    for i, (verb, (folder, file), line, pos, crop) in enumerate(tiles):
        src = pic(folder, file, 1200, crop=crop, tag=file.rsplit(".", 1)[0] + ("_top" if crop else "_tall"))
        inner = (scrim("bottom", .92, 62)
                 + f'<div class="in"><div class="d z3">{verb}</div><p class="z1" style="margin-top:16px">{esc(line)}</p></div>')
        body += fig(src, at(1 + 3 * i, 3 + 3 * i, 1, 6), "4/5", pos, "r24", inner=inner, alt=verb)
    K.DOC.add(body, "k", title="Find, book, play, share", key="verbs")


# ================================================================================================ 01 logo
def live_pin_page():
    h = 820
    body = (title("The Live Pin", at(1, 5, 1, 1))
            + t("There's a game near you, and it's on now. One shape that works on a map, on a phone and on a wall.", 2, at(1, 4, 2, 4), cls="start")
            + fx(logo("mark", "colour-on-dark", h=h), round(h * F.logo_aspect("mark")) + 40, h + 20, at(5, 12, 1, 6))
            + t("The primary logo: Chalk pin, Signal dot, on Black", 0, at(1, 4, 6, 6), cls="end mute"))
    K.DOC.add(body, "k", title="The Live Pin", key="mark")


def anatomy_page():
    h = 640
    x0, y0, bw, bh = F.MARK[0]
    s = h / bh
    fw, fh = 1000, 860
    ox, oy = 230, (fh - h) / 2
    P = lambda gx, gy: (ox + (gx - x0) * s, oy + (gy - y0) * s)
    calls = [(1, P(9.0, 9.0), (90, P(0, 9.0)[1])), (2, P(15.0, 17.5), (90, P(0, 17.5)[1])),
             (3, P(44.75, 5.5), (ox + bw * s + 120, P(0, 5.5)[1])), (4, P(24, 46.5), (ox + bw * s + 120, P(0, 46.5)[1]))]
    lines, dots = "", ""
    for n, (px, py), (mx, my) in calls:
        lines += (f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{mx:.1f}" y2="{my:.1f}" stroke="{CHALK}" stroke-opacity=".55" stroke-width="2"/>'
                  f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{CHALK}"/>')
        dots += ab(f'<div class="ctr num z1 w6" style="width:56px;height:56px;border-radius:28px;background:{SIGNAL};color:{BLACK}">{n}</div>',
                   mx - 28, my - 28)
    inner = (ab(logo("mark", "colour-on-dark", h=h), ox, oy)
             + f'<svg class="ab" style="left:0;top:0" width="{fw}" height="{fh}">{lines}</svg>' + dots)
    parts = [("The head", "A stadium seen from above, four wide to three high. It makes this pin ARENA's and no one else's"),
             ("The pitch", "The field of play, cut into the head. It says this is a place to play"),
             ("The live dot", "Signal green, set into the right shoulder. Someone is playing there now"),
             ("The point", "It drops the pin on the map. The game is here, near you")]
    li = "".join(f'<li><span class="num w6 sig">{n}</span><div><p class="z1 w6">{a}</p><p class="z1 mute">{esc(b)}</p></div></li>'
                 for n, (a, b) in enumerate(parts, 1))
    body = (fx(inner, fw, fh, at(1, 7, 1, 6))
            + title("Anatomy", at(8, 12, 1, 1))
            + f'<ul class="ls parts" style="{at(8, 12, 2, 6)}">{li}</ul>')
    K.DOC.add(body, "n", title="Anatomy", key="anatomy")


def _guide_svg(step, size, ink=BLACK):
    st = f'stroke="{RED}" stroke-width="0.7" fill="none"'
    g = {
        1: f'<rect x="6" y="4" width="36" height="27" rx="13.5" {st}/>',
        2: f'<path d="M8.607 25.475L24 46.5L39.393 25.475" {st}/>',
        3: f'<rect x="12" y="10.5" width="24" height="14" rx="7" {st}/>',
        4: f'<rect x="16.5" y="15" width="15" height="5" rx="2.5" {st}/>',
        5: f'<circle cx="40.5" cy="5.5" r="4.25" {st}/><circle cx="40.5" cy="5.5" r="6.5" {st} stroke-dasharray="1 1"/>',
    }[step]
    body = "".join(f'<path fill="{ink}" d="{dd}"/>' for _, dd in F.MARK[1])
    return (f'<svg viewBox="0 0 48 48" width="{size}" height="{size}" style="display:block"><g opacity=".14">{body}</g>{g}</svg>')


def construction_page():
    raw = open(os.path.join(F.BUILD, "construction.svg")).read()
    raw = raw.replace('fill="#f6f4ef"', 'fill="none"', 1)
    src = K.A.text("logo/construction.svg", raw)
    steps = [("Stadium", "36 by 27 units with round ends. This is the head"),
             ("Flanks", "Straight lines from each end down to the tip"),
             ("Pitch", "24 by 14, cut out of the centre of the head"),
             ("Centre bar", "15 by 5, with 4.5 units of space all round"),
             ("Live dot", "8.5 across, set into a 2.25 unit cut")]
    li = "".join(f'<li><div class="gd">{_guide_svg(i, 104)}</div><div><p class="z1 w6">{a}</p><p class="z0 mute">{esc(b)}</p></div></li>'
                 for i, (a, b) in enumerate(steps, 1))
    body = (block(f'<img src="{src}" alt="Construction drawing of the pin on its 48-unit grid" style="width:100%;height:100%;object-fit:contain">',
                  at(1, 6, 1, 6), "fig r24", "--ar:1/1;background:#FFFFFF")
            + title("Construction", at(7, 12, 1, 1))
            + t("Five parts on a 48-unit grid. Use this drawing to check the files, never to redraw the pin.", 1, at(7, 12, 2, 2), cls="start")
            + f'<ul class="ls steps" style="{at(7, 12, 3, 6)}">{li}</ul>')
    K.DOC.add(body, "c", title="Construction", key="construction")


def proportions_page():
    s = 15
    fw, fh = 960, 880
    gx0, gy0 = 150, 70
    U = lambda v: v * s
    px = lambda gx: gx0 + U(gx)
    py = lambda gy: gy0 + U(gy)
    grid = "".join(f'<line x1="{px(i)}" y1="{py(0)}" x2="{px(i)}" y2="{py(48)}" stroke="{CHALK}" stroke-opacity="{.18 if i % 6 == 0 else .07}" stroke-width="1"/>'
                   f'<line x1="{px(0)}" y1="{py(i)}" x2="{px(48)}" y2="{py(i)}" stroke="{CHALK}" stroke-opacity="{.18 if i % 6 == 0 else .07}" stroke-width="1"/>'
                   for i in range(49))
    m = (f'<g transform="translate({gx0} {gy0}) scale({s})">'
         + "".join(f'<path fill="{c}" d="{dd}"/>' for c, dd in zip((CHALK, SIGNAL), [dd for _, dd in F.MARK[1]])) + "</g>")
    dim = f'stroke="{SIGNAL}" stroke-width="2"'
    tx = 'font-family="T" font-size="20" font-weight="600"'

    def hdim(x1, x2, y, text, above=True, tc=CHALK):
        ty = py(y) - 14 if above else py(y) + 30
        return (f'<line x1="{px(x1)}" y1="{py(y)}" x2="{px(x2)}" y2="{py(y)}" {dim}/>'
                f'<line x1="{px(x1)}" y1="{py(y) - 7}" x2="{px(x1)}" y2="{py(y) + 7}" {dim}/><line x1="{px(x2)}" y1="{py(y) - 7}" x2="{px(x2)}" y2="{py(y) + 7}" {dim}/>'
                f'<text x="{(px(x1) + px(x2)) / 2}" y="{ty}" fill="{tc}" {tx} text-anchor="middle">{text}</text>')

    def vdim(x, y1, y2, text, left=True):
        tx_ = px(x) - 14 if left else px(x) + 14
        return (f'<line x1="{px(x)}" y1="{py(y1)}" x2="{px(x)}" y2="{py(y2)}" {dim}/>'
                f'<line x1="{px(x) - 7}" y1="{py(y1)}" x2="{px(x) + 7}" y2="{py(y1)}" {dim}/><line x1="{px(x) - 7}" y1="{py(y2)}" x2="{px(x) + 7}" y2="{py(y2)}" {dim}/>'
                f'<text x="{tx_}" y="{(py(y1) + py(y2)) / 2 + 7}" fill="{CHALK}" {tx} text-anchor="{"end" if left else "start"}">{text}</text>')
    dims = (hdim(6, 42, -1.8, "36") + vdim(2.2, 4, 31, "27") + vdim(50.8, 4, 46.5, "42.5", left=False)
            + hdim(12, 36, 36, "24", above=False, tc=BLACK) + hdim(16.5, 31.5, 41, "15", above=False, tc=BLACK)
            + f'<line x1="{px(24)}" y1="{py(-0.5)}" x2="{px(24)}" y2="{py(48)}" stroke="{CHALK}" stroke-opacity=".5" stroke-dasharray="6 6"/>'
            + "".join(f'<line x1="{px(xx)}" y1="{py(y1)}" x2="{px(xx)}" y2="{py(y2)}" stroke="{CHALK}" stroke-opacity=".4" stroke-dasharray="4 4"/>'
                      for xx, y1, y2 in ((12, 24.5, 36), (36, 24.5, 36), (16.5, 20, 41), (31.5, 20, 41))))
    svg = f'<svg class="ab" style="left:0;top:0" width="{fw}" height="{fh}">{grid}{m}{dims}</svg>'
    nums = [("48", "units on the grid"), ("4:3", "the head, a stadium from above"), ("8.5", "units across the live dot"),
            ("2.17", "px for the walls when the mark is 16 px tall")]
    cells = "".join(f'<div><div class="d z4 num">{a}</div><p class="z1 mute" style="margin-top:16px">{esc(b)}</p></div>' for a, b in nums)
    body = (fx(svg, fw, fh, at(1, 7, 1, 6))
            + title("Proportions", at(8, 12, 1, 1))
            + block(cells, at(8, 12, 2, 5), "grid2 grid-n")
            + t("Scale the mark as one piece. These numbers are for checking the files, never for redrawing.", 0, at(8, 12, 6, 6), cls="end mute"))
    K.DOC.add(body, "k", title="Proportions", key="proportions")


def lockup_page():
    w = 1480
    h = w / F.logo_aspect("lockup")
    body = (title("Lockups", at(1, 6, 1, 1))
            + fx(logo("lockup", "colour-on-dark", w=w), w + 20, round(h) + 20, at(1, 12, 2, 5))
            + t("The horizontal lockup is the default. Use it wherever there's room beside the pin.", 2, at(1, 6, 6, 6), cls="end")
            + t("Headers, posters, the website, documents, the end of a film", 1, at(8, 12, 6, 6), cls="end mute"))
    K.DOC.add(body, "k", title="Lockups", key="lockups")


def lockup_family_page():
    items = [(NIGHT, CHALK, "#B7CCBF", logo("stacked", "colour-on-dark", h=300), "Stacked lockup",
              "Square and tall spaces: title cards, the end of a film, merchandise"),
             (GRAPH, CHALK, "#A3A8A5", logo("mark", "colour-on-dark", h=320), "Mark",
              "Small spaces, and places that already say ARENA: the app icon, the map, avatars"),
             (CHALK, BLACK, "#595D5A", logo("wordmark", "black", w=440), "Wordmark",
              "Only when the pin is already nearby, or in a line of text such as a legal footer")]
    cols = ""
    for bg, ink, mute, el, name, use in items:
        cols += (f'<div class="band" style="background:{bg};color:{ink}"><div class="ctr band-l">{el}</div>'
                 f'<div class="band-t"><p class="d z2">{name}</p><p class="z1" style="margin-top:12px;color:{mute}">{esc(use)}</p></div></div>')
    body = block(cols, at(0, 13, 0, 7), "bands bleed first last")
    K.DOC.add(body, "k", foot=False, title="Stacked lockup, mark and wordmark", key="family")


def lockup_geometry_page():
    vb = F.LOCKUP[0]
    cap = F.WORD_CAP
    wpx = 1340
    s = wpx / vb[2]
    fw, fh = 1728, 560
    ox, oy = 120, 70
    xs = lambda x: ox + (x - vb[0]) * s
    ys = lambda y: oy + (y - vb[1]) * s
    tx = 'font-family="T" font-size="20" font-weight="600"'
    gl = lambda y, lbl: (f'<line x1="{ox - 60}" y1="{ys(y):.1f}" x2="{ox + wpx + 60}" y2="{ys(y):.1f}" stroke="{PITCH}" stroke-width="1.5" stroke-dasharray="6 6"/>'
                         f'<text x="{ox + wpx + 84}" y="{ys(y) + 7:.1f}" fill="#595D5A" {tx}>{lbl}</text>')
    bx0, by0, bx1, by1 = F.bounds("lockup", "body")
    dx0, dy0, dx1, dy1 = F.bounds("lockup", "dot")
    wx0 = F.bounds("lockup", "word")[0]
    ann = gl(-cap, "Cap height, C") + gl(0, "Baseline") + gl(dy0, "Top of the mark") + gl(by1, "Tip of the pin")
    gapy = ys(-cap) - 26
    ln = f'stroke="{BLACK}" stroke-width="2"'
    ann += (f'<line x1="{xs(dx1):.1f}" y1="{gapy:.1f}" x2="{xs(wx0):.1f}" y2="{gapy:.1f}" {ln}/>'
            f'<line x1="{xs(dx1):.1f}" y1="{gapy - 8:.1f}" x2="{xs(dx1):.1f}" y2="{gapy + 8:.1f}" {ln}/>'
            f'<line x1="{xs(wx0):.1f}" y1="{gapy - 8:.1f}" x2="{xs(wx0):.1f}" y2="{gapy + 8:.1f}" {ln}/>')
    svg = (f'<svg class="ab" style="left:0;top:0" width="{fw}" height="{fh}">{ann}</svg>'
           + ab(logo("lockup", "colour-on-light", w=wpx), ox, oy))
    sb0, sb1 = F.bounds("stacked", "body"), F.bounds("stacked", "dot")
    word = F.bounds("lockup", "word")
    c = lambda v: f"{v / cap:.2f}".rstrip("0").rstrip(".") + " C"
    nums = [(c(word[2] - word[0]), "The wordmark's width"), (c(by1 - dy0), "The mark's height beside the wordmark"),
            (c(wx0 - dx1), "From the dot to the A"),
            (c(sb0[3] - sb1[1]), f"The mark's height in the stacked lockup, {c(-cap - sb0[3])} above the caps")]
    cells = "".join(f'<div><div class="d z3 num">{a}</div><p class="z1 mute" style="margin-top:12px">{esc(b)}</p></div>' for a, b in nums)
    body = (title("Lockup geometry", at(1, 8, 1, 1))
            + t("C is the height of the capitals. The parts are locked together in the files, so never re-space them by eye.", 1, at(8, 12, 1, 1), cls="start mute")
            + fx(svg, fw, fh, at(1, 12, 2, 5))
            + block(cells, at(1, 12, 6, 6), "row4 grid-n end"))
    K.DOC.add(body, "c", title="Lockup geometry", key="lockgeo")


def colour_versions_page():
    tiles = [(BLACK, logo("lockup", "colour-on-dark", w=400), "Colour on Black", "The primary logo", CHALK, "#A3A8A5"),
             (NIGHT, logo("lockup", "colour-on-dark", w=400), "Colour on Night", "The second dark ground", CHALK, "#B7CCBF"),
             (SIGNAL, logo("lockup", fills=(BLACK, SIGNAL, BLACK), w=400, ring=BLACK), "Black on Signal",
              "The dot keeps a Black ring", BLACK, NIGHT),
             (CHALK, logo("lockup", "colour-on-light", w=400), "Colour on Chalk", "The light variant", BLACK, "#595D5A"),
             (GRAPH, logo("lockup", "chalk", w=400), "Chalk, one colour", "When colour isn't possible", CHALK, "#A3A8A5"),
             (MINT, logo("lockup", "black", w=400), "Black, one colour", "Print in one ink, light grounds", BLACK, "#4F5752")]
    cells = "".join(f'<div class="mt" style="background:{bg};color:{ink}"><div class="ctr mt-l">{el}</div>'
                    f'<div class="mt-t"><p class="z1 w6">{a}</p><p class="z0" style="color:{mu}">{b}</p></div></div>'
                    for bg, el, a, b, ink, mu in tiles)
    body = (title("Colour versions", at(1, 8, 1, 1))
            + t("Chalk with the Signal dot on Black is the primary logo. Use it wherever you can.", 1, at(8, 12, 1, 1), cls="start mute")
            + block(cells, at(0, 13, 2, 7), "mos bleed last"))
    K.DOC.add(body, "k", foot=False, title="Colour versions", key="versions")


def on_photo_page():
    src = pic("scenes", "court_empty.jpg", 2000, tag="court_empty")
    body = (fig(src, at(0, 13, 0, 7), "4/5", "50% 30%", "bg bleed first last",
                inner=scrim("bottom", .88, 55))
            + block(logo("lockup", "colour-on-dark", w=520), at(1, 6, 1, 1), "start onp-logo")
            + block(f'<h2 class="d z3">On photography</h2><p class="z2" style="margin-top:24px">Put the logo on a calm, dark part of the picture, '
                    f'like the trees above this court.</p>', at(1, 6, 5, 6), "end"))
    K.DOC.add(body, "k", foot=False, title="On photography", key="onphoto", kind="ov")


def scrim_page():
    src = pic("photos", "ball_head.jpg", 1600, tag="ball_head_scrim")
    ramp = (f'<div style="position:relative;width:560px;height:300px;border-radius:16px;overflow:hidden;background:{STONE}">'
            f'<div style="position:absolute;left:0;right:0;bottom:0;height:55%;background:linear-gradient(180deg,rgba(10,11,10,0) 0%,rgba(10,11,10,.72) 72%,rgba(10,11,10,.72) 100%)"></div>'
            f'<div style="position:absolute;left:0;right:0;top:45%;border-top:2px dashed {CHALK}"></div>'
            f'<p class="z0 w6" style="position:absolute;left:20px;top:calc(45% + 10px);color:{CHALK}">Clear</p>'
            f'<p class="z0 w6" style="position:absolute;left:20px;bottom:16px;color:{CHALK}">72% Black</p></div>')
    body = (fig(src, at(0, 7, 0, 7), "4/5", "50% 0%", "bleed first",
                inner=scrim("bottom", .72, 55) + f'<div class="in" style="bottom:120px;left:96px">{logo("lockup", "colour-on-dark", w=480)}</div>')
            + title("On a busy<br>picture", at(8, 12, 1, 2), z=3)
            + t("When the picture is bright or busy, lay a Black scrim under the logo. Chalk stays easy to read.", 1, at(8, 12, 2, 3), cls="end")
            + fx(ramp, 560, 300, at(8, 12, 4, 5))
            + t("The scrim runs from clear to 72% Black over the lower 55% of the picture. Mirror it when the logo sits at the top.", 0,
                at(8, 12, 6, 6), cls="end mute"))
    K.DOC.add(body, "k", title="On a busy picture", key="scrim")


def _zone(kind, w=None, h=None, ground=CHALK, zone=MINT, ink="colour-on-light"):
    vb = F.LOGOS[kind][0]
    k = 1.0 if kind == "mark" else (F.bounds(kind, "body")[2] - F.bounds(kind, "body")[0]) / 36
    Xu = 13 * k
    s = (h / vb[3]) if h else (w / vb[2])
    lw, lh = vb[2] * s, vb[3] * s
    xp = Xu * s
    fw, fh = lw + 2 * xp + 8, lh + 2 * xp + 8
    ox, oy = xp + 4, xp + 4
    sw = max(1.5, xp / 40)
    out = (ab("", ox - xp, oy - xp, lw + 2 * xp, lh + 2 * xp, f"background:{zone};outline:2px dashed {PITCH};outline-offset:-2px")
           + ab("", ox, oy, lw, lh, f"background:{ground}"))
    unit = lambda x, y: ab(f'<svg width="{xp:.1f}" height="{xp:.1f}" viewBox="0 0 13 13" style="display:block">'
                           f'<circle cx="6.5" cy="6.5" r="4.25" fill="{PITCH}"/>'
                           f'<circle cx="6.5" cy="6.5" r="6" fill="none" stroke="{PITCH}" stroke-width="{13 * sw / xp:.2f}" stroke-dasharray="1 1"/></svg>', x, y)
    out += unit(ox - xp, oy + lh / 2 - xp / 2) + unit(ox + lw, oy + lh / 2 - xp / 2) + unit(ox + lw / 2 - xp / 2, oy - xp) + unit(ox + lw / 2 - xp / 2, oy + lh)
    out += ab(logo(kind, ink, w=lw), ox, oy)
    return out, round(fw), round(fh)


def clear_space_page():
    big, bw_, bh_ = _zone("lockup", w=900)
    small, sw_, sh_ = _zone("mark", h=250)
    body = (title("Clear space", at(1, 8, 1, 1))
            + t("X is the live dot with its ring. Keep X clear on every side, at every size. Nothing enters the mint zone.", 1, at(8, 12, 1, 1), cls="start mute")
            + fx(big, bw_, bh_, at(1, 8, 2, 6))
            + fx(small, sw_, sh_, at(9, 12, 2, 4))
            + block(f'<p class="z1 w6">Lockups</p><p class="z1 mute">X is half the height of the capitals</p>'
                    f'<p class="z1 w6" style="margin-top:24px">Mark</p><p class="z1 mute">X is 0.29 of the mark\'s height</p>', at(9, 12, 5, 6), "end"))
    K.DOC.add(body, "c", title="Clear space", key="clearspace")


def min_sizes_page():
    items = [("mark", "Mark", 16, None, "16", "6 mm", "Smaller than 24 px, use the app icon instead"),
             ("lockup", "Horizontal lockup", None, 96, "96", "25 mm", "The pitch still reads at this size"),
             ("stacked", "Stacked lockup", None, 64, "64", "18 mm", "Any smaller, switch to the horizontal lockup"),
             ("wordmark", "Wordmark", None, 64, "64", "18 mm", "The capitals are 9 px tall here")]
    body = (title("Minimum sizes", at(1, 8, 1, 1))
            + t("Below these sizes the pitch and the dot start to close up. Pixels on screen, millimetres in print.", 1, at(8, 12, 1, 1), cls="start mute"))
    for i, (kind, name, h, w, px_, mm, note) in enumerate(items):
        way = "chalk" if kind == "wordmark" else "colour-on-dark"
        el = logo(kind, way, w=w, h=h)
        inner = (f'<div class="d z4 num">{px_}<span class="z2" style="margin-left:12px">px</span></div>'
                 f'<p class="z1 w6" style="margin-top:20px">{mm} in print</p>'
                 f'<div class="ctr ms-well"><p class="z0 mute ms-l">Actual size</p>{el}</div>'
                 f'<p class="z1 w6">{name}</p><p class="z0 mute" style="margin-top:4px">{esc(note)}</p>')
        body += block(inner, at(1 + 3 * i, 3 + 3 * i, 2, 6), "rule ms")
    K.DOC.add(body, "k", title="Minimum sizes", key="minsize")


# ------------------------------------------------------------------------------------------------ misuse
def _misuse(kind, h=200):
    if kind == "stretch":
        return f'<div style="transform:scaleX(1.6)">{logo("mark", "colour-on-dark", h=h)}</div>'
    if kind == "rotate":
        return f'<div style="transform:rotate(-24deg)">{logo("mark", "colour-on-dark", h=h)}</div>'
    if kind == "dot":
        return logo("mark", fills=(CHALK, "#3D7BFF", CHALK), h=h)
    if kind == "move":
        x0, y0, bw, bh = F.MARK[0]
        s = h / bh
        return (f'<div style="position:relative">{logo("mark", "colour-on-dark", h=h, nodot=True)}'
                f'<div style="position:absolute;left:{(24 - 4.25 - x0) * s:.1f}px;top:{(-7 - y0) * s:.1f}px;width:{8.5 * s:.1f}px;height:{8.5 * s:.1f}px;'
                f'border-radius:50%;background:{SIGNAL}"></div></div>')
    if kind == "redraw":
        src = open(os.path.join(F.BR, "04_Directions", "R2", "D4_LivePin", "pin_A_round_colour.svg")).read()
        src = src.replace(f'fill="{NIGHT}"', f'fill="{CHALK}"')
        vb = re.search(r'viewBox="([^"]+)"', src).group(1)
        inner = src[src.index(">") + 1:src.rindex("</svg>")]
        return f'<svg viewBox="{vb}" height="{h * 48 / 45.25:.0f}" width="{h * 48 / 45.25:.0f}" style="display:block">{inner}</svg>'
    if kind == "outline":
        vb = F.MARK[0]
        ps = "".join(f'<path fill="none" stroke="{CHALK}" stroke-width="0.6" d="{dd}"/>' for _, dd in F.MARK[1])
        return f'<svg viewBox="{" ".join(map(str, vb))}" height="{h}" width="{h * vb[2] / vb[3]:.1f}" style="display:block">{ps}</svg>'
    if kind == "shadow":
        return f'<div style="filter:drop-shadow(0 0 22px rgba(34,226,122,.9)) drop-shadow(12px 18px 8px rgba(0,0,0,.9))">{logo("mark", "colour-on-dark", h=h)}</div>'
    if kind == "gradient":
        vb = F.MARK[0]
        return (f'<svg viewBox="{" ".join(map(str, vb))}" height="{h}" width="{h * vb[2] / vb[3]:.1f}" style="display:block">'
                f'<defs><linearGradient id="gm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{SIGNAL}"/><stop offset="1" stop-color="#2F6BFF"/></linearGradient></defs>'
                f'<path fill="url(#gm)" d="{F.MARK[1][0][1]}"/><path fill="{SIGNAL}" d="{F.MARK[1][1][1]}"/></svg>')
    if kind == "font":
        return (f'<div style="display:flex;align-items:center;gap:20px">{logo("mark", "colour-on-dark", h=h * .5)}'
                f'<span style="font-family:Georgia,serif;font-style:italic;font-weight:400;font-size:{h * .45:.0f}px;color:{CHALK}">Arena</span></div>')
    if kind == "status":
        return logo("mark", fills=("#E5484D", SIGNAL, CHALK), h=h)
    if kind == "contrast":
        return logo("mark", fills=("#1A1D1B", "#1A1D1B", "#1A1D1B"), h=h)
    return ""


MISUSE = [
    ("stretch", "Don't stretch it", "Scale it as one piece. The head is always four to three"),
    ("rotate", "Don't rotate it", "The point faces straight down, like a pin on a map"),
    ("dot", "Don't recolour the dot", "The dot is always Signal green. Any other colour means something else"),
    ("move", "Don't move the dot", "It sits in its cut on the right shoulder and nowhere else"),
    ("redraw", "Don't redraw or round the pin", "A round head is any map pin. Use the files, never a copy"),
    ("outline", "Don't outline it", "The pin is solid. An outline loses the pitch at small sizes"),
    ("shadow", "Don't add shadows or glows", "Flat colour only, on screen and in print"),
    ("gradient", "Don't fill it with a gradient", "One flat colour for the body, Signal for the dot"),
    ("photo", "Don't drop it on a busy photo", "Find a calm area or add the Black scrim"),
    ("font", "Don't type the name", "The wordmark is drawn. Use the lockup file, never live text"),
    ("status", "Don't put status colours on the pin", "Status colours live on badges. The pin never turns red or amber"),
    ("contrast", "Don't lose it in the ground", "A dark pin on Black disappears. Stick to the approved pairs"),
]


def misuse_pages():
    busy = pic("photos", "ball_head.jpg", 900, crop=(0, 0.3, 1, 0.62), tag="ball_head_busy")
    for pi in range(2):
        body = (title("Misuse", at(1, 3, 1, 1))
                + t("Every example here is wrong on purpose. Use the files as they are." if pi == 0 else
                    "If you're ever unsure, use the primary logo on Black. It's always right.", 1, at(1, 3, 2, 3), cls="start mute")
                + block(red_mark(96), at(1, 3, 6, 6), "end hide-n"))
        for i, (kind, name, why) in enumerate(MISUSE[pi * 6:(pi + 1) * 6]):
            r, c = divmod(i, 3)
            if kind == "photo":
                well = (f'<div class="mw">{img(busy, "50% 50%")}<div class="ctr" style="position:absolute;inset:0">'
                        f'{logo("lockup", "colour-on-dark", w=300)}</div>')
            else:
                well = f'<div class="mw ctr">{_misuse(kind, 180)}'
            well += f'<div class="mk">{red_mark(48)}</div></div>'
            body += block(well + tilecap(name, why), at(4 + 3 * c, 6 + 3 * c, 1 + 3 * r, 3 + 3 * r), "mis")
        K.DOC.add(body, "c", title="Misuse" if pi == 0 else "Misuse, continued", key=f"misuse{pi + 1}")


# ================================================================================================ 02 colour and type
def signal_page():
    r, g, b = F.hex_rgb(SIGNAL)
    c, m, y, k = F.cmyk(SIGNAL)
    specs = [("HEX", SIGNAL.upper()), ("RGB", f"{r} {g} {b}"), ("CMYK", f"{c} {m} {y} {k}")]
    cells = "".join(f'<div><p class="z0 w6" style="color:{NIGHT}">{a}</p><p class="z3 w6 num" style="margin-top:8px">{v}</p></div>' for a, v in specs)
    body = (d("Signal", 6, at(1, 12, 1, 2), cls="start")
            + t("ARENA's main green. It lights the live dot, the main buttons and the biggest moments in the brand.", 2, at(1, 6, 3, 4), cls="start")
            + block(cells, at(1, 9, 6, 6), "row3 grid-n end")
            + fx(logo("mark", fills=(BLACK, SIGNAL, BLACK), h=520, ring=BLACK), 470, 540, at(9, 12, 2, 6)))
    K.DOC.add(body, "s", title="Signal", key="signal")


PALETTE = [  # name, hex, role, ink, mute
    ("Signal", SIGNAL, "The main green. The live dot, key buttons, highlights and big colour fields", BLACK, NIGHT),
    ("Black", BLACK, "The base. Most screens, posters and films start here", CHALK, "#A3A8A5"),
    ("Night", NIGHT, "The second ground. Cards, panels, maps and the app icon", CHALK, "#B7CCBF"),
    ("Pitch", PITCH, "A small supporting green for pills, icon tiles and charts", BLACK, "#0A2A1C"),
    ("Chalk", CHALK, "Type and the logo on dark grounds, and the light variant's ground", BLACK, "#595D5A"),
    ("Mint", MINT, "Quiet panels and tints in the light variant", BLACK, "#4F5752"),
    ("Stone", STONE, "Secondary text on Black, and dividers", BLACK, "#1F2321"),
]


def palette_page():
    cols = ""
    for i, (name, hx, role, ink, mu) in enumerate(PALETTE):
        r, g, b = F.hex_rgb(hx)
        c, m, y, k = F.cmyk(hx)
        head = (f'<h2 class="d z3">Palette</h2><p class="z1 w6" style="margin-top:40px">{name}</p>' if i == 0
                else f'<p class="z1 w6">{name}</p>')
        spec = (f'<p class="z0" style="color:{mu}">{esc(role)}</p>'
                f'<p class="z0 w6 num" style="margin-top:20px">{hx.upper()}</p><p class="z0 num">RGB {r} {g} {b}</p><p class="z0 num">CMYK {c} {m} {y} {k}</p>')
        cols += f'<div class="pc{" pc1" if i == 0 else ""}" style="background:{hx};color:{ink}"><div>{head}</div><div>{spec}</div></div>'
    body = block(cols, at(0, 13, 0, 7), "pal bleed first last")
    K.DOC.add(body, "k", foot=False, title="Palette", key="palette")


def verdict(r):
    if r >= 7:
        return "Easy to read at any size"
    if r >= 4.5:
        return "Fine for text at any size"
    if r >= 3:
        return "Large text only, 24 px and up"
    return "Never for text"


def dark_first_page():
    ratio = [("Black", BLACK, 40, CHALK), ("Night", NIGHT, 22, CHALK), ("Signal", SIGNAL, 18, BLACK), ("Chalk", CHALK, 10, BLACK),
             ("Pitch", PITCH, 4, BLACK), ("Mint", MINT, 4, BLACK), ("Stone", STONE, 2, BLACK)]
    segs = "".join(f'<div style="flex:{p} 1 0;background:{c};color:{ink}">'
                   + (f'<span class="z0 w6 num">{n} {p}%</span>' if p >= 10 else "") + "</div>" for n, c, p, ink in ratio)
    legend = "".join(f'<span><i style="background:{c}"></i>{n} {p}%</span>' for n, c, p, _ in ratio if p < 10)
    pairs = [("Chalk on Black", CHALK, BLACK, "Headlines, body text, the logo"),
             ("Chalk on Night", CHALK, NIGHT, "Cards, panels, the app icon"),
             ("Black on Signal", BLACK, SIGNAL, "Buttons, badges, colour fields"),
             ("Signal on Black", SIGNAL, BLACK, "Live labels and big numbers"),
             ("Black on Chalk", BLACK, CHALK, "The light variant"),
             ("Stone on Black", STONE, BLACK, "Secondary text and captions"),
             ("Black on Pitch", BLACK, PITCH, "Available and booked pills"),
             ("Signal on Chalk", SIGNAL, CHALK, "The dot only, never text")]
    tiles = ""
    for i, (name, ink, bg, use) in enumerate(pairs):
        rr = T.contrast(ink, bg)
        edge = "box-shadow:inset 0 0 0 2px #2A2E2C;" if bg == BLACK else ""
        tiles += (f'<div><div class="cp" style="background:{bg};color:{ink};{edge}"><p class="z2 w6">Kick-off 7 pm</p></div>'
                  f'<p class="z0 w6" style="margin-top:12px">{name}</p><p class="z0 mute">{verdict(rr)}. {esc(use)}</p></div>')
    body = (title("Dark first", at(1, 6, 1, 1))
            + t("Black and Night carry most of every screen, poster and film. Signal brings it to life.", 1, at(7, 12, 1, 1), cls="start mute")
            + block(segs, at(1, 12, 2, 2), "ratio")
            + block(f'<div class="legend z0">{legend}<span class="mute">A typical screen, poster or film frame</span></div>', at(1, 12, 3, 3), "start")
            + block(tiles, at(1, 12, 4, 6), "row4x2 grid-n end"))
    K.DOC.add(body, "k", title="Dark first", key="darkfirst")


def display_type_page():
    body = (block('<div class="d giant-a">A</div>', at(1, 6, 1, 6), "end hide-n")
            + title("Sora<br>ExtraBold", at(7, 12, 1, 2), z=3)
            + t("Weight 800, always in capitals. Round, open and sure of itself, like the numbers on a scoreboard.", 1, at(7, 12, 2, 3), cls="end")
            + d("ABCDEFGHIJKLM<br>NOPQRSTUVWXYZ<br>0123456789", 3, at(7, 12, 4, 5), cls="mute alpha")
            + block(f'<div class="d z3 num sig">₦3,000 &nbsp; 7 PM &nbsp; 1.2 KM</div>', at(7, 12, 5, 5), "end")
            + t("Headlines, scores, prices and film titles. Never body text, and never under 20 px.", 0, at(7, 12, 6, 6), cls="end mute"))
    K.DOC.add(body, "k", title="Display type", key="display")


def display_use_page():
    body = (d("There's a<br>game on<br><span class=\"sig\">near you</span>", 6, at(1, 12, 1, 5), cls="start")
            + block('<p class="z1 w6">Display type in use</p>'
                    '<p class="z1 mute">Three to six words in capitals, on two or three lines, set close.</p>',
                    at(1, 6, 6, 6), "end"))
    K.DOC.add(body, "n", title="Display type in use", key="displayuse")


def text_type_page():
    wts = "".join(f'<div><p class="z3{" d" if w == 800 else ""}" style="font-weight:{w};letter-spacing:-.01em">Book a court</p>'
                  f'<p class="z0 mute" style="margin-top:6px">{n}, {w}. {u}</p></div>'
                  for n, w, u in (("Regular", 400, "Everything you read"), ("SemiBold", 600, "Names, labels and emphasis"),
                                  ("ExtraBold", 800, "Display, always in capitals")))
    body = (block('<div class="giant-aa">Aa</div>', at(1, 6, 1, 6), "end hide-n")
            + title("Sora", at(7, 12, 1, 1))
            + t("ARENA's one typeface. The same family sets a caption, a long paragraph and a poster headline.", 1, at(7, 12, 2, 2), cls="start")
            + block(wts, at(7, 12, 3, 5), "wts")
            + t("Sentence case everywhere. Tabular figures for prices, times and scores. Money as ₦3,000 and time as 7 pm.", 0,
                at(7, 12, 6, 6), cls="end mute"))
    K.DOC.add(body, "c", title="Text type", key="text")


def type_scale_page():
    rows = [(6, "264", "Covers", "d", "Play"), (5, "200", "Openers", "d", "Play"), (4, "112", "Big lines", "d", "Play tonight"),
            (3, "60", "Titles", "d", "Book your slot"), (2, "32", "Leads", "t", "Two slots left at 7 pm, ₦3,000 each"),
            (1, "24", "Body", "t", "8 people are playing right now, 1.2 km away"), (0, "18", "Captions", "t", "Basketball, floodlit, open till 11 pm")]
    li = "".join(f'<li><div><p class="z1"><span class="w6 num">{n}</span> <span class="mute">{u}</span></p></div>'
                 f'<div class="{"d " if k == "d" else ""}z{z} smp">{esc(s)}</div></li>' for z, n, u, k, s in rows)
    body = (title("Type scale", at(1, 3, 1, 1))
            + t("Seven sizes, from a caption to a cover, all in Sora. This book is set on the same scale.", 1, at(1, 3, 2, 3), cls="start mute")
            + f'<ul class="ls scale" style="{at(4, 12, 1, 6)}">{li}</ul>')
    K.DOC.add(body, "k", title="Type scale", key="scale")


# ================================================================================================ order
CSS = f"""
.pg a {{ color: inherit; text-decoration: none; }}
.toc-a {{ display: block; }}
.toc-a:hover .d.z2 {{ color: {SIGNAL}; }}
.rule {{ border-top: 2px solid var(--line); padding-top: 24px; }}
.in {{ position: absolute; left: 40px; right: 40px; bottom: 40px; z-index: 1; }}
.row5 {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 32px; }}
.row4 {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 32px; }}
.row3 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 32px; }}
.grid2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 56px 32px; align-content: start; }}
.row4x2 {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 32px; align-content: end; }}
ul.ls {{ list-style: none; }}
.parts {{ display: flex; flex-direction: column; justify-content: space-between; }}
.parts li {{ display: grid; grid-template-columns: 56px 1fr; gap: 8px; }}
.parts li > span {{ font-size: 24px; line-height: 1.45; }}
.steps {{ display: flex; flex-direction: column; justify-content: space-between; }}
.steps li {{ display: grid; grid-template-columns: 104px 1fr; gap: 32px; align-items: center; }}
.gd {{ width: 104px; height: 104px; border-radius: 16px; background: #FFFFFF; }}
.bands {{ display: flex; }}
.band {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; padding: 96px 64px 72px; }}
.band-l {{ flex: 1; }}
.band-t {{ min-height: 150px; }}
.mos {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); grid-template-rows: repeat(2, minmax(0, 1fr)); }}
.mt {{ position: relative; display: flex; flex-direction: column; padding: 32px 40px 32px; min-width: 0; }}
.mt-l {{ flex: 1; }}
.ms {{ display: flex; flex-direction: column; }}
.ms-well {{ position: relative; flex: 1; margin: 32px 0; border-radius: 16px; background: var(--panel); min-height: 160px; }}
.ms-l {{ position: absolute; left: 20px; top: 16px; }}
.mis {{ display: flex; flex-direction: column; }}
.mw {{ position: relative; flex: 1; border-radius: 16px; background: {BLACK}; overflow: hidden; min-height: 200px; }}
.mw > img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.mk {{ position: absolute; left: 16px; top: 16px; }}
.tc {{ padding-top: 16px; min-height: 104px; }}
.pal {{ display: flex; }}
.pc {{ flex: 233 1 0; min-width: 0; display: flex; flex-direction: column; justify-content: space-between; padding: 96px 32px 64px; }}
.pc1 {{ flex: 520 1 0; padding-left: 96px; padding-right: 48px; }}
.ratio {{ display: flex; border-radius: 24px; overflow: hidden; box-shadow: inset 0 0 0 2px #2A2E2C; }}
.ratio > div {{ display: flex; align-items: flex-end; padding: 0 0 20px 20px; min-width: 0; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 12px 32px; align-items: center; color: var(--fg); }}
.legend span {{ display: inline-flex; align-items: center; gap: 10px; }}
.legend i {{ width: 20px; height: 20px; border-radius: 6px; display: inline-block; box-shadow: inset 0 0 0 1px rgba(243,241,234,.25); }}
.cp {{ height: 120px; border-radius: 16px; display: flex; align-items: center; padding: 0 28px; }}
.giant-a {{ font-size: 960px; line-height: .74; margin-left: -40px; margin-bottom: -8px; }}
.giant-aa {{ font-size: 600px; font-weight: 600; line-height: .8; letter-spacing: -.04em; margin-left: -30px; }}
.alpha {{ line-height: 1.12; letter-spacing: .01em; }}
.wts {{ display: flex; flex-direction: column; gap: 28px; justify-content: center; }}
.scale {{ display: flex; flex-direction: column; justify-content: space-between; }}
.scale li {{ display: grid; grid-template-columns: 190px 1fr; gap: 32px; align-items: baseline; }}
.smp {{ white-space: nowrap; overflow: hidden; }}
.opn .d {{ white-space: nowrap; }}
.opl {{ margin-top: 40px; max-width: 900px; }}
.cov-by {{ display: flex; flex-direction: column; gap: 20px; }}
"""

NARROW = """
@media screen and (max-width: 999px) {
  .pg .row5, .pg .row4, .pg .row4x2 { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px 16px; }
  .pg .row3, .pg .grid2 { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px 16px; }
  .pg .bands, .pg .pal { flex-direction: column; }
  .pg .band { padding: 32px 20px; min-height: 340px; }
  .pg .pc, .pg .pc1 { padding: 20px; min-height: 150px; gap: 16px; }
  .pg .mos { grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: none; }
  .pg .mt { min-height: 200px; padding: 16px; }
  .pg .mt svg { max-width: 100%; height: auto; }
  .pg.cover > div:first-child svg { width: min(430px, 100%); height: auto; }
  .pg .in { left: 16px; right: 16px; bottom: 16px; }
  .pg .parts li { grid-template-columns: 32px 1fr; }
  .pg .parts li > span { font-size: 17px; }
  .pg .parts, .pg .steps, .pg .scale { gap: 20px; }
  .pg .steps li { grid-template-columns: 64px 1fr; gap: 16px; }
  .pg .gd, .pg .gd svg { width: 64px; height: 64px; }
  .pg .ratio { height: 88px; border-radius: 12px; }
  .pg .ratio > div { padding: 0 0 8px 8px; }
  .pg .cp { height: 72px; padding: 0 16px; }
  .pg .scale li { grid-template-columns: 72px minmax(0, 1fr); gap: 12px; }
  .pg .ms-well { min-height: 96px; margin: 16px 0; }
  .pg .ms-well svg { max-width: 90%; height: auto; }
  .pg .mw { min-height: 160px; }
  .pg .mw svg { max-width: 70%; height: auto; max-height: 120px; }
  .pg .mw > div:not(.mk) svg { max-height: 110px; }
  .pg .rule { padding-top: 16px; }
  .pg .opn .d { white-space: normal; }
}
"""


def build(doc):
    import final_pages2 as Q
    cover()
    contents()
    intro()
    brand_page()
    verbs_page()

    c_above = pic("scenes", "courts_above.jpg", 2000, tag="courts_above")
    opener("01", "Logo", "The Live Pin, how it's built and how to use it", "s1", c_above, "50% 50%", side="left", strength=.9, reach=75)
    live_pin_page()
    anatomy_page()
    construction_page()
    proportions_page()
    lockup_page()
    lockup_family_page()
    lockup_geometry_page()
    colour_versions_page()
    on_photo_page()
    scrim_page()
    clear_space_page()
    min_sizes_page()
    misuse_pages()

    fog = pic("scenes", "court_fog.jpg", 2000, tag="court_fog")
    opener("02", "Colour|and type", "Signal green on a dark base, and one typeface", "s2", fog, "50% 60%", side="bottom", strength=.8, reach=70)
    signal_page()
    palette_page()
    dark_first_page()
    display_type_page()
    display_use_page()
    text_type_page()
    type_scale_page()

    Q.build_rest(doc)
    return toc_groups()


def toc_groups():
    """Sidebar contents for the web version: (number, part, [(page title, key)])."""
    return [
        ("", "Start", [("Contents", "contents"), ("The brand in one page", "brand"), ("Find, book, play, share", "verbs")]),
        ("01", "Logo", [("The Live Pin", "mark"), ("Anatomy", "anatomy"), ("Construction", "construction"), ("Proportions", "proportions"),
                        ("Lockups", "lockups"), ("Lockup geometry", "lockgeo"), ("Colour versions", "versions"), ("On photography", "onphoto"),
                        ("Clear space", "clearspace"), ("Minimum sizes", "minsize"), ("Misuse", "misuse1")]),
        ("02", "Colour and type", [("Signal", "signal"), ("Palette", "palette"), ("Dark first", "darkfirst"), ("Display type", "display"),
                                   ("Text type", "text"), ("Type scale", "scale")]),
        ("03", "System", [("Status", "status"), ("Status on the mark", "statusmark"), ("Pins by sport", "pins"), ("App icon", "appicon"),
                          ("App icon in use", "appdevices"), ("Icon rules", "iconrules"), ("Icon set", "iconset")]),
        ("04", "In use", [("In the product", "product"), ("Notifications", "notify"), ("Photography", "photo"), ("Image containers", "containers"),
                          ("Poster system", "postersys"), ("Poster gallery", "gallery"), ("On the street", "street"), ("Applications", "apps")]),
        ("05", "Motion and voice", [("Motion", "motion"), ("Explainer series", "explainers"), ("Launch film", "launch"),
                                    ("Video gallery", "#videos"), ("Voice and tone", "voice"), ("Words we use", "words"), ("Headlines", "copy")]),
        ("06", "Files", [("Files", "files"), ("Photo credits", "credits"), ("Fonts and next steps", "fonts")]),
    ]
