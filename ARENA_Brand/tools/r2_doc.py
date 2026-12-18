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

DARK, GREEN, INK, PAPER, MUTED = "#0C0D0D", T.LIVE, "#141515", "#F3F1EC", "#6C6A64"


def logo(colour, h):
    s = open(os.path.join(BR, "00_Process", "assets", "prodoktiv-logo-white.svg")).read().replace('fill="white"', f'fill="{colour}"')
    return f'<img src="data:image/svg+xml;base64,{base64.b64encode(s.encode()).decode()}" style="height:{h}px;display:block">'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def img(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


# round-1 document CSS, plus the R2 component classes mapped onto it (display = Unbounded 600, text = Book)
CSS = f"""
@font-face {{ font-family: "Book"; src: url("book.ttf"); font-weight: 100 900; }}
@font-face {{ font-family: "Display"; src: url("display.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
@font-face {{ font-family: "D"; src: url("display.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
@font-face {{ font-family: "T"; src: url("book.ttf"); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
@page {{ size: 1600px 900px; margin: 0; }}
body {{ font-family: "Book"; color: {INK}; -webkit-font-smoothing: antialiased; }}
.pg {{ width: 1600px; height: 900px; position: relative; overflow: hidden; break-after: page; background: {PAPER}; }}
.dark, .dk {{ background: {DARK}; color: #E9E9E4; }}
.mega {{ font-family: "Display"; font-weight: 600; letter-spacing: -0.04em; line-height: .92; color: {GREEN}; }}
.kicker {{ font-size: 14px; color: #8E8E88; }}
.h {{ position: absolute; left: 64px; top: 58px; font-family: "Display"; font-size: 60px; font-weight: 600; letter-spacing: -0.03em; line-height: 1; color: {INK}; }}
h1 {{ position: absolute; font-family: "Display"; font-size: 48px; font-weight: 600; letter-spacing: -0.03em; line-height: 1.04; color: {INK}; max-width: 860px; }}
.sub {{ position: absolute; left: 68px; top: 140px; font-size: 18px; color: {MUTED}; }}
p {{ font-size: 18px; line-height: 1.5; }}
.a {{ position: absolute; }}
.panel {{ position: absolute; border-radius: 24px; overflow: hidden; background: #FFFFFF; }}
.tile {{ border-radius: 16px; overflow: hidden; background: #FFFFFF; position: relative; }}
.disp {{ font-family: "Display"; font-weight: 600; letter-spacing: -0.035em; line-height: 1; }}
.lede {{ font-size: 18px; line-height: 1.45; color: {MUTED}; }}
.small {{ font-size: 14px; line-height: 1.45; color: {MUTED}; }}
.dk .small {{ color: #A3A8A5; }}
.id {{ font-family: "Display"; font-weight: 600; font-size: 20px; letter-spacing: -0.02em; }}
.center {{ display: flex; align-items: center; justify-content: center; }}
ul.clean {{ list-style: none; }}
ul.clean li {{ padding: 10px 0; border-top: 1px solid #D9D5CC; font-size: 16px; line-height: 1.45; }}
.dk ul.clean li {{ border-color: #262A28; }}
/* display face = the wordmark face: Archivo Expanded, heavy, set without negative tracking */
.mega, .h, h1, h2, .disp, .id {{ font-stretch: 125% !important; font-weight: 800 !important; letter-spacing: -0.005em !important; text-transform: uppercase !important; }}
h1 {{ font-size: 40px !important; line-height: 1.08 !important; }}
"""

TAG = re.compile(r"<h1 class=\"a\"")


def own_body(fn, *a):
    """Run an R2 page function into a scratch Book and return (body, dark)."""
    b = RB.Book()
    fn(b, *a) if a else fn(b)
    return [(body, dark) for body, dark, foot, title in b.pages]


def front():
    marks = [os.path.join(RB.R2, f) for f in ["D4_LivePin/pin_B_stadium_black.svg", "D7_CentreLight/mark_black.svg",
                                              "D5_ConvergenceCrest/bracket_black.svg", "D3_PixelScoreboard/pose_available.svg", "D6_PinInTheA/opt4_firstA.svg"]]
    strip = "".join(f'<div style="width:56px;height:56px;display:flex;align-items:center;justify-content:center">{RB.svgfile(m, 44, 44, {T.BLACK: "#E9E9E4", "#B8FF2C": "#E9E9E4"})}</div>' for m in marks)
    return f"""<section class="pg dark">
      <div class="kicker" style="position:absolute;left:64px;top:60px">Brand identity design, round 2</div>
      <div class="kicker" style="position:absolute;right:64px;top:60px">December 2026</div>
      <p style="position:absolute;right:64px;top:250px;width:430px;color:#B8B8B2;font-size:20px">Seven logo directions for ARENA, the home of local sport, reworked after our review call. Everything is now green and black, the status system is new, and each idea is explained before you see its options.</p>
      <div class="mega" style="position:absolute;left:58px;bottom:150px;font-size:230px">ARENA</div>
      <div style="position:absolute;left:64px;bottom:58px;display:flex;align-items:center;gap:10px;font-size:14px;color:#9A9A94"><span>Designed by</span>{logo("#9A9A94", 10)}</div>
      <div style="position:absolute;right:64px;bottom:44px;display:flex;gap:14px">{strip}</div></section>"""


def thanks():
    return f"""<section class="pg dark">
      <div class="kicker" style="position:absolute;left:64px;top:60px">Brand identity design, round 2</div>
      <div class="kicker" style="position:absolute;right:64px;top:60px">ARENA</div>
      <p style="position:absolute;right:64px;top:250px;width:430px;color:#B8B8B2;font-size:20px">Your vote picks the final direction. We'll then package it with its colours, type, icons, status system and app assets in every size.</p>
      <div class="mega" style="position:absolute;left:60px;bottom:150px;font-size:118px;line-height:1">Thank you<br><span style="color:#5DA57E">for your time.</span></div>
      <div style="position:absolute;left:64px;bottom:58px;display:flex;align-items:center;gap:10px;font-size:14px;color:#9A9A94"><span>Designed by</span>{logo("#9A9A94", 10)}</div>
      <div class="kicker" style="position:absolute;right:64px;bottom:60px">December 2026</div></section>"""


def title(kicker, name, line=""):
    size = min(150, int(1440 / (len(name) * 0.8)))
    return f"""<section class="pg dark">
      <div class="kicker" style="position:absolute;left:64px;top:60px;color:{GREEN}">{esc(kicker)}</div>
      <div class="mega" style="position:absolute;left:52px;bottom:190px;font-size:{size}px;max-width:1500px">{esc(name)}</div>
      {f'<p style="position:absolute;left:64px;bottom:96px;width:900px;color:#A9A9A3;font-size:19px">{esc(line)}</p>' if line else ''}</section>"""


def contents(toc):
    rows = []
    for group, items in toc:
        rows.append(f'<div style="font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:{MUTED};margin:18px 0 6px">{esc(group)}</div>')
        for num, name, page in items:
            rows.append(f'<div style="display:flex;align-items:baseline;gap:22px;border-top:1px solid #D9D5CC;padding:8px 0">'
                        f'<span style="width:44px;font-size:15px;font-weight:600">{esc(num)}</span>'
                        f'<span style="flex:1;font-size:22px;letter-spacing:-.02em">{esc(name)}</span>'
                        f'<span style="font-size:15px;color:{MUTED};font-variant-numeric:tabular-nums">{page:02d}</span></div>')
    return f"""<section class="pg"><div class="h" style="font-size:64px;top:60px">Contents</div>
      <p style="position:absolute;left:68px;top:250px;width:420px;color:{MUTED};font-size:18px">We start with what changed since the call, then colour and status. After that come the seven directions, then all seven side by side.</p>
      <div style="position:absolute;left:640px;right:64px;top:34px">{''.join(rows)}</div></section>"""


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
    over = f"""<style id="r2patch">
@font-face {{ font-family: "ArenaDisplay"; src: url("fonts/display.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
.label h2, section.page h2 {{ font-family: "ArenaDisplay" !important; font-stretch: 125% !important; font-weight: 800 !important; letter-spacing: -0.005em !important; font-size: 40px !important; text-transform: uppercase !important; }}
h2 {{ line-height: 1 !important; color: {INK} !important; }}
/* display face = the wordmark face: Archivo Expanded, heavy, set without negative tracking */
.mega, .h, h1, h2, .disp, .id {{ font-stretch: 125% !important; font-weight: 800 !important; letter-spacing: -0.005em !important; text-transform: uppercase !important; }}
h1 {{ font-size: 40px !important; line-height: 1.08 !important; }}
.label {{ top: 52px !important; }}
.foot, .num {{ display: none !important; }}
section.page {{ background: {PAPER}; }}
/* inset the full-bleed mockup tiles so the document footer fits, and keep tile labels readable on dark green */
section.page > .tile {{ transform: scale(.94); transform-origin: 50% 44%; }}
.cmp table {{ display: none !important; }}
.cmp .t {{ height: 520px !important; }}
.cmp .t svg:first-child {{ transform: scale(1.8); }}
.cmp h3 {{ font-size: 22px !important; margin-top: 20px !important; }}
.sizes .t:nth-child(2) small, .sizes .t:nth-child(3) small {{ color: {PAPER} !important; opacity: .8 !important; }}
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
    marks["Side by side"] = len(seq) + 1
    own(title("Close", "Side by side", "Every lead option with its name and the idea behind it, on two pages."), dark=True)
    ownb(RB.side_by_side, RB.DIRS[:4]); ownb(RB.side_by_side, RB.DIRS[4:] + [RB.CENTRE_LIGHT_SOLID])
    marks["One icon, one language"] = len(seq) + 1; ownb(RB.phones)
    marks["Icons"] = len(seq) + 1; ownb(RB.icon_page)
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
        col = "#9A9A94" if x[3] else "#8B887F"
        lg = "#9A9A94" if x[3] else "#8B887F"
        foots.append(f'<section class="pg" style="background:transparent">'
                     f'<div style="position:absolute;left:64px;bottom:30px;font-size:13px;color:{col}">ARENA logo directions, round 2</div>'
                     f'<div style="position:absolute;right:64px;bottom:28px;display:flex;align-items:center;gap:9px;font-size:13px;color:{col}">'
                     f'<span>Designed by</span>{logo(lg, 9.5)}<span style="margin-left:18px;font-variant-numeric:tabular-nums">{n:02d}</span></div></section>')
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
