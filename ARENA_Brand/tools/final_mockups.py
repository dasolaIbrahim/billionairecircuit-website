"""ARENA brand application mockups: ARENA artwork placed on real photos (Unsplash License) with a perspective warp,
the photo's own light, texture and grain.

    python3 final_mockups.py            # every mockup
    python3 final_mockups.py tee cap    # only these

Base photos: 08_Mockups/Final/applications/photos (credits.json). Artwork is drawn from the Live Pin build files
(final_lib.logo_svg) and rendered from HTML for anything with type. Output: 08_Mockups/Final/applications/*.jpg,
the artwork in applications/art/, and the street scenes re-rendered with the final posters in 08_Mockups/Final/street/.

Two ways of mounting artwork:
  screen  for phone screens and lit panels: the artwork replaces the bright, grey-white pixels of the blank screen,
          so fingers, notches and bezels in front of it stay; a little of the screen's own shading and a soft glare
          keep it in the photo.
  print   for cards, signs and fabric: the artwork is multiplied by the surface's own light (its luminance against
          the brightest part of the surface), and fabric keeps its weave from a high-pass of the photo.
"""
import json
import os
import subprocess
import sys
import urllib.parse

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_lib as F  # noqa: E402
import r2_street as RS  # noqa: E402

BR = F.BR
APP = os.path.join(BR, "08_Mockups", "Final", "applications")
SRC = os.path.join(APP, "photos")
ART = os.path.join(APP, "art")
STREET_OUT = os.path.join(BR, "08_Mockups", "Final", "street")
PEOPLE = os.path.join(BR, "08_Mockups", "Final", "photos")
BLACK, NIGHT, PITCH, LIVE, CHALK, MINT, STONE = F.BLACK, F.NIGHT, F.PITCH, F.LIVE, F.CHALK, F.MINT, F.STONE
ORIG_W = 3200  # every quad below is in the downloaded photo's pixels (3200 px wide); scaled to the stored copy


# ------------------------------------------------------------------------------------------------ artwork
def furl(p):
    return "file://" + urllib.parse.quote(p)


CSS = f"""
@font-face{{font-family:D;src:url("{furl(F.FONT_DISPLAY)}");font-stretch:62% 125%;font-weight:100 900}}
@font-face{{font-family:T;src:url("{furl(F.FONT_TEXT)}");font-weight:100 900}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{overflow:hidden;background:transparent}}
body{{font-family:T;-webkit-font-smoothing:antialiased}}
.d{{font-family:D;font-weight:800;font-stretch:125%;text-transform:uppercase;letter-spacing:-.005em;line-height:.96}}
.abs{{position:absolute}}
"""


def page(w, h, body, bg="transparent"):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS} html,body{{width:{w}px;height:{h}px;background:{bg}}}'
            f'</style></head><body><div style="position:relative;width:{w}px;height:{h}px;overflow:hidden">{body}</div></body></html>')


def ring_mark(kind, h=None, w=None, body=BLACK, ring=BLACK, word=None):
    """The logo on a Signal ground: Black pin, and the live dot keeps a Black ring so it still reads against the
    green. The ring is a circle under the dot that fills the cut around it (dot radius plus the cut)."""
    svg = F.logo_svg(kind, fills=(body, LIVE, word or body), w=w, h=h)
    x0, y0, x1, y1 = F.bounds(kind, "dot")
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
    rr = r * (F.DOT[2] + F.HALO) / F.DOT[2]
    dot_i = svg.index(f'<path fill="{LIVE}"')
    return svg[:dot_i] + f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{rr:.3f}" fill="{ring}"/>' + svg[dot_i:]


def photo_url(name):
    return furl(os.path.join(PEOPLE, name + ".jpg"))


