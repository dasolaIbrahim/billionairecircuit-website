"""R2 motion for D3 Pixel Scoreboard: hand-written Lottie (bodymovin v5.7 schema) + static fallbacks.

Old-Android rules: shape layers only (rects), opacity + position only (opacity here; no position needed),
no masks / mattes / effects / expressions / blur / trim paths / gradients, integer pixel positions,
<= 40 layers, reveal <= 60 KB, pulse <= 10 KB.
Colours: green and black only. Lime #B8FF2C (the mark), ink #0B0D0E, bone #F2F5EE, unlit LED #1B1F21 (near-black).

Run:  python3 r2_motion.py      (writes into ../06_Brand_Elements/motion/)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel as PX

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '06_Brand_Elements', 'motion')
LIME, INK, BONE, UNLIT = '#B8FF2C', '#0B0D0E', '#F2F5EE', '#1B1F21'
W = H = 512
FPS = 30
C = 26            # one scoreboard pixel = 26 px at 512 (integer at DPR 1, 1.5, 2, 3)
OX, OY = 36, 36   # even offsets: cell edges stay on whole device pixels at DPR 1.5
# pin extents in cell units: x 1..15, y 0..17 (rows use PX.OY; live signal reaches row -1 -> y 0)
# cell x=1 starts at 62: the 15 x 17 cell box (signal included) is centred to the nearest even px


def rgb(h):
    h = h.lstrip('#')
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)] + [1]


# ---- geometry from pixel.py ------------------------------------------------------------------------
def cells_lit():
    """{y: [x,...]} lit cells of the live pose body (inner pin cut out); y includes PX.OY."""
    cut = set()
    for (x, y, w, h) in PX.INNER_PIN:
        for i in range(w):
            for j in range(h):
                cut.add((x + i, y + j))
    rows = {}
    for r, (a, b) in PX.PIN.items():
        rows[r + PX.OY] = [x for x in range(a, b + 1) if (x, r) not in cut]
    return rows


def cells_all():
    return {r + PX.OY: list(range(a, b + 1)) for r, (a, b) in PX.PIN.items()}


SIGNAL = [(x, y + PX.OY) for (x, y, w, h) in PX.POSES['live']['add']]   # (14,1) inner, (13,0),(15,0) outer
SIG_INNER = [c for c in SIGNAL if c[1] == 1]
SIG_OUTER = [c for c in SIGNAL if c[1] == 0]


def runs(xs):
    """contiguous runs of sorted x -> [(x0, n)]"""
    out = []
    for x in sorted(xs):
        if out and out[-1][0] + out[-1][1] == x:
            out[-1][1] += 1
        else:
            out.append([x, 1])
    return [tuple(r) for r in out]


# ---- lottie primitives ---------------------------------------------------------------------------
def st(v):
    return {"a": 0, "k": v}


def anim(keys):
    """keys: [(frame, value)], all hold keyframes = LED snaps on/off (no easing curves needed)."""
    k = []
    for i, (t, v) in enumerate(keys):
        e = {"t": t, "s": [v]}
        if i < len(keys) - 1:
            e["h"] = 1
        k.append(e)
    return {"a": 1, "k": k}


def rect(x, y, w, h):
    # x, y = top-left in px (integers); lottie rect position is the centre -> keep it integer
    assert w % 2 == 0 and h % 2 == 0
    return {"ty": "rc", "d": 1, "p": st([x + w // 2, y + h // 2]), "s": st([w, h]), "r": st(0)}


def fill(c, o=100):
    return {"ty": "fl", "c": st(rgb(c)), "o": st(o), "r": 1}


def gtr(o=None):
    return {"ty": "tr", "p": st([0, 0]), "a": st([0, 0]), "s": st([100, 100]), "r": st(0),
            "o": o if o is not None else st(100), "sk": st(0), "sa": st(0)}


def group(shapes, colour, o=None):
    return {"ty": "gr", "it": shapes + [fill(colour), gtr(o)]}


def layer(ind, name, shapes, op, o=None):
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": name, "sr": 1,
            "ks": {"o": o if o is not None else st(100), "r": st(0), "p": st([0, 0, 0]),
                   "a": st([0, 0, 0]), "s": st([100, 100, 100])},
            "ao": 0, "shapes": shapes, "ip": 0, "op": op, "st": 0, "bm": 0}


def comp(name, op, layers):
    for i, l in enumerate(layers, 1):
        l["ind"] = i
    return {"v": "5.7.4", "fr": FPS, "ip": 0, "op": op, "w": W, "h": H, "nm": name, "ddd": 0,
            "assets": [], "layers": layers, "markers": []}


def cx(x):
    return OX + x * C


def cy(y):
    return OY + y * C


def cell_rect(x, y, n=1, inset=0):
    return rect(cx(x) + inset, cy(y) + inset, n * C - 2 * inset, C - 2 * inset)


BLEED = 2   # px of overlap into an already-lit neighbour


def bled_rects(xs, y, litset):
    """Rects for the cells xs of row y. Separate groups that only touch edge-to-edge show hairline seams once a
    WebView scales the 512 comp to a fractional device size (seen at 320 css px @1.5x). So each rect overlaps its
    already-lit neighbours (the cell above, and the cell to the left) by BLEED px. Rows light top-down and L->R, so
    the overlap always lands on lime that is already on: invisible, and the outer silhouette never grows."""
    out = []
    for x0, n in runs(xs):
        # split the run where the cell above changes between lit / not lit
        segs = []
        for x in range(x0, x0 + n):
            up = (x, y - 1) in litset
            if segs and segs[-1][2] == up:
                segs[-1][1] += 1
            else:
                segs.append([x, 1, up])
        for i, (sx, sn, up) in enumerate(segs):
            left = BLEED if (sx - 1, y) in litset else 0
            top = BLEED if up else 0
            out.append(rect(cx(sx) - left, cy(y) - top, sn * C + left, C + top))
    return out


# ---- 1. reveal -----------------------------------------------------------------------------------
REVEAL_OP = 45   # 1.5 s at 30 fps


def light_frame(row, col, row_start):
    """scoreboard scan: rows start every 1.25 frames from frame 3; within a row 3 pixels per frame, L->R."""
    return 3 + round((row - 1) * 1.25) + (col - row_start) // 3


def reveal():
    lit = cells_lit()
    litset = {(x, y) for y, xs in lit.items() for x in xs}
    layers = []
    # signal on top: blink twice, then stays on (end frame = static live mark)
    sig_keys_inner = [(0, 0), (26, 100), (32, 0), (35, 100), (REVEAL_OP, 100)]
    sig_keys_outer = [(0, 0), (28, 100), (32, 0), (37, 100), (REVEAL_OP, 100)]
    layers.append(layer(0, "live signal", [
        group([cell_rect(x, y) for x, y in SIG_OUTER], LIME, anim(sig_keys_outer)),
        group([cell_rect(x, y) for x, y in SIG_INNER], LIME, anim(sig_keys_inner)),
    ], REVEAL_OP))
    # one layer per pin row; pixels that light on the same frame share a group (one opacity track)
    for y in sorted(lit, reverse=True):
        a = min(cells_all()[y])
        by_frame = {}
        for x in lit[y]:
            by_frame.setdefault(light_frame(y, x, a), []).append(x)
        groups = []
        for f, xs in sorted(by_frame.items()):
            # LED warm-up: 1 frame at 45 %, then full
            o = anim([(0, 0), (f - 1, 45), (f, 100), (REVEAL_OP, 100)])
            groups.append(group(bled_rects(xs, y, litset), LIME, o))
        layers.append(layer(0, f"row {y - PX.OY:02d}", groups, REVEAL_OP))
    # unlit LED board: every cell of the pin (inner pin included) as a dim LED, fades out once lit
    dim = []
    for y, xs in sorted(cells_all().items()):
        for x in xs:
            dim.append(cell_rect(x, y, 1, inset=2))
    layers.append(layer(0, "unlit LEDs", [group(dim, UNLIT)], REVEAL_OP,
                        o=anim([(0, 0), (1, 60), (2, 100), (24, 100), (30, 0), (REVEAL_OP, 0)])))
    # splash background (ink), so the file is self-contained on a launch screen
    layers.append(layer(0, "bg ink", [group([rect(0, 0, W, H)], INK)], REVEAL_OP))
    return comp("ARENA pixel scoreboard reveal", REVEAL_OP, layers)


# ---- 2. live pulse (1 s loop, transparent, mark in lime) ----------------------------------------
def pulse(colour=LIME):
    lit = cells_lit()
    op = 30
    sig = layer(0, "live signal", [
        group([cell_rect(x, y) for x, y in SIG_OUTER], colour, anim([(0, 0), (4, 100), (18, 0), (op, 0)])),
        group([cell_rect(x, y) for x, y in SIG_INNER], colour, anim([(0, 100), (18, 0), (op, 0)])),
    ], op)
    body = layer(0, "mark", [group([cell_rect(x0, y, n) for y, xs in sorted(lit.items())
                                    for x0, n in runs(xs)], colour)], op)
    return comp("ARENA pixel live pulse", op, [sig, body])


# ---- 3. static SVG ---------------------------------------------------------------------------------
def static_svg(bg, fg, sig, size=512):
    lit = cells_lit()
    r = [f'<rect x="{cx(x0)}" y="{cy(y)}" width="{n * C}" height="{C}"/>' for y, xs in sorted(lit.items())
         for x0, n in runs(xs)]
    s = [f'<rect x="{cx(x)}" y="{cy(y)}" width="{C}" height="{C}"/>' for x, y in SIGNAL]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {W} {H}" '
            f'shape-rendering="crispEdges"><title>ARENA Pixel Scoreboard, live</title>'
            f'<rect width="{W}" height="{H}" fill="{bg}"/><g fill="{fg}">{"".join(r)}</g>'
            f'<g fill="{sig}">{"".join(s)}</g></svg>')


def dump(obj, path):
    txt = json.dumps(obj, separators=(',', ':'))
    open(path, 'w').write(txt)
    return len(txt.encode())


def main():
    os.makedirs(OUT, exist_ok=True)
    rv, pl = reveal(), pulse()
    assert len(rv["layers"]) <= 40
    n1 = dump(rv, f'{OUT}/pixel_scoreboard_reveal.json')
    n2 = dump(pl, f'{OUT}/pixel_live_pulse.json')
    assert n1 <= 60 * 1024, n1
    assert n2 <= 10 * 1024, n2
    print(f'reveal {n1} B, {len(rv["layers"])} layers, {rv["op"]} frames; pulse {n2} B')
    import resvg_py
    for tag, bg, fg, sig in [('dark', INK, LIME, LIME), ('bone', BONE, INK, INK)]:
        svg = static_svg(bg, fg, sig)
        open(f'{OUT}/pixel_scoreboard_static_{tag}.svg', 'w').write(svg)
        for px in (512, 1024):
            png = bytes(resvg_py.svg_to_bytes(svg_string=svg, width=px))
            open(f'{OUT}/pixel_scoreboard_static_{tag}_{px}.png', 'wb').write(png)
    print('static fallbacks written')


if __name__ == '__main__':
    main()
