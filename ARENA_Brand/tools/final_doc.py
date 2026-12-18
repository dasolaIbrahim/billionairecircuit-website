"""ARENA brand identity, final: the Live Pin guidelines as one HTML source, printed to PDF and kept as a web version.

    python3 final_assets.py      # the asset package the Files page maps (07_Final_Assets)
    python3 final_doc.py         # 05_Logo_Book/final/index.html + 05_Logo_Book/ARENA_Brand_Identity_Final.pdf
    python3 final_doc.py --qa    # also writes one PNG per page to the scratch folder given by ARENA_QA (for review)

The web version is 05_Logo_Book/final/index.html with relative assets (assets/, fonts/), so it opens offline.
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

PDF = os.path.join(F.BR, "05_Logo_Book", "ARENA_Brand_Identity_Final.pdf")

WEB_CSS = f"""
@media screen {{
  html {{ background: {F.BLACK}; color-scheme: dark; }}
  body {{ margin: 0; font-family: "T", system-ui, sans-serif; color: {F.CHALK}; -webkit-font-smoothing: antialiased; }}
  a {{ color: inherit; }}
  .top {{ position: sticky; top: 0; z-index: 5; display: flex; align-items: center; gap: 24px; padding: 12px 24px;
         background: rgba(10,11,10,.94); border-bottom: 1px solid {K.DLINE}; }}
  .top .name {{ font-size: 14px; color: {K.DMUTE}; }}
  .top .links {{ margin-left: auto; display: flex; gap: 8px; }}
  .top .links a {{ text-decoration: none; font-size: 14px; padding: 8px 14px; border-radius: 18px; background: {K.DPANEL}; box-shadow: inset 0 0 0 1px {K.DLINE}; }}
  .top .links a.primary {{ background: {F.CHALK}; color: {F.BLACK}; box-shadow: none; font-weight: 600; }}
  .top .links a:focus-visible, .toc a:focus-visible {{ outline: 2px solid {F.LIVE}; outline-offset: 2px; }}
  .layout {{ display: grid; grid-template-columns: 248px minmax(0, 1fr); gap: 32px; padding: 24px; max-width: 1960px; margin: 0 auto; }}
  .toc {{ position: sticky; top: 76px; align-self: start; max-height: calc(100vh - 100px); overflow: auto; font-size: 14px; }}
  .toc summary {{ display: none; }}
  .toc .grp {{ color: {K.DMUTE}; margin: 20px 8px 6px; font-size: 14px; }}
  .toc .grp:first-of-type {{ margin-top: 0; }}
  .toc a {{ display: flex; justify-content: space-between; gap: 12px; padding: 6px 8px; border-radius: 8px; text-decoration: none; color: {K.DSUB}; }}
  .toc a span:last-child {{ color: {K.DMUTE}; font-variant-numeric: tabular-nums; }}
  .toc a:hover, .toc a.on {{ background: {K.DPANEL}; color: {F.CHALK}; }}
  .pgwrap {{ position: relative; width: 100%; aspect-ratio: 16 / 9; overflow: hidden; border-radius: 12px; margin: 0 0 24px;
            box-shadow: 0 0 0 1px {K.DLINE}; scroll-margin-top: 76px; }}
  .pgwrap > .pg {{ position: absolute; left: 0; top: 0; transform-origin: 0 0; transform: scale(var(--s, 1)); }}
  .note {{ color: {K.DMUTE}; font-size: 14px; margin: 8px 0 40px; }}
  @media (max-width: 960px) {{
    .layout {{ grid-template-columns: minmax(0, 1fr); padding: 16px; gap: 16px; }}
    .toc {{ position: static; max-height: none; background: {K.DPANEL}; border-radius: 12px; padding: 8px; }}
    .toc summary {{ display: block; cursor: pointer; padding: 8px; font-weight: 600; }}
    .top {{ padding: 10px 16px; gap: 12px; }}
    .top .name {{ display: none; }}
    .pgwrap {{ border-radius: 8px; margin-bottom: 16px; }}
  }}
}}
@media print {{
  .chrome {{ display: none !important; }}
  html, body {{ margin: 0; background: none; }}
  .layout {{ display: block; padding: 0; margin: 0; max-width: none; }}
  .pgwrap {{ display: block; position: static; width: auto; aspect-ratio: auto; overflow: visible; border-radius: 0; margin: 0; box-shadow: none; }}
  .pgwrap > .pg {{ position: relative; transform: none; break-after: page; }}
}}
"""

WEB_JS = """
if (matchMedia('(max-width: 960px)').matches) document.querySelector('.toc')?.removeAttribute('open');
const fit = () => document.querySelectorAll('.pgwrap').forEach(w => w.style.setProperty('--s', w.clientWidth / 1600));
addEventListener('resize', fit); fit();
if ('IntersectionObserver' in window) {
  const links = new Map([...document.querySelectorAll('.toc a[href^="#p"]')].map(a => [a.getAttribute('href').slice(1), a]));
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    let id = e.target.id, best = null;
    for (const k of links.keys()) if (k <= id) best = k;
    links.forEach(a => a.classList.remove('on'));
    if (best) links.get(best).classList.add('on');
  }), {rootMargin: '-40% 0px -55% 0px'});
  document.querySelectorAll('.pgwrap').forEach(w => io.observe(w));
}
"""


def build():
    K.A = K.Assets()
    os.makedirs(os.path.join(K.OUT, "fonts"), exist_ok=True)
    shutil.copy(F.FONT_DISPLAY, os.path.join(K.OUT, "fonts", "Archivo.ttf"))
    shutil.copy(F.FONT_TEXT, os.path.join(K.OUT, "fonts", "InterTight.ttf"))
    for lic, nm in ((F.FONT_DISPLAY, "Archivo-OFL.txt"), (F.FONT_TEXT, "InterTight-OFL.txt")):
        shutil.copy(os.path.join(os.path.dirname(lic), "OFL.txt"), os.path.join(K.OUT, "fonts", nm))
    doc = K.Doc()
    K.DOC = doc
    toc_groups = P.build(doc)
    pages = []
    for i, pg in enumerate(doc.pages, 1):
        body = pg["body"]
        if body == "__TOC__":
            body = P.toc_html(doc, toc_groups)
        body = re.sub(r"\{\{p:([\w-]+)\}\}", lambda m: f"{doc.marks[m.group(1)]:02d}", body)
        body = re.sub(r"(\d) : (\d)", "\\1\u00a0:\u00a0\\2", body)  # keep ratios such as 4.5 : 1 on one line
        cls = {"light": "", "dark": " dk", "graph": " gr"}[pg["tone"]]
        foot = K.footer(i, pg["tone"], narrow=pg["foot"] == "narrow") if pg["foot"] else ""
        pages.append(f'<div class="pgwrap" id="p{i:02d}"><section class="pg{cls}" aria-label="{K.esc(pg["title"])}">{body}{foot}</section></div>')
    nav = ""
    for col in toc_groups:
        for num, name, items in col:
            nav += f'<div class="grp">{K.esc(num + " " if num else "")}{K.esc(name)}</div>'
            nav += "".join(f'<a href="#p{doc.marks[k]:02d}"><span>{K.esc(t)}</span><span>{doc.marks[k]:02d}</span></a>' for t, k in items)
    head = (f'<header class="chrome top">{F.logo_svg("lockup", "colour-on-dark", h=22)}<span class="name">Brand identity, final, December 2026</span>'
            f'<nav class="links" aria-label="Downloads"><a class="primary" href="../ARENA_Brand_Identity_Final.pdf">PDF</a>'
            f'<a href="../../07_Final_Assets/README.md">Asset package</a></nav></header>')
    html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>ARENA brand identity</title><meta name="description" content="ARENA brand identity, final: the Live Pin logo, colour, type, status system, icons, photography, posters, motion and files">'
            f'<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><style>{K.CSS}{WEB_CSS}</style></head><body>{head}'
            f'<div class="layout"><details class="chrome toc" open><summary>Contents</summary><nav aria-label="Contents">{nav}</nav></details>'
            f'<main>{"".join(pages)}<p class="chrome note">Generated by tools/final_doc.py. Fonts: Archivo and Inter Tight, SIL Open Font License 1.1 (see fonts/).</p></main></div>'
            f'<script>{WEB_JS}</script></body></html>')
    K.A.text("favicon.svg", F.appicon_svg(32, rounded=True))
    path = os.path.join(K.OUT, "index.html")
    open(path, "w").write(html)
    return path, len(doc.pages)


def main():
    path, n = build()
    qa = os.environ.get("ARENA_QA") if "--qa" in sys.argv else None
    args = ["node", os.path.join(HERE, "final_print.mjs"), path, PDF]
    if qa:
        os.makedirs(qa, exist_ok=True)
        for f in os.listdir(qa):
            if f.startswith("page_"):
                os.remove(os.path.join(qa, f))
        args += [qa, os.environ.get("ARENA_QA_SCALE", "1")]
    subprocess.run(args, check=True)
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(PDF)
    w = PdfWriter(clone_from=r)
    w.add_metadata({"/Title": "ARENA brand identity, final", "/Author": "Prodoktiv", "/Subject": "Live Pin brand guidelines"})
    w.write(PDF)
    print("wrote", PDF, len(r.pages), "pages;", path, n, "pages")


if __name__ == "__main__":
    main()