def art_app():
    """The app's map screen, 1080 x 2340 (a 360 x 780 point phone at 3x)."""
    W, H = 1080, 2340
    roads = ""
    for x, wd in ((180, 34), (520, 22), (860, 34)):
        roads += f'<div class="abs" style="left:{x}px;top:0;width:{wd}px;height:{H}px;background:#18503B"></div>'
    for y, wd in ((520, 34), (980, 22), (1420, 34), (1900, 22)):
        roads += f'<div class="abs" style="left:0;top:{y}px;width:{W}px;height:{wd}px;background:#18503B"></div>'
    roads += f'<div class="abs" style="left:-200px;top:1280px;width:1600px;height:40px;background:#1C5843;transform:rotate(-32deg);transform-origin:0 0"></div>'
    courts = ""
    for x, y, w, h in ((300, 640, 170, 260), (640, 1120, 260, 170), (90, 1560, 170, 260)):
        courts += (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PITCH};opacity:.55;border-radius:6px"></div>'
                   f'<div class="abs" style="left:{x+14}px;top:{y+14}px;width:{w-28}px;height:{h-28}px;border:3px solid rgba(243,241,234,.5);border-radius:4px"></div>')
    pins = ""
    for x, y, key, hh in ((360, 560, None, 190), (720, 380, "available", 130), (610, 1000, "full", 130), (150, 1240, "booked", 130),
                          (800, 1500, "ask", 120)):
        inner = F.logo_svg("mark", "colour-on-dark", h=hh) if key is None else F.mark_status_html(key, hh, "colour-on-dark", NIGHT)
        pins += f'<div class="abs" style="left:{x}px;top:{y}px">{inner}</div>'
    card = f"""
<div class="abs" style="left:42px;right:42px;top:1700px;height:560px;background:{CHALK};border-radius:56px;padding:48px 52px;box-shadow:0 20px 60px rgba(0,0,0,.35)">
 <div style="display:flex;gap:36px;align-items:center">
  <div style="width:150px;height:150px;border-radius:32px;background:url('{photo_url('hoop_night')}') 50% 40%/cover"></div>
  <div><div style="font-weight:600;font-size:62px;color:{BLACK};letter-spacing:-.01em">Yaba Court</div>
  <div style="font-size:40px;color:#4E5652;margin-top:8px">1.2 km, basketball, open till 11 pm</div></div>
 </div>
 <div style="display:flex;gap:22px;margin-top:40px">
  <div style="display:flex;align-items:center;gap:14px;background:#E6E3DA;border-radius:40px;padding:14px 28px 14px 18px;font-size:38px;font-weight:600;color:{BLACK}">{F.badge('live', 44)}Live, 8 playing</div>
  <div style="display:flex;align-items:center;gap:14px;background:#E6E3DA;border-radius:40px;padding:14px 28px 14px 18px;font-size:38px;font-weight:600;color:{BLACK}">{F.badge('available', 44)}7 pm free</div>
 </div>
 <div style="margin-top:44px;height:130px;border-radius:65px;background:{LIVE};display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:600;color:{BLACK}">Book 7 pm</div>
</div>"""
    body = f"""<div class="abs" style="inset:0;background:{NIGHT}"></div>{roads}{courts}{pins}
<div class="abs" style="left:0;top:0;width:{W}px;height:330px;background:linear-gradient({NIGHT},{NIGHT} 70%,rgba(15,59,43,0))"></div>
<div class="abs" style="left:110px;top:52px;font-size:46px;font-weight:600;color:{CHALK}">7:02</div>
<div class="abs" style="left:70px;top:190px">{F.logo_svg('lockup', 'colour-on-dark', h=70)}</div>
<div class="abs" style="right:64px;top:184px;background:rgba(243,241,234,.14);color:{CHALK};font-size:38px;font-weight:500;padding:18px 34px;border-radius:44px">Yaba, Lagos</div>
{card}
<div class="abs" style="left:400px;top:2296px;width:280px;height:12px;border-radius:6px;background:rgba(10,11,10,.35)"></div>"""
    return page(W, H, body, NIGHT), W, H


