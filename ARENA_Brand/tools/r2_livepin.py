"""R2 Live Pin: refined pin silhouettes (approved option 1 kept, silhouette pushed to be ownable without colour)
and the per-sport pin set (one base pin, a sport-specific inner glyph).

    python3 r2_livepin.py
"""
import json
import math
import os
import sys

import resvg_py

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_build as A  # noqa: E402
import build_logo as B  # noqa: E402
import letters as L  # noqa: E402
import r2_tokens as T  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "04_Directions", "R2", "D4_LivePin")
PINS = os.path.join(ROOT, "06_Brand_Elements", "icons", "pins_by_sport")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PINS, exist_ok=True)


def R(x, y, w, h, r=0, op="add"):
    d = {"shape": "rect", "x": x, "y": y, "w": w, "h": h, "op": op}
    if r:
        d["r"] = r
    return d


def C(cx, cy, r, op="add"):
    return {"shape": "circle", "cx": cx, "cy": cy, "r": r, "op": op}


def P(pts, op="add"):
    return {"shape": "polygon", "points": pts, "op": op}


def stadium_head_pin(cx=24, top=4, w=36, h=27, tip=46.5):
    """The 'stadium pin': the head is a stadium (discorectangle: two semicircles joined by straight sides), the
    geometry literally named after the arena, with straight tangent flanks running to the point."""
    r = h / 2
    cy = top + r
    # tangent from the tip to each end-circle (centres at cx +/- (w/2 - r))
    shapes = [R(cx - w / 2, top, w, h, r)]
    tans = []
    for sx in (-1, 1):
        ccx = cx + sx * (w / 2 - r)
        vx, vy = cx - ccx, tip - cy          # centre -> tip
        d = math.hypot(vx, vy)
        th = math.atan2(vy, vx)
        cands = [(ccx + r * math.cos(th + s * math.acos(r / d)), cy + r * math.sin(th + s * math.acos(r / d))) for s in (-1, 1)]
        tx, ty = min(cands, key=lambda q: q[0] * sx * -1)  # the outer tangent point (furthest out on this side)
        tans.append([tx, ty])
    # one flank polygon: left tangent point, the two end-circle centres, right tangent point, tip
    shapes.append(P([tans[0], [cx - (w / 2 - r), cy], [cx + (w / 2 - r), cy], tans[1], [cx, tip]]))
    return shapes, (cx, cy, w, h)


VARIANTS = {}
# A · refined original (round head), slot slightly larger, live dot tucked: continuity with the approved icon
VARIANTS["A_round"] = {
    "mark": L.pin_shapes(24, 20, 17, 46.5) + [R(11, 11.5, 26, 17, 8.5, "cut"), R(15.5, 16, 17, 8, 4)],
    "dot": (38.5, 7.5, 4.25), "note": "Approved option 1, refined: same round head, slot and live light."}
# B · stadium head: the head itself is a stadium seen from above; slot is the pitch inside it
_s, (_cx, _cy, _w, _h) = stadium_head_pin()
VARIANTS["B_stadium"] = {
    "mark": _s + [R(_cx - 12, _cy - 7, 24, 14, 7, "cut"), R(_cx - 7.5, _cy - 2.5, 15, 5, 2.5)],
    "dot": (40.5, 5.5, 4.25), "note": "The head becomes a stadium (bowl from above). Ownable in pure black."}
# C · stadium head, open slot: the slot is the whole bowl, cleaner at 16 px
VARIANTS["C_stadium_open"] = {
    "mark": _s + [R(_cx - 11, _cy - 6.5, 22, 13, 6.5, "cut")],
    "dot": (40.5, 5.5, 4.25), "note": "Stadium head with one open bowl: simplest, strongest at favicon size."}
GENERIC = L.pin_shapes(24, 20, 17, 46.5) + [C(24, 20, 7, "cut")]  # a generic map pin, for the B&W test only


def build(shapes, dot=None, halo=2.25):
    p = A.build_shapes(shapes, 48)
    d = None
    if dot:
        x, y, r = dot
        p = A.pathops.op(p, A.build_shapes([C(x, y, r + halo)], 48), A.pathops.PathOp.DIFFERENCE)
        d = A.build_shapes([C(x, y, r)], 48)
    return p, d


def svg_of(p, d, fill, dotc, bg=None, box=(0, 0, 48, 48), pad=0):
    x0, y0, w, h = box[0] - pad, box[1] - pad, box[2] + 2 * pad, box[3] + 2 * pad
    bgr = f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    dd = f'<path fill="{dotc}" d="{B.d_of(d)}"/>' if d is not None else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}">{bgr}'
            f'<path fill="{fill}" d="{B.d_of(p)}"/>{dd}</svg>')


def app_icon(p, d, size=1024):
    """Approved icon layout: night-green circle/tile, chalk pin, live-green dot."""
    inner = svg_of(p, d, T.CHALK, T.LIVE)
    inner = inner[inner.index(">") + 1:inner.rindex("</svg>")]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-14 -14 76 76" width="{size}" height="{size}">'
            f'<rect x="-14" y="-14" width="76" height="76" fill="{T.NIGHT}"/>{inner}</svg>')


