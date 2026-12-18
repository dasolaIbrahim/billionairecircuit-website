"""ARENA brand identity, final: the Live Pin guidelines as one HTML source, printed to PDF and kept as a web version.

    python3 final_assets.py      # the asset package the Files page maps (07_Final_Assets)
    python3 final_doc.py         # 05_Logo_Book/final/index.html + 05_Logo_Book/ARENA_Brand_Identity_Final.pdf
    python3 final_doc.py --qa    # also writes one PNG per page to the folder given by ARENA_QA (for review)
    python3 final_doc.py --web   # the web version only, no PDF

Pages are 1920 x 1080 on a 12-column grid (final_kit). The web version is 05_Logo_Book/final/index.html with relative
files only (assets/, fonts/, video/), so it opens offline: on wide screens the pages scale to the column, under 1000 px
they reflow into a single column. It has a video gallery after the launch film page (web only).
The PDF is printed from the same file by Playwright Chromium (tools/final_print.mjs).
"""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_kit as K  # noqa: E402
import final_lib as F  # noqa: E402
import final_pages as P  # noqa: E402
import final_pages2 as Q  # noqa: E402
import final_video as V  # noqa: E402

PDF = os.path.join(F.BR, "05_Logo_Book", "ARENA_Brand_Identity_Final.pdf")
BLACK, CHALK, SIGNAL, GRAPH = F.BLACK, F.CHALK, F.SIGNAL, K.GRAPH
LINE, MUTE = "#2A2E2C", "#A3A8A5"

SEARCH = ("ARENA's brand guidelines for the Live Pin identity: the logo, colour, type, the status system, icons, posters, mockups "
          "and motion. A dark, image-led brand book for a local sports app in Lagos, also called a brand identity guide or style guide.")


def make_fonts():
    """Subset the web font: Sora, variable, keeping its weights (400 and 600 for text, 800 for display)."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    from fontTools import subset
    d = os.path.join(K.OUT, "fonts")
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    uni = list(range(0x20, 0x7F)) + list(range(0xA0, 0x100)) + [0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x20A6, 0x2212, 0x2009, 0x202F]
    for src, name, loc in ((F.FONT, "Sora", None),):
        f = TTFont(src)
        if loc:
            f = instancer.instantiateVariableFont(f, loc)
        opt = subset.Options()
        opt.flavor = "woff2"
        opt.layout_features = ["kern", "liga", "calt", "tnum", "lnum", "case", "ss01"] if loc is None else ["kern", "liga", "tnum", "lnum"]
        opt.name_IDs = ["*"]
        opt.notdef_outline = True
        s = subset.Subsetter(options=opt)
        s.populate(unicodes=uni)
        s.subset(f)
        f.flavor = "woff2"
        f.save(os.path.join(d, name + ".woff2"))
    for lic in ("OFL.txt",):
        for fam, srcd in (("Sora", os.path.dirname(F.FONT)),):
            p = os.path.join(srcd, lic)
            if os.path.exists(p):
                shutil.copy(p, os.path.join(d, f"{fam}-{lic}"))


FONT_FACES = """
@font-face { font-family: "D"; src: url("fonts/Sora.woff2") format("woff2"); font-weight: 100 800; font-display: block; }
@font-face { font-family: "T"; src: url("fonts/Sora.woff2") format("woff2"); font-weight: 100 800; font-display: block; }
"""

WEB_CSS = f"""
:root, :root[data-theme="light"], :root[data-theme="dark"] {{ color-scheme: dark; background: {BLACK}; color: {CHALK};
  --gl: max(5vw, 16px, env(safe-area-inset-left, 0px)); --gr: max(5vw, 16px, env(safe-area-inset-right, 0px)); }}
html, body {{ background: {BLACK}; color: {CHALK}; }}
body {{ margin: 0; font-family: "T", system-ui, sans-serif; -webkit-font-smoothing: antialiased; overflow-x: clip; }}
.top {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 20; display: flex; align-items: center; gap: 24px; height: 64px;
        padding: 0 var(--gr) 0 var(--gl); background: rgba(10,11,10,.9); -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
        border-bottom: 1px solid {LINE}; }}
.top > a {{ display: block; color: {CHALK}; }}
.top nav {{ margin-left: auto; display: flex; gap: 8px; }}
.top nav a {{ font-size: 15px; font-weight: 600; text-decoration: none; color: {CHALK}; height: 40px; display: inline-flex; align-items: center;
             padding: 0 16px; border-radius: 20px; box-shadow: inset 0 0 0 1px {LINE}; }}