def art_story():
    """A story on the app's own channel, 1080 x 2340."""
    W, H = 1080, 2340
    body = f"""
<div class="abs" style="inset:0;background:url('{photo_url('hoop_night')}') 46% 50%/auto 100%"></div>
<div class="abs" style="inset:0;background:linear-gradient(rgba(10,11,10,.55),rgba(10,11,10,0) 18%,rgba(10,11,10,0) 48%,rgba(10,11,10,.86) 70%,{BLACK})"></div>
<div class="abs" style="left:40px;right:40px;top:150px;display:flex;gap:10px">
 <div style="flex:1;height:8px;border-radius:4px;background:{CHALK}"></div><div style="flex:1;height:8px;border-radius:4px;background:rgba(243,241,234,.4)"></div>
 <div style="flex:1;height:8px;border-radius:4px;background:rgba(243,241,234,.4)"></div></div>
<div class="abs" style="left:40px;top:196px;display:flex;align-items:center;gap:24px">
 <div style="width:96px;height:96px;border-radius:24px;overflow:hidden">{F.appicon_svg(96, xmlns=False)}</div>
 <div style="font-size:42px;font-weight:600;color:{CHALK}">arena</div><div style="font-size:40px;color:rgba(243,241,234,.7)">2h</div></div>
<div class="abs" style="left:72px;right:72px;bottom:128px;display:flex;flex-direction:column;align-items:flex-start">
 <div style="display:flex;align-items:center;gap:16px;background:rgba(10,11,10,.7);border-radius:44px;padding:16px 32px 16px 20px;font-size:38px;font-weight:600;color:{CHALK}">{F.badge('live', 46, ring=BLACK)}Live now in Surulere</div>
 <div class="d" style="margin-top:44px;font-size:112px;color:{CHALK}">Lights on<br>at 8 tonight</div>
 <div style="margin-top:28px;font-size:42px;color:rgba(243,241,234,.86)">Book the court before it fills up</div>
 <div style="margin-top:56px;align-self:stretch;height:132px;border-radius:66px;background:{LIVE};display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:600;color:{BLACK}">Book a slot</div></div>"""
    return page(W, H, body, BLACK), W, H


def art_billboard():
    """A 2:1 billboard on a Signal field, Black type and a Black pin."""
    W, H = 2400, 1200
    body = f"""
<div class="abs" style="inset:0;background:{LIVE}"></div>
<div class="abs" style="left:1300px;top:0;width:1100px;height:{H}px;background:url('{photo_url('ball_beach')}') 42% 46%/cover"></div>
<div class="abs d" style="left:120px;top:150px;width:1120px;font-size:168px;color:{BLACK}">There's a game on near you</div>
<div class="abs" style="left:120px;bottom:130px">{ring_mark('lockup', h=110)}</div>
<div class="abs" style="left:780px;bottom:138px;font-size:44px;font-weight:600;color:{BLACK};line-height:1.25">Find, book and play<br>near you</div>"""
    return page(W, H, body, LIVE), W, H


def art_sign():
    """The Verified Arena plaque for venues, square."""
    W = H = 1200
    body = f"""
<div class="abs" style="inset:0;background:{NIGHT}"></div>
<div class="abs" style="left:0;right:0;top:170px;display:flex;justify-content:center">{F.logo_svg('mark', 'colour-on-dark', h=500)}</div>
<div class="abs d" style="left:0;right:0;top:770px;text-align:center;font-size:118px;color:{CHALK};line-height:1">Verified<br>Arena</div>"""
    return page(W, H, body, NIGHT), W, H


def art_card_front():
    W, H = 1050, 600
    body = f"""<div class="abs" style="inset:0;background:{NIGHT}"></div>
<div class="abs" style="left:0;right:0;top:0;bottom:0;display:flex;align-items:center;justify-content:center">{F.logo_svg('lockup', 'colour-on-dark', h=118)}</div>"""
    return page(W, H, body, NIGHT), W, H


def art_card_back():
    W, H = 1050, 600
    body = f"""<div class="abs" style="inset:0;background:{CHALK}"></div>
<div class="abs" style="left:84px;top:84px">{F.logo_svg('mark', 'colour-on-light', h=92)}</div>
<div class="abs" style="left:84px;top:300px;font-size:52px;font-weight:600;color:{BLACK};letter-spacing:-.01em">Tolu Adeyemi</div>
<div class="abs" style="left:84px;top:372px;font-size:36px;color:#4E5652">Venue partnerships</div>
<div class="abs" style="left:84px;bottom:76px;font-size:32px;color:{BLACK}">Lekki Phase 1, Lagos</div>
<div class="abs" style="right:84px;bottom:76px;font-size:32px;font-weight:600;color:{BLACK}">ARENA for Venues</div>"""
    return page(W, H, body, CHALK), W, H


