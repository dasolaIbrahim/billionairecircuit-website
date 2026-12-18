"""ARENA Logo Book R2, assembled through the same pipeline as round 1:
make-logo's logo_book.py pages for every lead option (in use, construction, colour, sizes, side by side), the R2
sketch sheets, and the R2 content pages (summary grid, what changed, colour, status, explanation-first openers,
options, A-system, notifications, icons, vote), all in the round-1 document's visual system, with a footer overlay.

    python3 r2_builds.py && <make-logo logo_book.py on R2 builds into 05_Logo_Book/book_r2> && python3 r2_doc.py
"""
import base64
import json
import os
import re
import shutil
import subprocess
import sys

from pypdf import PdfReader, PdfWriter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r2_book as RB  # noqa: E402
import r2_tokens as T  # noqa: E402

BR = os.path.abspath(os.path.join(HERE, ".."))
BOOK = os.path.join(BR, "05_Logo_Book", "book_r2")
OUT = os.path.join(BR, "05_Logo_Book", "r2_src")
FINAL = os.path.join(BR, "05_Logo_Book", "ARENA_Logo_Book_R2.pdf")
ML = os.path.join(BR, "..", ".claude", "skills", "make-logo", "scripts")
os.makedirs(OUT, exist_ok=True)
UNB = os.path.expanduser("~/.cache/make-logo/fonts/archivo/Archivo[wdth,wght].ttf")  # display face: Archivo Expanded (wdth 125, SIL OFL), the wordmark face
shutil.copy(os.path.join(BOOK, "fonts", "book.ttf"), os.path.join(OUT, "book.ttf"))
shutil.copy(UNB, os.path.join(OUT, "display.ttf"))

DARK, GREEN, INK, PAPER, MUTED = "#0C0D0D", T.LIVE, "#141515", "#F3F1EC", "#6C6A64"  # MUTED: 4.8:1 on paper, 5.4:1 on white


