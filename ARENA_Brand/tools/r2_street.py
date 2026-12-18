"""Street mockups for the R2 posters: each poster is warped into a real street photo (a wall, a bus shelter or a
billboard), lit to match the scene, with a little glass glare where it sits behind glass.

    python3 r2_street.py        # 08_Mockups/R2/posters/<D>_street_<1|2>.jpg

Scenes live in SCENES: the background photo (CC0, credited in posters/photos/credits.json), the four corners of the
poster's visible area (TL, TR, BR, BL in photo pixels) and how it's mounted ("glass" for a lit shelter or billboard
panel, "paper" for a poster pasted on a wall).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.abspath(os.path.join(HERE, ".."))
POST = os.path.join(BR, "08_Mockups", "R2", "posters")
PH = os.path.join(POST, "photos")


def coeffs(dst, src):
    """Perspective coefficients for Image.transform: maps output (dst) points to input (src) points."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def lum(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def composite(bg_path, quad, poster_path, out, mount="glass", light=None, glare=.10, blur=0.6, crop=None, size=(1800, 1200)):
    bg = Image.open(bg_path).convert("RGB")
    if crop:
        bg = bg.crop(crop)
        quad = [(x - crop[0], y - crop[1]) for x, y in quad]
    # work at a size where the poster keeps its detail
    s = max(size[0] / bg.width, size[1] / bg.height)
    if abs(s - 1) > .01:
        bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
        quad = [(x * s, y * s) for x, y in quad]
    W, H = bg.size
    po = Image.open(poster_path).convert("RGB")
    pw, ph = po.size
    # supersample the warp for clean edges
    k = 2
    big = [(x * k, y * k) for x, y in quad]
    c = coeffs(big, [(0, 0), (pw, 0), (pw, ph), (0, ph)])
    warped = po.transform((W * k, H * k), Image.PERSPECTIVE, c, Image.BICUBIC)
    mask = Image.new("L", (W * k, H * k), 0)
    ImageDraw.Draw(mask).polygon(big, fill=255)
    warped = warped.resize((W, H), Image.LANCZOS)
    mask = mask.resize((W, H), Image.LANCZOS)
    if blur:
        warped = warped.filter(ImageFilter.GaussianBlur(blur))

    a = np.asarray(warped).astype(float) / 255
    b = np.asarray(bg).astype(float) / 255
    m = np.asarray(mask).astype(float)[..., None] / 255

    # light: the scene's light level and colour around the panel
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    x0, x1, y0, y1 = int(max(min(xs) - 120, 0)), int(min(max(xs) + 120, W)), int(max(min(ys) - 120, 0)), int(min(max(ys) + 120, H))
    ring = b[y0:y1, x0:x1].reshape(-1, 3)
    tint = ring.mean(0) / max(ring.mean(), 1e-3)
    tint = 1 + (tint - 1) * .35  # a little of the scene's colour cast
    if mount == "glass":  # a backlit panel: stays bright, takes a little of the scene's colour
        level = light or 0.96
        a = a * level * tint
    else:  # paper on a wall: lit like the wall, with a soft falloff across the sheet
        level = light or float(np.clip(lum(ring).mean() / 0.55, .55, 1.05))
        a = a * level * tint
        yy, xx = np.mgrid[0:H, 0:W]
        cx, cy = np.mean(xs), np.mean(ys)
        fall = 1 - .10 * np.clip(np.hypot(xx - cx, yy - cy) / (max(xs) - min(xs) + 1), 0, 1.5)
        a = a * fall[..., None]
        # paper texture
        rng = np.random.default_rng(3)
        a = a * (1 + rng.normal(0, .012, a.shape[:2])[..., None])

    if glare and mount == "glass":  # a soft diagonal reflection on the glass
        yy, xx = np.mgrid[0:H, 0:W]
        cx, cy = np.mean(xs), np.mean(ys)
        wq = max(xs) - min(xs)
        band = np.exp(-(((xx - cx) * .8 + (yy - cy) * .6 + wq * .15) / (wq * .22)) ** 2)
        g = band[..., None] * glare
        a = 1 - (1 - a) * (1 - g)  # screen

    # a hairline shade at the edge so the sheet sits in its frame
    edge = np.asarray(mask.filter(ImageFilter.GaussianBlur(2))).astype(float)[..., None] / 255
    a = a * (0.82 + 0.18 * edge)
    grain = np.random.default_rng(7).normal(0, .008, a.shape)
    a = np.clip(a + grain, 0, 1)
    outa = b * (1 - m) + a * m
    Image.fromarray((outa * 255).round().astype(np.uint8)).save(out, quality=90)
    return out