ARTS = {"app": art_app, "story": art_story, "billboard": art_billboard, "sign": art_sign,
        "card_front": art_card_front, "card_back": art_card_back}


def render_art(names):
    os.makedirs(ART, exist_ok=True)
    jobs = []
    for n in names:
        html, w, h = ARTS[n]()
        hp = os.path.join(ART, f".{n}.html")
        open(hp, "w").write(html)
        jobs.append({"html": hp, "out": os.path.join(ART, n + ".png"), "w": w, "h": h})
    if not jobs:
        return
    jp = os.path.join(ART, ".jobs.json")
    json.dump(jobs, open(jp, "w"))
    subprocess.run(["node", os.path.join(HERE, "final_render.mjs"), jp], check=True, cwd=HERE)
    for j in jobs:
        os.remove(j["html"])
    os.remove(jp)


def logo_png(name, kind, fills, h):
    """A transparent logo bitmap from the build file (for prints on fabric)."""
    p = os.path.join(ART, name + ".png")
    svg = F.logo_svg(kind, fills=fills, h=h, xmlns=True, style="")
    w = h * F.logo_aspect(kind)
    F.rasterise(svg, p, w, h)
    return p


# ------------------------------------------------------------------------------------------------ compositing
def lum(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def poly_mask(size, quad, grow=0.0):
    W, H = size
    cx, cy = np.mean([p[0] for p in quad]), np.mean([p[1] for p in quad])
    q = [(cx + (x - cx) * (1 + grow), cy + (y - cy) * (1 + grow)) for x, y in quad]
    m = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in q], fill=255)
    return np.asarray(m.resize((W, H), Image.LANCZOS)).astype(float) / 255


def warp(art, quad, size, k=2):
    """Warp RGBA artwork onto quad (TL, TR, BR, BL) on a canvas of `size`. Premultiplied, supersampled.
    Returns float RGB (straight) and alpha."""
    W, H = size
    art = art.convert("RGBA").convert("RGBa")
    aw, ah = art.size
    c = RS.coeffs([(x * k, y * k) for x, y in quad], [(0, 0), (aw, 0), (aw, ah), (0, ah)])
    w = art.transform((W * k, H * k), Image.PERSPECTIVE, c, Image.BICUBIC).resize((W, H), Image.LANCZOS)
    a = np.asarray(w).astype(float) / 255
    al = a[..., 3]
    rgb = np.where(al[..., None] > 1e-4, a[..., :3] / np.maximum(al[..., None], 1e-4), 0)
    return np.clip(rgb, 0, 1), np.clip(al, 0, 1)


def screen_matte(b, quad, grow=.025, lmin=.42, smax=.16, hole=4000, wtol=.045):
    """Pixels of a blank, lit screen inside the (slightly grown) quad. A lit screen is bright and a little cool;
    skin, nails and the light bouncing off a finger are warm, and the notch and bezel are dark, so they fall out."""
    L = lum(b)
    mx, mn = b.max(-1), b.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    warm = (b[..., 0] - b[..., 2]) / np.maximum(L, 1e-3)
    inq = poly_mask(b.shape[1::-1], quad, grow) > .5
    core = inq & (L > np.percentile(L[inq], 60))
    wref = np.median(warm[core])
    m = (L > lmin) & (sat < smax) & (warm < wref + wtol) & inq
    m = ndi.binary_opening(m, iterations=2)
    # fill small holes only (specks of reflection), not the fingers that reach in from outside
    lab, n = ndi.label(~m)
    if n:
        sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
        for i, s in enumerate(sizes, 1):
            if s < hole:
                m[lab == i] = True
    m = ndi.binary_closing(m, iterations=1)
    # keep the screen itself: drop small bright islands (a fingernail, a highlight on a knuckle)
    lab, n = ndi.label(m)
    if n > 1:
        sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
        keep = [i for i, v in enumerate(sizes, 1) if v >= .03 * sizes.max()]
        m = np.isin(lab, keep)
    return ndi.gaussian_filter(m.astype(float), 1.0)


