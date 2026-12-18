"""R2 thumbnail sweeps (black only, unlabelled), as in round 1's sketch stage.

    python3 r2_sketches.py
"""
import itertools
import os
import subprocess
import sys

import resvg_py

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_build as A  # noqa: E402
import build_logo as B  # noqa: E402
import letters as L  # noqa: E402
import r2_livepin as LP  # noqa: E402
import r2_type as RT  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03_Sketches", "R2")
TMP = os.path.join(OUT, "_tiles")
os.makedirs(TMP, exist_ok=True)


def tile(p, name, box=None, w=200, h=None):
    x0, y0, x1, y1 = box or p.bounds
    pad = max(x1 - x0, y1 - y0) * .12
    s = B.svg(B.d_of(p), (x0, y0, x1, y1), pad=pad)
    f = os.path.join(TMP, name + ".png")
    open(f, "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=s, width=w, background="#ffffff")))
    if h:
        subprocess.run(["convert", f, "-gravity", "center", "-background", "#ffffff", "-extent", f"{w}x{h}", f])
    return f


def sheet(name, files, cols):
    subprocess.run(["montage", *files, "-tile", f"{cols}x", "-geometry", "+10+10", "-background", "#f3efe7",
                    os.path.join(OUT, f"{name}_contact_sheet.png")], check=True)
    return len(files)


def pins():
    fs = []
    for w, h, tip, slot in itertools.product([30, 34, 38], [22, 26, 30], [44, 47], ["pitch", "open", "ring"]):
        shapes, (cx, cy, ww, hh) = LP.stadium_head_pin(w=w, h=h, tip=tip)
        if slot == "pitch":
            shapes += [LP.R(cx - w / 3, cy - h / 4, 2 * w / 3, h / 2, h / 4, "cut"), LP.R(cx - w / 5, cy - h / 12, 2 * w / 5, h / 6, h / 12)]
        elif slot == "open":
            shapes += [LP.R(cx - w / 3, cy - h / 4, 2 * w / 3, h / 2, h / 4, "cut")]
        else:
            shapes += [LP.C(cx, cy, h / 4, "cut")]
        p = A.build_shapes(shapes, 48)
        fs.append(tile(p, f"pin_{w}_{h}_{tip}_{slot}", (0, 0, 48, 48)))
    return sheet("LivePin_silhouettes", fs, 9)


def brackets():
    fs = []
    for wd, gap, dot, orient in itertools.product([3.5, 4.6, 5.6], [8, 10, 12], [0, 4, 5.5], ["lr", "tb"]):
        y = [24 - 1.6 * gap, 24 - .6 * gap, 24 + .6 * gap, 24 + 1.6 * gap]
        st = lambda a, b: {"shape": "stroke", "a": a, "b": b, "w": wd, "extend": wd / 2}
        s = [st([4, y[0]], [16, y[0]]), st([4, y[1]], [16, y[1]]), st([4, y[2]], [16, y[2]]), st([4, y[3]], [16, y[3]]),
             st([16, y[0]], [16, y[1]]), st([16, y[2]], [16, y[3]]), st([16, (y[0] + y[1]) / 2], [28, (y[0] + y[1]) / 2]),
             st([16, (y[2] + y[3]) / 2], [28, (y[2] + y[3]) / 2]), st([28, (y[0] + y[1]) / 2], [28, (y[2] + y[3]) / 2]),
             st([28, 24], [38 if dot else 44, 24])]
        if dot:
            s.append({"shape": "circle", "cx": 38 + dot, "cy": 24, "r": dot})
        if orient == "tb":
            s = [{"shape": "group", "items": s, "rotate": 90, "about": [24, 24]}]
        fs.append(tile(A.build_shapes(s, 48), f"br_{wd}_{gap}_{dot}_{orient}", (0, 0, 48, 48)))
    return sheet("ConvergenceCrest_brackets", fs, 9)


def match_day():
    fs = []
    faces = [("Archivo", {"wght": 900, "wdth": 125}), ("Archivo", {"wght": 800, "wdth": 112}), ("Archivo", {"wght": 900, "wdth": 100}),
             ("Anybody", {"wght": 900, "wdth": 150}), ("Anybody", {"wght": 800, "wdth": 125}), ("Syne", {"wght": 800}),
             ("Familjen Grotesk", {"wght": 700}), ("Bricolage Grotesque", {"wght": 800}), ("Unbounded", {"wght": 800})]
    for fam, ax in faces:
        f = RT.font(fam, **ax)
        for text in ("arena", "ARENA"):
            p, _ = RT.glyphs(f, text, -10)
            fs.append(tile(p, f"md_{fam}_{ax.get('wdth', 0)}_{ax['wght']}_{text}", w=420, h=120))
    return sheet("MatchDay_type", fs, 4)


def pin_in_a():
    fs = []
    for wd, c in itertools.product([72, 80, 88], ["stadium_pin", "round_pin", "apex_live", "o_live"]):
        s, acc, _ = RT.arch_A(0, wd, c)
        p = A.build_shapes(s, 100)
        fs.append(tile(p, f"a_{wd}_{c}", (0, -5, 100, 100)))
    return sheet("PinInTheA_counters", fs, 6)


if __name__ == "__main__":
    print(pins(), brackets(), match_day(), pin_in_a())