def png(svg, path, w):
    open(path, "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w)))


# ---------------------------------------------------------------------------------------- sport glyphs (cuts)
def sport_glyph(sport, cx, cy):
    """Inner glyphs carved out of the pin head (negative space), sized for the stadium head's bowl (24 x 14)."""
    t = 1.6  # line weight of carved court markings
    g = []
    if sport == "football":  # pitch from above: outline, halfway line, centre circle
        g = [R(cx - 11, cy - 6.5, 22, 13, 2, "cut"), R(cx - 11 + t, cy - 6.5 + t, 22 - 2 * t, 13 - 2 * t, 1),
             R(cx - t / 2, cy - 6.5, t, 13, 0, "cut"), C(cx, cy, 3.4, "cut"), C(cx, cy, 3.4 - t)]
    elif sport == "basketball":  # half court: outline, key, arc
        g = [R(cx - 11, cy - 6.5, 22, 13, 2, "cut"), R(cx - 11 + t, cy - 6.5 + t, 22 - 2 * t, 13 - 2 * t, 1),
             R(cx - 11, cy - 3, 8, 6, 0, "cut"), R(cx - 11 + t, cy - 3 + t, 8 - 2 * t, 6 - 2 * t),
             {"shape": "arc", "cx": cx - 3, "cy": cy, "r": 5.2, "width": t, "start": -80, "end": 80, "op": "cut"}]
    elif sport == "tennis":  # court lines + net
        g = [R(cx - 11, cy - 6.5, 22, 13, 1, "cut"), R(cx - 11 + t, cy - 6.5 + t, 22 - 2 * t, 13 - 2 * t),
             R(cx - t / 2, cy - 6.5, t, 13, 0, "cut"), R(cx - 11, cy - t / 2, 22, t, 0, "cut")]
    elif sport == "volleyball":  # net with posts, ball above
        g = [R(cx - 10, cy - .5, 20, 2.2, 0, "cut"), R(cx - 10, cy - 3, t, 8.5, 0, "cut"), R(cx + 10 - t, cy - 3, t, 8.5, 0, "cut"),
             C(cx + 3.5, cy - 4.2, 2.3, "cut")]
    elif sport == "padel":  # court with glass-wall corners
        g = [R(cx - 11, cy - 6.5, 22, 13, 2, "cut"), R(cx - 11 + t, cy - 6.5 + t, 22 - 2 * t, 13 - 2 * t, 1),
             R(cx - t / 2, cy - 6.5, t, 13, 0, "cut"),
             R(cx - 11, cy - 6.5, 5, 13, 0, "cut"), R(cx + 6, cy - 6.5, 5, 13, 0, "cut"),
             R(cx - 11 + t, cy - 6.5 + t, 5 - t, 13 - 2 * t), R(cx + 6, cy - 6.5 + t, 5 - t, 13 - 2 * t)]
    elif sport == "track":  # running track: the bowl itself, two lanes
        g = [R(cx - 11, cy - 6.5, 22, 13, 6.5, "cut"), R(cx - 11 + t, cy - 6.5 + t, 22 - 2 * t, 13 - 2 * t, 6.5 - t),
             R(cx - 11 + 2 * t + .6, cy - 6.5 + 2 * t + .6, 22 - 4 * t - 1.2, 13 - 4 * t - 1.2, 6.5 - 2 * t, "cut"),
             R(cx - 11 + 3 * t + .6, cy - 6.5 + 3 * t + .6, 22 - 6 * t - 1.2, 13 - 6 * t - 1.2, 6.5 - 3 * t)]
    elif sport == "swimming":  # pool with lane lines
        g = [R(cx - 11, cy - 6.5, 22, 13, 2, "cut"), R(cx - 11 + t, cy - 6.5 + t, 22 - 2 * t, 13 - 2 * t, 1)] + \
            [R(cx - 8, cy - 3.8 + i * 3.8, 16, t * .8, .4, "cut") for i in range(3)]
    return g


SPORTS = [("football", "Football · 5-a-side"), ("basketball", "Basketball"), ("tennis", "Tennis"), ("volleyball", "Volleyball"),
          ("padel", "Padel"), ("track", "Track & field"), ("swimming", "Swimming")]


def main():
    res = {}
    for k, v in VARIANTS.items():
        p, d = build(v["mark"], v["dot"])
        for name, fill, dotc, bg in [("black", T.BLACK, T.BLACK, None), ("colour", T.NIGHT, T.LIVE, None)]:
            open(os.path.join(OUT, f"pin_{k}_{name}.svg"), "w").write(svg_of(p, d, fill, dotc, bg))
        s = app_icon(p, d)
        open(os.path.join(OUT, f"pin_{k}_appicon.svg"), "w").write(s)
        png(s, os.path.join(OUT, f"pin_{k}_appicon.png"), 1024)
        res[k] = v["note"]
    gp, _ = build(GENERIC)
    open(os.path.join(OUT, "generic_map_pin_black.svg"), "w").write(svg_of(gp, None, T.BLACK, T.BLACK))
    # per-sport pins on the chosen base (B stadium head), with the live light
    base = _s
    for sport, label in SPORTS:
        shapes = base + sport_glyph(sport, _cx, _cy)
        p, d = build(shapes, (40.5, 5.5, 4.25))
        for name, fill, dotc in [("night", T.NIGHT, T.LIVE), ("black", T.BLACK, T.BLACK)]:
            open(os.path.join(PINS, f"pin_{sport}_{name}.svg"), "w").write(svg_of(p, d, fill, dotc))
        s = app_icon(p, d, 512)
        open(os.path.join(PINS, f"pin_{sport}_tile.svg"), "w").write(s)
        png(s, os.path.join(PINS, f"pin_{sport}_tile.png"), 512)
    json.dump({"variants": res, "sports": SPORTS}, open(os.path.join(OUT, "variants.json"), "w"), indent=1)
    print("ok")


if __name__ == "__main__":
    main()