def glare(size, quad, strength=.08, width=.22, offset=.15):
    W, H = size
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy, wq = np.mean(xs), np.mean(ys), max(xs) - min(xs)
    band = np.exp(-(((xx - cx) * .8 + (yy - cy) * .6 + wq * offset) / (wq * width)) ** 2)
    return band * strength


def grain(shape, amt=.010, seed=7):
    return np.random.default_rng(seed).normal(0, amt, shape)


def occluder_matte(b, quad, occl, grow=.008, lmin=.2):
    """For a hand whose shadow falls on the screen: the screen is everything inside the quad that isn't the notch
    (dark) or the hand, which is drawn as a polygon around the thumb. The shadow stays, through the shading map."""
    size = b.shape[1::-1]
    L = lum(b)
    m = (poly_mask(size, quad, grow) > .5) & (L > lmin)
    m = ndi.binary_opening(m, iterations=2)
    oc = np.zeros(m.shape)
    for poly in occl:
        oc = np.maximum(oc, poly_mask(size, poly))
    return ndi.gaussian_filter(m.astype(float), 1.0) * (1 - ndi.gaussian_filter(oc, 1.2))


def on_screen(b, art, quad, grow=.025, shade=.35, gl=.07, level=.97, lmin=.42, smax=.16, wtol=.045, occl=None):
    size = b.shape[1::-1]
    m = occluder_matte(b, quad, occl, grow) if occl else screen_matte(b, quad, grow, lmin, smax, wtol=wtol)
    q2 = quad_grow(quad, grow + .03)  # the artwork runs past the screen's edge; the matte trims it
    rgb, al = warp(art, q2, size)
    L = lum(b)
    ref = np.percentile(L[m > .5], 92)
    r = np.clip(L / ref, .2, 1.05)
    sh = r ** (shade + (1 - shade) * smooth(.9, .5, r)[...]) if shade < 1 else r  # bright screen stays bright; finger shadows stay shadows
    sh = np.where(r > .9, r ** shade, sh)
    col = rgb * level * sh[..., None]
    g = glare(size, quad, gl)[..., None]
    col = 1 - (1 - col) * (1 - g)
    a = (m * al)[..., None]
    return b * (1 - a) + col * a


def quad_grow(quad, grow):
    cx, cy = np.mean([p[0] for p in quad]), np.mean([p[1] for p in quad])
    return [(cx + (x - cx) * (1 + grow), cy + (y - cy) * (1 + grow)) for x, y in quad]


def on_print(b, art, quad, region=None, ref_pct=95, light=1.0, gamma=1.0, tex=0.0, ink=1.0, ref_mask=None, clip=(0, 1.15)):
    """Artwork printed on a surface: multiplied by the surface's light (L / L of the surface's lit part)."""
    size = b.shape[1::-1]
    rgb, al = warp(art, quad, size)
    L = lum(b)
    rm = ref_mask if ref_mask is not None else (al > .5) if region is None else (region > .5) & (al > .5)
    ref = np.percentile(L[rm], ref_pct)
    sh = np.clip(L / max(ref, 1e-3), *clip) ** gamma
    col = rgb * light * sh[..., None]
    if tex:
        hp = L - ndi.gaussian_filter(L, 2.0)
        col = col + tex * hp[..., None]
    a = al * ink
    if region is not None:
        a = a * region
    a = a[..., None]
    return b * (1 - a) + np.clip(col, 0, 1) * a


def surface_matte(b, quad, lmin=.35, smax=.25, grow=0.0, erode=1):
    """A light, low-saturation surface (a card, a sign) inside quad: leaves and shadows in front fall out."""
    L = lum(b)
    mx, mn = b.max(-1), b.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    m = (L > lmin) & (sat < smax) & (poly_mask(b.shape[1::-1], quad, grow) > .5)
    m = ndi.binary_opening(m, iterations=2)
    if erode:
        m = ndi.binary_erosion(m, iterations=erode)
    return ndi.gaussian_filter(m.astype(float), .8)