def panel(poster_path, kind="kiosk", tone=1.0):
    """A freestanding street ad panel (city kiosk): graphite frame, the poster behind glass, two legs.
    Returns an RGBA image and the poster's quad inside it (for reference)."""
    po = Image.open(poster_path).convert("RGB")
    pw, ph = po.size
    f = 64  # frame width
    leg = 300 if kind == "kiosk" else 0
    w, h = pw + 2 * f, ph + 2 * f + leg
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # legs
    if leg:
        for lx in (f + 80, w - f - 80 - 70):
            d.rectangle([lx, ph + 2 * f - 10, lx + 70, h], fill=tuple(round(v * tone) for v in (36, 39, 38)) + (255,))
    # frame with a soft vertical sheen
    frame = Image.new("RGBA", (w, ph + 2 * f), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle([0, 0, w - 1, ph + 2 * f - 1], radius=36, fill=tuple(round(v * tone) for v in (44, 47, 46)) + (255,))
    sheen = np.linspace(1.18, .82, w)[None, :, None]
    fa = np.asarray(frame).astype(float)
    fa[..., :3] = np.clip(fa[..., :3] * sheen, 0, 255)
    frame = Image.fromarray(fa.astype(np.uint8))
    im.alpha_composite(frame, (0, 0))
    # inner lip
    d.rectangle([f - 10, f - 10, f + pw + 9, f + ph + 9], fill=(20, 22, 21, 255))
    im.paste(po, (f, f))
    return im


def place(bg_path, quad, obj, out, shadow=.45, light=1.0, glare=.12, crop=None, size=(1800, 1200), blur=.5):
    """Warp an RGBA object (e.g. a panel) onto quad (its outer box TL, TR, BR, BL) in a street photo, with a contact
    shadow, the scene's light and a glass reflection."""
    bg = Image.open(bg_path).convert("RGB")
    if crop:
        bg = bg.crop(crop)
        quad = [(x - crop[0], y - crop[1]) for x, y in quad]
    s = max(size[0] / bg.width, size[1] / bg.height)
    bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
    quad = [(x * s, y * s) for x, y in quad]
    if bg.size != size:  # centre-crop to the output size
        l, t = (bg.width - size[0]) // 2, (bg.height - size[1]) // 2
        bg = bg.crop((l, t, l + size[0], t + size[1]))
        quad = [(x - l, y - t) for x, y in quad]
    W, H = bg.size
    ow, oh = obj.size
    k = 2
    c = coeffs([(x * k, y * k) for x, y in quad], [(0, 0), (ow, 0), (ow, oh), (0, oh)])
    w = obj.transform((W * k, H * k), Image.PERSPECTIVE, c, Image.BICUBIC).resize((W, H), Image.LANCZOS)
    if blur:
        w = w.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(w).astype(float) / 255
    b = np.asarray(bg).astype(float) / 255
    # contact shadow: a soft dark ellipse at the foot
    if shadow:
        sh = Image.new("L", (W, H), 0)
        (x3, y3), (x4, y4) = quad[2], quad[3]
        cx, cy, rx = (x3 + x4) / 2, (y3 + y4) / 2, abs(x3 - x4) * .62
        ImageDraw.Draw(sh).ellipse([cx - rx, cy - rx * .07, cx + rx, cy + rx * .07], fill=255)
        sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(rx * .08))).astype(float)[..., None] / 255
        b = b * (1 - shadow * sh)
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    ring = b[int(max(min(ys), 0)):int(min(max(ys), H)), int(max(min(xs) - 200, 0)):int(min(max(xs) + 200, W))].reshape(-1, 3)
    tint = 1 + (ring.mean(0) / max(ring.mean(), 1e-3) - 1) * .3
    rgb = a[..., :3] * light * tint
    if glare:
        yy, xx = np.mgrid[0:H, 0:W]
        cx, cy, wq = np.mean(xs), np.mean(ys), max(xs) - min(xs)
        band = np.exp(-(((xx - cx) * .8 + (yy - cy) * .6 + wq * .12) / (wq * .2)) ** 2)
        rgb = 1 - (1 - rgb) * (1 - band[..., None] * glare)
    rgb = np.clip(rgb + np.random.default_rng(7).normal(0, .008, rgb.shape), 0, 1)
    al = a[..., 3:4]
    outa = b * (1 - al) + rgb * al
    Image.fromarray((outa * 255).round().astype(np.uint8)).save(out, quality=90)
    return out


SCENES = json.load(open(os.path.join(POST, "scenes.json"))) if os.path.exists(os.path.join(POST, "scenes.json")) else {}


def main(only=None):
    for name, sc in SCENES.items():
        if only and name not in only:
            continue
        bg = sc["bg"] if os.path.isabs(sc["bg"]) else os.path.join(POST, sc["bg"])
        if sc.get("mount") == "kiosk":
            place(bg, sc["quad"], panel(os.path.join(POST, sc["poster"]), tone=sc.get("tone", 1.0)), os.path.join(POST, name + ".jpg"),
                  sc.get("shadow", .45), sc.get("light", 1.0), sc.get("glare", .12), sc.get("crop"), size=(1456, 1224))
            print("wrote", name)
            continue
        composite(bg, sc["quad"], os.path.join(POST, sc["poster"]), os.path.join(POST, name + ".jpg"),
                  sc.get("mount", "glass"), sc.get("light"), sc.get("glare", .10), sc.get("blur", .6), sc.get("crop"), size=(1456, 1224))
        print("wrote", name)


if __name__ == "__main__":
    main(sys.argv[1:])