.top nav a.sg {{ background: {SIGNAL}; color: {BLACK}; box-shadow: none; }}
a:focus-visible, video:focus-visible {{ outline: 3px solid {SIGNAL}; outline-offset: 3px; }}
.shell {{ display: block; }}
.toc {{ display: none; }}
main {{ display: block; min-width: 0; padding: 32px var(--gr) 80px var(--gl); }}
.pgwrap {{ position: relative; width: 100%; aspect-ratio: 16 / 9; overflow: hidden; border-radius: 12px; margin: 0 0 24px;
          scroll-margin-top: 88px; }}
.pgwrap > .pg {{ position: absolute; left: 0; top: 0; transform-origin: 0 0; transform: scale(var(--s, .5)); }}
@media screen and (min-width: 1440px) {{
  .shell {{ display: grid; grid-template-columns: 272px minmax(0, 1fr); }}
  .toc {{ display: block; position: sticky; top: calc(64px + env(safe-area-inset-top, 0px)); align-self: start;
         height: calc(100vh - 64px); overflow: auto; padding: 32px 16px 48px var(--gl); font-size: 15px; }}
  main {{ padding-left: 16px; }}
}}
.toc p {{ color: {MUTE}; margin: 24px 10px 6px; font-weight: 600; font-size: 14px; }}
.toc p:first-child {{ margin-top: 0; }}
.toc a {{ display: flex; justify-content: space-between; gap: 12px; padding: 7px 10px; border-radius: 8px; text-decoration: none; color: #C9CDCA; }}
.toc a span:last-child {{ color: {MUTE}; font-variant-numeric: tabular-nums; }}
.toc a:hover, .toc a.on {{ background: {GRAPH}; color: {CHALK}; }}
@media screen and (max-width: 999px) {{
  main {{ padding-top: 0; }}
  .pgwrap {{ aspect-ratio: auto; overflow: visible; border-radius: 0; margin: 0 calc(-1 * var(--gr)) 0 calc(-1 * var(--gl)); }}
  .pgwrap > .pg {{ position: relative; transform: none; }}
  .top {{ height: 56px; gap: 12px; }}
  .top nav a {{ height: 36px; padding: 0 12px; font-size: 14px; }}
}}

/* video gallery, web only */
.vg {{ margin: 64px 0 88px; scroll-margin-top: 88px; }}
.vg h2 {{ font-family: "D", system-ui, sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: 0;
         font-size: clamp(40px, 6vw, 112px); line-height: .92; margin: 0; }}
.vg .lede {{ font-size: clamp(17px, 1.6vw, 24px); line-height: 1.45; color: {MUTE}; max-width: 760px; margin: 20px 0 0; }}
.vfeat {{ display: grid; grid-template-columns: minmax(0, 420px) minmax(0, 1fr); gap: 48px; align-items: end; margin: 48px 0 56px; }}
.phone {{ position: relative; border-radius: 44px; padding: 10px; background: #000; box-shadow: 0 0 0 2px {LINE}; }}
.phone video {{ display: block; width: 100%; aspect-ratio: 9 / 16; border-radius: 34px; background: {GRAPH}; object-fit: cover; }}
.wide .phone {{ border-radius: 24px; }}
.wide .phone video {{ aspect-ratio: 5 / 4; border-radius: 16px; }}
.vmeta .t {{ font-family: "D", system-ui, sans-serif; font-weight: 800; text-transform: uppercase; font-size: clamp(28px, 3vw, 56px);
            line-height: 1; margin: 0; }}
.vmeta .l {{ color: {SIGNAL}; font-weight: 600; font-variant-numeric: tabular-nums; font-size: 18px; margin: 16px 0 0; }}
.vmeta .ds {{ font-size: clamp(17px, 1.4vw, 24px); line-height: 1.45; color: #C9CDCA; margin: 12px 0 0; max-width: 560px; }}
.vgrid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 210px), 1fr)); gap: 40px 24px; }}
.vt {{ margin: 0; min-width: 0; }}
.vt.wide {{ grid-column: span 2; }}
.vt figcaption {{ margin-top: 16px; }}
.vt .t {{ font-weight: 600; font-size: 18px; margin: 0; }}
.vt .l {{ color: {SIGNAL}; font-weight: 600; font-size: 15px; margin: 4px 0 0; font-variant-numeric: tabular-nums; }}
.vt .d {{ color: {MUTE}; font-size: 15px; line-height: 1.45; margin: 4px 0 0; }}
.vt .ph {{ display: inline-block; margin-top: 10px; font-size: 13px; font-weight: 600; color: {BLACK}; background: #F5A524; border-radius: 12px; padding: 3px 10px; }}
@media screen and (max-width: 999px) {{
  .vg {{ margin: 48px 0 64px; }}
  .vfeat {{ grid-template-columns: minmax(0, 1fr); gap: 24px; margin: 32px 0 40px; }}
  .vfeat .phone {{ max-width: 340px; }}
  .vgrid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px 16px; }}
  .phone {{ border-radius: 30px; padding: 7px; }}
  .phone video {{ border-radius: 23px; }}
}}
@media screen and (max-width: 420px) {{ .vt.wide {{ grid-column: 1 / -1; }} }}

@media print {{
  .top, .toc, .vg {{ display: none !important; }}
  :root, html, body {{ background: none; }}
  body {{ overflow: visible; }}
  .shell, main {{ display: block; padding: 0; margin: 0; }}
  .pgwrap {{ position: static; width: auto; aspect-ratio: auto; overflow: visible; border-radius: 0; margin: 0; }}
  .pgwrap > .pg {{ position: relative; transform: none; break-after: page; }}
}}
"""

WEB_JS = """
(function () {
  var root = document.documentElement, narrow = window.matchMedia('(max-width: 999px)');
  function fit() {
    var w = document.querySelector('.pgwrap');
    if (w && !narrow.matches) root.style.setProperty('--s', w.clientWidth / 1920);
    document.querySelectorAll('.fx').forEach(function (el) {
      var fw = parseFloat(el.style.getPropertyValue('--fw'));
      if (fw) el.style.setProperty('--fs', narrow.matches ? el.clientWidth / fw : 1);
    });
  }
  window.addEventListener('resize', fit);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  fit();
  document.addEventListener('play', function (e) {
    document.querySelectorAll('video').forEach(function (v) { if (v !== e.target) v.pause(); });
  }, true);
  if ('IntersectionObserver' in window) {
    var links = {}; document.querySelectorAll('.toc a').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var ids = Object.keys(links);
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var id = e.target.id, best = null;
        ids.forEach(function (k) { if (k.charAt(0) === 'p' && k <= id) best = k; });
        if (id === 'videos') best = 'videos';
        ids.forEach(function (k) { links[k].classList.remove('on'); });
        if (best) links[best].classList.add('on');
      });
    }, {rootMargin: '-45% 0px -50% 0px'});
    document.querySelectorAll('.pgwrap, .vg').forEach(function (w) { io.observe(w); });
  }
})();
"""


def video_section(featured, tiles):
    def player(v, cls=""):
        return (f'<div class="phone"><video controls playsinline preload="metadata" poster="{v["poster"]}" aria-label="{K.esc(v["title"])}">'
                f'<source src="{v["src"]}" type="video/mp4"></video></div>')
    out = (f'<section class="vg" id="videos" aria-labelledby="vg-h"><h2 id="vg-h">Video gallery</h2>'
           f'<p class="lede">Every ARENA film in one place. Each one plays here, with sound. Starting one pauses the others.</p>'
           f'<div class="vfeat">{player(featured)}<div class="vmeta"><p class="t">{K.esc(featured["title"])}</p>'
           f'<p class="l">{featured["length"]}</p><p class="ds">{K.esc(featured["line"])}</p></div></div><div class="vgrid">')
    for v in tiles:
        pre = f'{v["num"]:02d} ' if v.get("num") else ""
        ph = '<span class="ph">In production. The launch film plays here for now</span>' if v["placeholder"] else ""
        out += (f'<figure class="vt{" wide" if v["wide"] else ""}">{player(v)}<figcaption><p class="t">{pre}{K.esc(v["title"])}</p>'
                f'<p class="l">{v["length"]}</p><p class="ds">{K.esc(v["line"])}</p>{ph}</figcaption></figure>')
    return out + "</div></section>"


def build(qa_dir=None, web_only=False):
    K.A = K.Assets()
    K.DOC = doc = K.Doc()
    make_fonts()
    groups = P.build(doc)
    pages = doc.pages
    n = len(pages)

    def resolve(s):
        return re.sub(r"\{\{p:([\w#]+)\}\}", lambda m: f"{doc.marks[m.group(1)]:02d}", s)

    featured, tiles = V.collect(Q.EXPLAINERS)
    launch_at = doc.marks["launch"]
    html_pages = ""
    for i, pg in enumerate(pages, 1):
        foot = K.footer(i, pg["tone"]) if pg["foot"] else ""
        cls = f'pg {pg["tone"]} {pg["kind"]}'.strip()
        html_pages += (f'<div class="pgwrap" id="p{i:02d}"><section class="{cls}" aria-label="{K.esc(pg["title"])}, page {i}">'
                       f'{resolve(pg["body"])}{foot}</section></div>\n')
        if i == launch_at:
            html_pages += video_section(featured, tiles) + "\n"

    toc = ""
    for num, part, items in groups:
        toc += f'<p>{(num + " ") if num else ""}{K.esc(part)}</p>'
        for name, key in items:
            if key.startswith("#"):
                toc += f'<a href="{key}"><span>{K.esc(name)}</span><span></span></a>'
            else:
                toc += f'<a href="#p{doc.marks[key]:02d}"><span>{K.esc(name)}</span><span>{doc.marks[key]:02d}</span></a>'

    fav = K.A.text("favicon.svg", F.appicon_svg(64, rounded=True, xmlns=True))
    head_logo = F.logo_svg("lockup", "colour-on-dark", h=26)
    css = (FONT_FACES + re.sub(r"@font-face \{[^}]*\}\n?", "", K.CSS) + P.CSS + Q.CSS + WEB_CSS + K.NARROW_CSS + P.NARROW + Q.NARROW)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ARENA brand identity</title>
<meta name="claude:search" content="{K.esc(SEARCH)}">
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="{BLACK}">
<meta name="description" content="The ARENA brand identity: the Live Pin logo, colour, type, the status system, icons, posters, applications and motion.">
<link rel="icon" href="{fav}" type="image/svg+xml">
<link rel="preload" href="fonts/Sora.woff2" as="font" type="font/woff2" crossorigin>
<style>{css}</style>
</head>
<body>
<header class="top"><a href="#p01" aria-label="ARENA brand identity, cover">{head_logo}</a>
<nav aria-label="Book"><a href="#p{doc.marks['contents']:02d}">Contents</a><a class="sg" href="#videos">Videos</a></nav></header>
<div class="shell">
<nav class="toc" aria-label="Pages">{toc}</nav>
<main>
{html_pages}
</main>
</div>
<script>{WEB_JS}</script>
</body>
</html>
"""
    index = os.path.join(K.OUT, "index.html")
    open(index, "w").write(html)
    print("pages", n, "html", round(len(html) / 1e6, 2), "MB")
    if web_only:
        return n
    # print from a copy without lazy loading, so every picture is in the PDF
    pindex = os.path.join(K.OUT, ".print.html")
    open(pindex, "w").write(html.replace(' loading="lazy"', ""))
    cmd = ["node", os.path.join(HERE, "final_print.mjs"), pindex, PDF]
    try:
        subprocess.run(cmd, check=True, cwd=HERE)
    finally:
        os.remove(pindex)
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(PDF)
    w = PdfWriter(clone_from=r)
    w.add_metadata({"/Title": "ARENA brand identity", "/Author": "Prodoktiv", "/Subject": "The Live Pin brand guidelines, final edition",
                    "/Keywords": "ARENA, Live Pin, brand identity, guidelines"})
    w.write(PDF)
    print("pdf", PDF, len(r.pages), "pages", round(os.path.getsize(PDF) / 1e6, 1), "MB")
    if qa_dir:  # review pictures of the real PDF pages, 960 px wide
        os.makedirs(qa_dir, exist_ok=True)
        for f in os.listdir(qa_dir):
            if f.startswith("page-"):
                os.remove(os.path.join(qa_dir, f))
        subprocess.run(["pdftoppm", "-r", "48", "-png", PDF, os.path.join(qa_dir, "page")], check=True)
    return n


if __name__ == "__main__":
    qa = os.environ.get("ARENA_QA") if "--qa" in sys.argv else None
    build(qa, "--web" in sys.argv)