def inpaint(b, box, pad=30):
    """Paint out a small area (a maker's label, an operator's name) from its surroundings: the light is
    interpolated across the gap row by row, and the texture is borrowed from the same-sized patch beside it."""
    x0, y0, x1, y1 = box
    w = x1 - x0
    low = ndi.gaussian_filter(b, (3, 3, 0))
    left = low[y0:y1, max(x0 - 6, 0):x0].mean(1)
    right = low[y0:y1, x1:x1 + 6].mean(1)
    t = np.linspace(0, 1, w)[None, :, None]
    fill = left[:, None, :] * (1 - t) + right[:, None, :] * t
    src = b[y0:y1, x0 - w - pad:x0 - pad] if x0 - w - pad >= 0 else b[y0:y1, x1 + pad:x1 + pad + w]
    tex = src - ndi.gaussian_filter(src, (3, 3, 0))
    patch = np.clip(fill + tex, 0, 1)
    # feather the edges into the photo
    fm = np.zeros(b.shape[:2])
    fm[y0:y1, x0:x1] = 1
    fm = ndi.gaussian_filter(fm, 2)[y0:y1, x0:x1][..., None]
    fm = np.clip(fm * 1.6, 0, 1)
    b[y0:y1, x0:x1] = b[y0:y1, x0:x1] * (1 - fm) + patch * fm
    return b


def load(name):
    im = Image.open(os.path.join(SRC, name + ".jpg")).convert("RGB")
    s = im.width / ORIG_W
    return np.asarray(im).astype(float) / 255, s


def sq(quad, s):
    return [(x * s, y * s) for x, y in quad]


def save(a, name, crop=None, long=None, q=88):
    im = Image.fromarray((np.clip(a + grain(a.shape, .006, 11), 0, 1) * 255).round().astype(np.uint8))
    if crop:
        im = im.crop(crop)
    if long and max(im.size) > long:
        s = long / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    p = os.path.join(APP, name + ".jpg")
    im.save(p, quality=q, optimize=True, progressive=True)
    print("wrote", os.path.relpath(p, BR), im.size)
    return p


def art(name):
    return Image.open(os.path.join(ART, name + ".png"))


# ------------------------------------------------------------------------------------------------ the mockups
def m_phone():
    b, s = load("phone_hand")
    q = sq([(1280, 275), (2040, 225), (2385, 1835), (1545, 1860)], s)
    out = on_screen(b, art("app"), q, grow=.008)
    save(out, "phone_app")


def m_story():
    b, s = load("phone_story")
    q = sq([(1312, 735), (2482, 690), (2462, 3292), (1252, 3292)], s)
    thumb = [(600, 905), (650, 898), (700, 897), (725, 905), (760, 930), (800, 963), (840, 995), (880, 1028), (915, 1055),
             (932, 1072), (926, 1094), (890, 1110), (850, 1112), (800, 1104), (750, 1094), (700, 1090), (650, 1088), (600, 1090)]  # stored pixels
    out = on_screen(b, art("story"), q, grow=.008, occl=[thumb])
    save(out, "phone_story", crop=(0, round(300 * s), b.shape[1], round(4300 * s)))


def m_billboard():
    b, s = load("billboard")
    q = sq([(632, 860), (2610, 185), (2745, 1240), (518, 1795)], s)
    size = b.shape[1::-1]
    rgb, al = warp(art("billboard"), q, size)
    # an LED face in daylight: the artwork stays bright, a soft sky reflection and the face's edge shade
    col = rgb * .97
    col = 1 - (1 - col) * (1 - glare(size, q, .06, .3, .1)[..., None])
    edge = ndi.gaussian_filter(poly_mask(size, q, -.004), 2.5)[..., None]
    col = col * (.86 + .14 * edge)
    a = al[..., None]
    out = b * (1 - a) + col * a
    save(out, "billboard")