def logo(colour, h):
    s = open(os.path.join(BR, "00_Process", "assets", "prodoktiv-logo-white.svg")).read().replace('fill="white"', f'fill="{colour}"')
    return f'<img src="data:image/svg+xml;base64,{base64.b64encode(s.encode()).decode()}" style="height:{h}px;display:block">'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def img(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


# one type ramp for the whole deck (px at 1600 x 900): 14 label, 17 body, 20 lede, 24 headline, 40 title, 56 opener name,
# display above that. Titles and display type: Archivo Expanded 800 in capitals. Text: Inter Tight. Grid: 80 margins, 24 gutter,
# titles at 64, content 192 to 800, footer 40 from the bottom.
MX, MT, TOP, BOT = RB.ML, RB.MT, RB.TOP, RB.BOT
CSS = f"""
@font-face {{ font-family: "Book"; src: url("book.ttf"); font-weight: 100 900; }}
@font-face {{ font-family: "Display"; src: url("display.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
@font-face {{ font-family: "D"; src: url("display.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
@font-face {{ font-family: "T"; src: url("book.ttf"); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
@page {{ size: 1600px 900px; margin: 0; }}
body {{ font-family: "Book"; color: {INK}; -webkit-font-smoothing: antialiased; font-size: 17px; line-height: 1.5; }}
.pg {{ width: 1600px; height: 900px; position: relative; overflow: hidden; break-after: page; background: {PAPER}; }}
.dark, .dk {{ background: {DARK}; color: #E9E9E4; }}
.kicker {{ font-size: 14px; color: #A3A8A5; }}
p {{ font-size: 17px; line-height: 1.5; }}
.a {{ position: absolute; }}
.panel {{ position: absolute; border-radius: 24px; overflow: hidden; background: #FFFFFF; }}
.tile {{ border-radius: 16px; overflow: hidden; background: #FFFFFF; position: relative; }}
.lede {{ font-size: 20px; line-height: 1.45; color: {MUTED}; }}
.small {{ font-size: 14px; line-height: 1.45; color: {MUTED}; }}
.dk .small {{ color: #A3A8A5; }}
.center {{ display: flex; align-items: center; justify-content: center; }}
ul.clean {{ list-style: none; }}
ul.clean li {{ padding: 12px 0; border-top: 1px solid #DEDAD2; font-size: 17px; line-height: 1.45; }}
.dk ul.clean li {{ border-color: #2A2E2C; }}
/* display face = the wordmark face: Archivo Expanded 800, capitals, tracking held at -0.005em (large sizes only) */
.mega, .h, h1, h2, .disp, .id {{ font-family: "Display"; font-stretch: 125%; font-weight: 800; letter-spacing: -0.005em; text-transform: uppercase; line-height: 1; }}
.mega {{ color: {GREEN}; line-height: .92; }}
h1 {{ position: absolute; font-size: 40px; line-height: 1.08; color: {INK}; }}
.dk h1, .dark h1 {{ color: #E9E9E4; }}
.id {{ font-size: 24px; }}
"""

TAG = re.compile(r"<h1 class=\"a\"")


def own_body(fn, *a):
    """Run an R2 page function into a scratch Book and return (body, dark)."""
    b = RB.Book()
    fn(b, *a) if a else fn(b)
    return [(body, dark) for body, dark, foot, title in b.pages]


def designed_by(col, h):
    return f'<div style="display:flex;align-items:center;gap:10px;font-size:14px;color:{col}"><span>Designed by</span>{logo(col, h)}</div>'


def front():
    marks = [os.path.join(RB.R2, f) for f in ["D4_LivePin/pin_B_stadium_black.svg", "D7_CentreLight/mark_black.svg",
                                              "D5_ConvergenceCrest/bracket_black.svg", "D3_PixelScoreboard/pose_available.svg", "D6_PinInTheA/opt4_firstA.svg"]]
    strip = "".join(f'<div style="width:56px;height:56px;display:flex;align-items:center;justify-content:center">{RB.svgfile(m, 40, 40, {T.BLACK: "#E9E9E4", "#B8FF2C": "#E9E9E4"})}</div>' for m in marks)
    return f"""<section class="pg dark">
      <div class="kicker" style="position:absolute;left:{MX}px;top:{MT}px">Brand identity design, round 2</div>
      <div class="kicker" style="position:absolute;right:{MX}px;top:{MT}px;font-variant-numeric:tabular-nums">December 2026</div>
      <p style="position:absolute;left:{RB.X(9):.0f}px;top:{TOP + 64}px;width:{RB.SP(4):.0f}px;color:#B9BDBA;font-size:20px;line-height:1.45">Seven logo directions for ARENA, the home of local sport, reworked after our review call. Everything is now green and black, the status system is new, and each idea is explained before you see its options.</p>
      <div class="mega" style="position:absolute;left:{MX - 8}px;bottom:168px;font-size:230px">ARENA</div>
      <div style="position:absolute;left:{MX}px;bottom:56px">{designed_by("#A3A8A5", 10)}</div>
      <div style="position:absolute;right:{MX - 8}px;bottom:40px;display:flex;gap:16px">{strip}</div></section>"""


def thanks():
    return f"""<section class="pg dark">
      <div class="kicker" style="position:absolute;left:{MX}px;top:{MT}px">Brand identity design, round 2</div>
      <div class="kicker" style="position:absolute;right:{MX}px;top:{MT}px">ARENA</div>
      <p style="position:absolute;left:{RB.X(9):.0f}px;top:{TOP + 64}px;width:{RB.SP(4):.0f}px;color:#B9BDBA;font-size:20px;line-height:1.45">Your vote picks the final direction. We'll then package it with its colours, type, icons, status system and app assets in every size.</p>
      <div class="mega" style="position:absolute;left:{MX - 6}px;bottom:168px;font-size:120px;line-height:1">Thank you<br><span style="color:#E9E9E4">for your time</span></div>
      <div style="position:absolute;left:{MX}px;bottom:56px">{designed_by("#A3A8A5", 10)}</div>
      <div class="kicker" style="position:absolute;right:{MX}px;bottom:56px;font-variant-numeric:tabular-nums">December 2026</div></section>"""


def title(kicker, name, line=""):
    size = min(150, int(1440 / (len(name) * 0.8)))
    return f"""<section class="pg dark">
      <div class="kicker" style="position:absolute;left:{MX}px;top:{MT}px;color:{GREEN}">{esc(kicker)}</div>
      <div class="mega" style="position:absolute;left:{MX - 8}px;bottom:200px;font-size:{size}px;max-width:1500px">{esc(name)}</div>
      {f'<p style="position:absolute;left:{MX}px;bottom:128px;width:{RB.SP(8):.0f}px;color:#B9BDBA;font-size:20px;line-height:1.45">{esc(RB.tidy(line))}</p>' if line else ''}</section>"""


def contents(toc):
    rows = []
    for gi, (group, items) in enumerate(toc):
        rows.append(f'<div style="font-size:14px;color:{MUTED};margin:{0 if gi == 0 else 32}px 0 8px">{esc(group)}</div>')
        for num, name, page in items:
            rows.append(f'<div style="display:flex;align-items:baseline;gap:24px;border-top:1px solid #DEDAD2;padding:10px 0">'
                        f'<span style="width:24px;font-size:17px;font-weight:600;font-variant-numeric:tabular-nums">{esc(num)}</span>'
                        f'<span style="flex:1;font-size:20px">{esc(name)}</span>'
                        f'<span style="font-size:17px;color:{MUTED};font-variant-numeric:tabular-nums">{page:02d}</span></div>')
    return f"""<section class="pg"><h1 style="left:{MX}px;top:{MT}px">Contents</h1>
      <p class="lede" style="position:absolute;left:{MX}px;top:{TOP}px;width:{RB.SP(4):.0f}px">We start with what changed since the call, then colour and status. After that come the seven directions, then all seven side by side.</p>
      <div style="position:absolute;left:{RB.X(7):.0f}px;right:{MX}px;top:{MT + 4}px">{''.join(rows)}</div></section>"""


def picture(heading, sub, png):
    return f"""<section class="pg"><div class="h">{esc(heading)}</div><div class="sub">{esc(sub)}</div>
      <img src="{img(png)}" style="position:absolute;left:64px;right:64px;top:200px;width:1472px;height:620px;object-fit:contain;object-position:left top"></section>"""


def wrap(body, dark):
    return f'<section class="pg{" dark" if dark else ""}">{body}</section>'


def patch_book():
    shutil.copy(UNB, os.path.join(BOOK, "fonts", "display.ttf"))
    p = os.path.join(BOOK, "index.html")
    s = open(p).read()
    s = re.sub(r"<tr><td>nearest reference</td>.*?</tr>", "", s)
    lw = RB.SP(8)  # mockup grid on the use and build pages: 8 columns left, 4 right, two rows on the left
    rh = (BOT - MT - RB.G) / 2
    over = f"""<style id="r2patch">
@font-face {{ font-family: "ArenaDisplay"; src: url("fonts/display.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
/* titles: Archivo Expanded 800 in capitals, 40 px, at the deck's title position (80, 64) */
.label {{ left: {MX}px !important; top: {MT}px !important; }}
.label h2, section.page h2 {{ font-family: "ArenaDisplay" !important; font-stretch: 125% !important; font-weight: 800 !important; letter-spacing: -0.005em !important; font-size: 40px !important; line-height: 1.08 !important; text-transform: uppercase !important; color: {INK} !important; }}
.foot, .num {{ display: none !important; }}
section.page {{ background: {PAPER}; }}
/* one radius for panels (24); paper-coloured tiles become white panels so they read against the page */
.tile, .sizes .t {{ border-radius: 24px !important; }}
.tile[style*="background:#F3F1EA"], .sizes .t[style*="background:#F3F1EA"] {{ background: #FFFFFF !important; }}
/* use and build pages: the deck grid (80 margins, 24 gutter, 64 to 800) instead of 30 px full bleed */
section.page > .tile:first-child {{ left: {MX}px !important; top: {MT}px !important; width: {lw:.0f}px !important; height: {rh:.0f}px !important; }}
section.page > .tile:first-child + .tile {{ left: {MX}px !important; top: {MT + rh + RB.G:.0f}px !important; width: {lw:.0f}px !important; height: {rh:.0f}px !important; }}
section.page > .tile:first-child + .tile + .tile {{ left: {RB.X(9):.0f}px !important; top: {MT}px !important; width: {RB.SP(4):.0f}px !important; height: {BOT - MT}px !important; }}
.poster {{ padding: 48px 40px !important; }}
.poster h4 {{ font-size: 48px !important; }}
.phone em {{ font-size: 12px !important; height: 14px !important; }}
.phone .note span {{ font-size: 13px !important; }}
/* sizes page */
.sizes {{ left: {MX}px !important; right: {MX}px !important; top: {TOP}px !important; gap: {RB.G}px !important; }}
.sizes .t {{ height: 296px !important; }}
.sizes + .tile {{ left: {MX}px !important; right: {MX}px !important; top: {TOP + 296 + RB.G}px !important; height: {BOT - TOP - 296 - RB.G}px !important; }}
.sizes .t small {{ left: 24px !important; top: 24px !important; font-size: 14px !important; opacity: 1 !important; color: {MUTED} !important; }}
.sizes .t:nth-child(2) small, .sizes .t:nth-child(3) small {{ color: #C9CCC9 !important; }}
.sizes .t[style*="background:#B8FF2C"] small {{ color: {INK} !important; }}
.sizes .t .cap, .sizes .t span[style*="font-size:12px"] {{ font-size: 14px !important; opacity: 1 !important; color: {MUTED} !important; }}
.cmp table {{ display: none !important; }}
</style></head>"""
    # replace any earlier patch (old ones have no id: they start with the Display @font-face) with the current one
    s = re.sub(r'<style( id="r2patch")?>\s*@font-face \{ font-family: "(Arena)?Display"; src: url\("fonts/display.ttf"\).*?</style></head>', "</head>", s, count=1, flags=re.S)
    s = s.replace("</head>", over, 1)
    open(p, "w").write(s)


def main():
    patch_book()
    subprocess.run(["node", os.path.join(ML, "render_book.mjs"), BOOK], capture_output=True, text=True)
    ml_pages = {slug: i for i, (n, slug) in enumerate(json.load(open(os.path.join(BOOK, "pages.json")))["pages"])}

    seq, marks = [], {}
    own = lambda html, foot=True, dark=False: seq.append(("own", html, foot, dark))
    ownb = lambda fn, *a: [own(wrap(body, dark), dark=dark) for body, dark in own_body(fn, *a)]
    ml = lambda slug: seq.append(("ml", slug, True, False))

    own(front(), foot=False, dark=True)
    own("__TOC__")
    marks["What you said, what changed"] = len(seq) + 1; own("__CHANGES__")
    marks["Green and black"] = len(seq) + 1
    own(title("Foundations", "Colour and status", "The brand is green and black. The status colours appear in the status system and nowhere else."), dark=True)
    ownb(RB.colour); ownb(RB.status)
    marks["Seven directions"] = len(seq) + 1
    own(title("Directions", "Seven directions", "Each one starts with the idea, then its options, then the lead option in use and at every size."), dark=True)
    extra = {1: [RB.court_lines_page], 2: [RB.match_day_page], 3: [RB.pixel_page], 4: [RB.live_pin_pages]}
    for d in RB.DIRS:
        i = d["n"]
        marks[f"{i}|{d['name']}"] = len(seq) + 1
        ownb(RB.opener, d)
        for fn in extra.get(i, [lambda b, d=d: RB.option_page(b, d)]):
            ownb(fn)
        if i != 3:  # Pixel Scoreboard already shows its six status faces
            ownb(RB.status_page, d)
        for part in ("use", "build", "sizes"):  # colour is one shared palette now, shown once in Foundations
            ml(f"d{i}-{part}")
        ownb(RB.street_page, d)  # two launch posters in the street
        if i == 4:  # Live Pin has two more layouts
            ownb(RB.street_page, d, (3, 4), "Two more Live Pin posters",
                 "A night court with the pin dropped on it like a map marker, and the pin itself at poster size with its live dot")
    marks["Side by side"] = len(seq) + 1
    own(title("Close", "Side by side", "Every lead option with its name and the idea behind it, on two pages."), dark=True)
    ownb(RB.side_by_side, RB.DIRS[:4]); ownb(RB.side_by_side, RB.DIRS[4:] + [RB.CENTRE_LIGHT_SOLID])
    marks["One icon, one language"] = len(seq) + 1; ownb(RB.phones)
    marks["Icons"] = len(seq) + 1; ownb(RB.icon_page)
    marks["Photo credits"] = len(seq) + 1; ownb(RB.photo_credits)
    own(thanks(), foot=False, dark=True)

    pages = {"Colour": marks["Green and black"] + 1, "Status": marks["Green and black"] + 2, "Each opener": marks["1|Court Lines"],
             "Notifications": marks["One icon, one language"], "Icons": marks["Icons"]}
    for k, v in marks.items():
        if "|" in k:
            pages[f"Direction {k.split('|')[0]}"] = v
    toc = [("Start", [("", "What you said, what changed", marks["What you said, what changed"]),
                      ("", "Colour and status", marks["Green and black"])]),
           ("Directions", [(k.split("|")[0], k.split("|")[1], v) for k, v in marks.items() if "|" in k]),
           ("Close", [("", "Side by side", marks["Side by side"]),
                      ("", "Notifications and icons", marks["One icon, one language"])])]
    chg = RB.Book(); RB.changes(chg, pages)
    html_pages = []
    for x in seq:
        if x[0] != "own":
            continue
        h = x[1]
        if h == "__TOC__":
            h = contents(toc)
        elif h == "__CHANGES__":
            h = wrap(chg.pages[0][0], False)
        html_pages.append(h.replace("{dotpage}", str(marks["2|Match Day"] + 2)))
    open(os.path.join(OUT, "own.html"), "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(html_pages)}</body></html>')
    foots = []
    for n, x in enumerate(seq, 1):
        if not x[2]:
            foots.append('<section class="pg" style="background:transparent"></section>')
            continue
        col = "#A3A8A5" if x[3] else MUTED
        foots.append(f'<section class="pg" style="background:transparent">'
                     f'<div style="position:absolute;left:{MX}px;bottom:40px;font-size:14px;line-height:20px;color:{col}">ARENA logo directions, round 2</div>'
                     f'<div style="position:absolute;right:{MX}px;bottom:40px;height:20px;display:flex;align-items:center;gap:10px;font-size:14px;color:{col}">'
                     f'<span>Designed by</span>{logo(col, 9.5)}<span style="margin-left:16px;font-variant-numeric:tabular-nums">{n:02d}</span></div></section>')
    open(os.path.join(OUT, "foot.html"), "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS} html,body{{background:transparent}}</style></head><body>{"".join(foots)}</body></html>')
    subprocess.run(["node", os.path.join(HERE, "print_pages.mjs"), os.path.join(OUT, "own.html"), os.path.join(OUT, "foot.html")], check=True)
    ownr, mlr, footr = PdfReader(os.path.join(OUT, "own.pdf")), PdfReader(os.path.join(BOOK, "logobook.pdf")), PdfReader(os.path.join(OUT, "foot.pdf"))
    w, oi = PdfWriter(), 0
    for n, x in enumerate(seq):
        if x[0] == "own":
            w.add_page(ownr.pages[oi]); oi += 1
        else:
            w.add_page(mlr.pages[ml_pages[x[1]]])
        if x[2]:
            w.pages[-1].merge_page(footr.pages[n])
    w.add_metadata({"/Title": "ARENA logo directions, round 2", "/Author": "Prodoktiv"})
    w.write(FINAL)
    json.dump(pages, open(os.path.join(OUT, "pages.json"), "w"), indent=1)
    print("wrote", FINAL, len(w.pages), "pages")


if __name__ == "__main__":
    main()
