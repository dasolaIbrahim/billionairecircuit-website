"""R2 symbols: Convergence Crest (horizontal bracket, no shield), Centre Light (green), Pixel Scoreboard (new
status poses). Writes SVG/PNG into 04_Directions/R2/.

    python3 r2_symbols.py
"""
import os
import sys

import pathops
import resvg_py

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_build as A  # noqa: E402
import build_logo as B  # noqa: E402
import pixel as PX  # noqa: E402
import r2_tokens as T  # noqa: E402
from r2_type import font, glyphs, save, shift  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "04_Directions", "R2")


def S(a, b, w=4.6):
    return {"shape": "stroke", "a": a, "b": b, "w": w, "extend": w / 2}


def png(svgpath, out, w, bg=None):
    s = open(svgpath).read()
    open(out, "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=s, width=w, **({"background": bg} if bg else {}))))


def tile(layers, bg, path, size=1024, pad=12, radius=0):
    allp = pathops.Path()
    for p, _ in layers:
        allp = pathops.op(allp, p, pathops.PathOp.UNION)
    x0, y0, x1, y1 = allp.bounds
    side = max(x1 - x0, y1 - y0) + 2 * pad
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    body = "".join(f'<path fill="{c}" d="{B.d_of(p)}"/>' for p, c in layers)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx-side/2:.2f} {cy-side/2:.2f} {side:.2f} {side:.2f}" width="{size}" height="{size}">'
         f'<rect x="{cx-side/2:.2f}" y="{cy-side/2:.2f}" width="{side:.2f}" height="{side:.2f}" rx="{radius}" fill="{bg}"/>{body}</svg>')
    open(path, "w").write(s)
    open(path.replace(".svg", ".png"), "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=s, width=size)))


# ------------------------------------------------------------------------------------------------ crest
def crest():
    out = os.path.join(ROOT, "D5_ConvergenceCrest")
    w = 5.2
    lines = [S([4, 8], [16, 8]), S([4, 18], [16, 18]), S([4, 30], [16, 30]), S([4, 40], [16, 40]),   # four entrants
             S([16, 8], [16, 18]), S([16, 30], [16, 40]),                                              # pairs meet
             S([16, 13], [28, 13]), S([16, 35], [28, 35]),                                             # two semi-finalists
             S([28, 13], [28, 35]),                                                                    # they meet
             S([28, 24], [37, 24])]                                                                    # the final
    bracket = A.build_shapes(lines, 48)
    winner = A.build_shapes([{"shape": "circle", "cx": 42, "cy": 24, "r": 5}], 48)
    save(os.path.join(out, "bracket_black.svg"), [(bracket, T.BLACK), (winner, T.BLACK)])
    save(os.path.join(out, "bracket_colour.svg"), [(bracket, T.NIGHT), (winner, T.LIVE)])
    save(os.path.join(out, "bracket_reversed.svg"), [(bracket, T.CHALK), (winner, T.LIVE)])
    # contained version: a rounded tile (not a shield), so status dots on the bracket sit on a field
    tile([(bracket, T.CHALK), (winner, T.LIVE)], T.NIGHT, os.path.join(out, "contained_night.svg"), radius=11)
    tile([(bracket, T.LIVE), (winner, T.CHALK)], T.BLACK, os.path.join(out, "contained_black.svg"), radius=11)
    # lockup: ARENA on top of the contained mark (team asked for the name at the top, not the bottom)
    arch = font("Archivo", wght=900, wdth=125)
    word, _ = glyphs(arch, "ARENA", 20)
    wx0, wy0, wx1, wy1 = word.bounds
    sc = 40 / (wx1 - wx0)
    word = shift(word, 4 - wx0 * sc, -5 - wy1 * sc, sc)
    box = A.build_shapes([{"shape": "rect", "x": 0, "y": 2, "w": 48, "h": 48, "r": 11}], 48)
    # the mark sits inside a safe area of ~70% of the tile (about 15% padding each side), centred on its ink box
    both = A.union(bracket, winner)
    bx0, by0, bx1, by1 = both.bounds
    sc = (48 * .70) / max(bx1 - bx0, by1 - by0)
    dx, dy = 24 - (bx0 + bx1) / 2 * sc, 26 - (by0 + by1) / 2 * sc
    save(os.path.join(out, "lockup_name_on_top.svg"), [(word, T.BLACK), (box, T.NIGHT), (shift(bracket, dx, dy, sc), T.CHALK), (shift(winner, dx, dy, sc), T.LIVE)])
    # with live status dots on the match nodes (shows why the contained version exists)
    for f in ["bracket_black", "bracket_colour"]:
        png(os.path.join(out, f + ".svg"), os.path.join(out, f + ".png"), 512)


# ------------------------------------------------------------------------------------------------ centre light
def centre_light():
    out = os.path.join(ROOT, "D7_CentreLight")
    ring = A.build_shapes([{"shape": "ring", "cx": 24, "cy": 24, "r": 21.5, "width": 10},
                           {"shape": "rect", "x": 21, "y": 0, "w": 6, "h": 48, "op": "cut"}], 48)
    spot = A.build_shapes([{"shape": "circle", "cx": 24, "cy": 24, "r": 5}], 48)
    save(os.path.join(out, "mark_black.svg"), [(ring, T.BLACK), (spot, T.BLACK)])
    save(os.path.join(out, "mark_colour.svg"), [(ring, T.NIGHT), (spot, T.LIVE)])
    tile([(ring, T.CHALK), (spot, T.LIVE)], T.NIGHT, os.path.join(out, "appicon_night.svg"), pad=14)   # approved option 1, recoloured
    tile([(ring, T.CHALK), (spot, T.LIVE)], T.BLACK, os.path.join(out, "appicon_black.svg"), pad=14)
    arch = font("Archivo", wght=900, wdth=125)
    word, _ = glyphs(arch, "ARENA", 20)
    wx0, wy0, wx1, wy1 = word.bounds
    sc = 22 / (wy1 - wy0)
    word = shift(word, 58 - wx0 * sc, 24 + (wy1 - wy0) * sc / 2 - wy1 * sc, sc)
    save(os.path.join(out, "lockup.svg"), [(ring, T.NIGHT), (spot, T.LIVE), (word, T.BLACK)])
    # 7.2 Solid (inner band thickened to match the outer, 5.6 each, for balance): the pitch's centre seen as a disc, with the centre circle and halfway line carved as painted lines
    disc = A.build_shapes([{"shape": "circle", "cx": 24, "cy": 24, "r": 22},
                           {"shape": "ring", "cx": 24, "cy": 24, "r": 14.6, "width": 3.6, "op": "cut"},
                           {"shape": "rect", "x": 22.2, "y": 0, "w": 3.6, "h": 48, "op": "cut"},
                           {"shape": "circle", "cx": 24, "cy": 24, "r": 7.2, "op": "cut"}], 48)
    spot2 = A.build_shapes([{"shape": "circle", "cx": 24, "cy": 24, "r": 5}], 48)
    save(os.path.join(out, "solid_mark_black.svg"), [(disc, T.BLACK), (spot2, T.BLACK)])
    save(os.path.join(out, "solid_mark_colour.svg"), [(disc, T.NIGHT), (spot2, T.LIVE)])
    tile([(disc, T.CHALK), (spot2, T.LIVE)], T.NIGHT, os.path.join(out, "solid_appicon_night.svg"), pad=14)
    save(os.path.join(out, "solid_lockup.svg"), [(disc, T.NIGHT), (spot2, T.LIVE), (word, T.BLACK)])


# ------------------------------------------------------------------------------------------------ pixel
PIXEL_STATUS = [  # status key -> pose geometry, colour
    ("available", "idle", "#B8FF2C"), ("live", "live", "#B8FF2C"), ("booked", "happy", "#B8FF2C"),
    ("full", "full", T.FULL), ("ask", "ask", T.STONE), ("closed", "sleep", T.CLOSED)]


def pixel():
    out = os.path.join(ROOT, "D3_PixelScoreboard")
    os.makedirs(out, exist_ok=True)
    PX.POSES["full"] = {"cut": [(4, 6, 2, 3), (7, 5, 2, 4), (10, 4, 2, 5)], "add": [], "note": "full: capacity bars"}
    for key, pose, col in PIXEL_STATUS:
        s, a = PX.pose(pose)
        body, acc = A.build_shapes(s, 48), (A.build_shapes(a, 48) if key != "closed" else A.pathops.Path())
        save(os.path.join(out, f"pose_{key}.svg"), [(body, col), (acc, "#B8FF2C")], box=(0, -1, 48, 49))
    s, a = PX.pose("idle")
    tile([(A.build_shapes(s, 48), "#B8FF2C")], "#0B0D0E", os.path.join(out, "appicon.svg"), pad=14, radius=0)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "D5_ConvergenceCrest"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "D7_CentreLight"), exist_ok=True)
    crest(); centre_light(); pixel()
    print("ok")