def m_shelter():
    b, s = load("shelter_night")
    b = inpaint(b, [round(v * s) for v in (1418, 1526, 1712, 1563)], pad=round(24 * s))
    q = sq([(1195, 1560), (1997, 1560), (1993, 2714), (1190, 2714)], s)
    po = Image.open(os.path.join(F.POSTERS, "ARENA_poster_03_dark.png"))
    out = on_screen(b, po, q, grow=.02, shade=.25, gl=.06, level=.93, lmin=.25, smax=.3, wtol=.3)
    save(out, "shelter_night", crop=(0, round(500 * s), b.shape[1], round(4267 * s)))


def m_tee():
    b, s = load("tee")
    a = Image.open(logo_png("tee_print", "stacked", (CHALK, LIVE, CHALK), 900))
    cx, cy, w = 1660 * s, 860 * s, 560 * s
    h = w * a.height / a.width
    q = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2 + 4 * s), (cx + w / 2, cy + h / 2 + 4 * s), (cx - w / 2, cy + h / 2)]
    # dark fabric: the print takes the shirt's folds (luminance against its lit part) and its weave
    L = lum(b)
    reg = poly_mask(b.shape[1::-1], quad_grow(q, .3))
    ref = np.percentile(L[reg > .5], 90)
    out = on_print(b, a, q, light=.80, gamma=.55, tex=1.4, ink=.96, ref_mask=(reg > .5) & (L <= ref * 1.6), clip=(.35, 1.25))
    save(out, "tee")


def m_cap():
    b, s = load("cap")
    a = Image.open(logo_png("cap_mark", "mark", (CHALK, LIVE, CHALK), 800))
    # the front panel turns away to the left: a narrower left edge
    q = sq([(1846, 1093), (2119, 1079), (2115, 1399), (1853, 1410)], s)
    L = lum(b)
    reg = poly_mask(b.shape[1::-1], quad_grow(q, .4))
    out = on_print(b, a, q, light=.78, gamma=.6, tex=1.8, ink=.95, ref_mask=reg > .5, ref_pct=85, clip=(.3, 1.3))
    # embroidery: a slight raised edge, lit from the window on the left
    rgb, al = warp(a, q, b.shape[1::-1])
    ab = ndi.gaussian_filter(al, 1.6 * s / .75)
    gx, gy = ndi.sobel(ab, 1), ndi.sobel(ab, 0)
    rel = np.clip(-(gx * .7 + gy * .7), -1, 1)[..., None]
    out = np.clip(out + rel * .10, 0, 1)
    save(out, "cap")


def m_tote():
    b, s = load("tote")
    b = inpaint(b, [round(v * s) for v in (1540, 3400, 1722, 3536)], pad=round(30 * s))
    a = Image.open(logo_png("tote_print", "stacked", (CHALK, LIVE, CHALK), 900))
    cx, cy, w = 1640 * s, 2930 * s, 620 * s
    h = w * a.height / a.width
    q = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    reg = poly_mask(b.shape[1::-1], quad_grow(q, .3))
    out = on_print(b, a, q, light=.86, gamma=.5, tex=1.2, ink=.96, ref_mask=reg > .5, ref_pct=80, clip=(.4, 1.2))
    save(out, "tote", crop=(round(400 * s), round(900 * s), round(3000 * s), round(4150 * s)))


def m_cards():
    b, s = load("cards")
    q1 = sq([(286, 395), (1623, 418), (1657, 1115), (267, 1109)], s)
    q2 = sq([(1639, 806), (2750, 539), (2917, 1230), (1806, 1497)], s)
    size = b.shape[1::-1]
    m1 = surface_matte(b, q1, lmin=.45, smax=.2, grow=.01)
    m2 = surface_matte(b, q2, lmin=.45, smax=.2, grow=.01) * (1 - poly_mask(size, q1, .0))
    out = on_print(b, art("card_back"), quad_grow(q2, .012), region=m2, ref_pct=96, light=1.0, gamma=.9)
    out = on_print(out, art("card_front"), quad_grow(q1, .012), region=m1, ref_pct=96, light=1.0, gamma=.9, ref_mask=m1 > .5)
    save(out, "cards")


def m_sign():
    b, s = load("blade_sign")
    q = sq([(957, 1157), (2329, 1123), (2343, 2537), (943, 2514)], s)
    m = surface_matte(b, q, lmin=.3, smax=.3, grow=.004, erode=0)
    out = on_print(b, art("sign"), quad_grow(q, .006), region=m, ref_pct=97, light=1.02, gamma=.85, ref_mask=m > .5)
    save(out, "verified_sign")


def m_street():
    """The two court-side kiosks from round 2, re-rendered with final posters."""
    os.makedirs(STREET_OUT, exist_ok=True)
    ph = os.path.join(F.STREET, "photos")
    jobs = [("street_court", "court_player.jpg", "ARENA_poster_06_dark.png", dict(light=.97, glare=.1, shadow=.5, quad=[[60, 45], [385, 72], [385, 565], [60, 590]], crop=[0, 0, 762, 640])),
            ("street_dusk", "court_dusk.jpg", "ARENA_poster_04_dark.png", dict(light=.88, glare=.08, shadow=0, tone=.45, quad=[[560, 118], [880, 98], [882, 700], [558, 706]], crop=[198, 0, 960, 640]))]
    for name, bg, poster, sc in jobs:
        out = os.path.join(STREET_OUT, name + ".jpg")
        RS.place(os.path.join(ph, bg), sc["quad"], RS.panel(os.path.join(F.POSTERS, poster), tone=sc.get("tone", 1.0)), out,
                 sc["shadow"], sc["light"], sc["glare"], sc["crop"], size=(1456, 1224))
        print("wrote", os.path.relpath(out, BR))
    credits = {"note": "Court-side kiosks with the final posters. Background photos CC0 (StockSnap), checked against Openverse.",
               "items": [{"file": "street_court.jpg", "photo": "court_player.jpg", "creator": "Matt Moloney", "licence": "CC0 1.0", "source": "StockSnap", "poster": "06 dark"},
                         {"file": "street_dusk.jpg", "photo": "court_dusk.jpg", "creator": "Nick Jio", "licence": "CC0 1.0", "source": "StockSnap", "poster": "04 dark"}]}
    json.dump(credits, open(os.path.join(STREET_OUT, "credits.json"), "w"), indent=1)


MOCKS = {"phone": (m_phone, ["app"]), "story": (m_story, ["story"]), "billboard": (m_billboard, ["billboard"]),
         "shelter": (m_shelter, []), "tee": (m_tee, []), "cap": (m_cap, []), "tote": (m_tote, []),
         "cards": (m_cards, ["card_front", "card_back"]), "sign": (m_sign, ["sign"]), "street": (m_street, [])}


def credits():
    src = json.load(open(os.path.join(SRC, "credits.json")))["items"]
    by = {i["file"]: i for i in src}
    uses = [("phone_app.jpg", "phone_hand.jpg", "The app's map screen on a phone in hand"),
            ("phone_story.jpg", "phone_story.jpg", "A story on ARENA's own channel"),
            ("billboard.jpg", "billboard.jpg", "A billboard on a Signal field"),
            ("shelter_night.jpg", "shelter_night.jpg", "Poster 03 in a lit bus shelter at night"),
            ("tee.jpg", "tee.jpg", "Stacked lockup printed on a black tee"),
            ("cap.jpg", "cap.jpg", "The mark embroidered on a black cap"),
            ("tote.jpg", "tote.jpg", "Stacked lockup printed on a black tote"),
            ("cards.jpg", "cards.jpg", "Business cards, Night front and Chalk back"),
            ("verified_sign.jpg", "blade_sign.jpg", "The Verified Arena plaque for venues")]
    items = []
    for out, photo, what in uses:
        c = by[photo]
        items.append({"file": out, "shows": what, "photo": photo, "creator": c["creator"], "licence": c["licence"], "source": c["source"]})
    json.dump({"note": "ARENA brand application mockups, made by tools/final_mockups.py. Base photos under the Unsplash License.",
               "items": items}, open(os.path.join(APP, "credits.json"), "w"), indent=1)


def main(only):
    names = only or list(MOCKS)
    arts = sorted({a for n in names for a in MOCKS[n][1]})
    render_art(arts)
    for n in names:
        MOCKS[n][0]()
    credits()


if __name__ == "__main__":
    main(sys.argv[1:])
