"""R2 letterforms: Court Lines (new A), Match Day (lowercase a options, full stop on/off), Pin in the A
(options 1/3/4/5, different pins per A, optical alignment). Writes SVGs to 04_Directions/R2/.

    python3 r2_type.py
"""
import json
import math
import os
import sys

import pathops
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_build as A  # noqa: E402
import build_logo as B  # noqa: E402
import fonts as F  # noqa: E402
import letters as L  # noqa: E402
import r2_livepin as LP  # noqa: E402
import r2_tokens as T  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "04_Directions", "R2")


def save(path, layers, box=None, pad=0):
    """layers: [(pathops.Path, colour)]"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    allp = pathops.Path()
    for p, _ in layers:
        allp = pathops.op(allp, p, pathops.PathOp.UNION)
    x0, y0, x1, y1 = box or allp.bounds
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    body = "".join(f'<path fill="{c}" d="{B.d_of(p)}"/>' for p, c in layers if p.bounds != (0, 0, 0, 0))
    open(path, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-pad:.2f} {y0-pad:.2f} {w:.2f} {h:.2f}">{body}</svg>\n')


def shift(p, dx, dy=0, s=1.0):
    return A.xform(p, (s, 0, 0, s, dx, dy))


# ------------------------------------------------------------------------------------------------ fonts
def font(fam, **axes):
    info = F.fetch(fam, A.FONTS)
    for p in info["files"]:
        f = TTFont(p)
        if "fvar" in f:
            ax = {a.axisTag: a for a in f["fvar"].axes}
            loc = {t: max(ax[t].minValue, min(ax[t].maxValue, v)) for t, v in axes.items() if t in ax}
            for t, a in ax.items():
                loc.setdefault(t, a.defaultValue)
            return instancer.instantiateVariableFont(f, loc)
    return F.load(info, axes.get("wght", 400))


def glyphs(f, text, tracking=0):
    t = F.set_text(f, text, tracking)
    p = pathops.Path()
    t["pen"].replay(TransformPen(p.getPen(), (1, 0, 0, -1, 0, 0)))
    return pathops.simplify(p), t


def xheight(f):
    return getattr(f["OS/2"], "sxHeight", 0) or f["head"].unitsPerEm * .5


def compose(parts, gap_em=0.02):
    """parts: [(fontObj, text, scale)] set side by side on one baseline; each part scaled to a common x-height."""
    out, x = pathops.Path(), 0
    for f, text, sc in parts:
        p, t = glyphs(f, text)
        x0, _, x1, _ = p.bounds
        out = pathops.op(out, shift(p, x - x0 * sc, 0, sc), pathops.PathOp.UNION)
        x += (x1 - x0) * sc + gap_em * 1000
    return pathops.simplify(out)


def dot_after(word, size_ratio=0.22, colour_path=True):
    x0, y0, x1, y1 = word.bounds
    s = (y1 - y0) * size_ratio if y1 - y0 else 100
    d = A.build_shapes([{"shape": "rect", "x": x1 + s * .35, "y": -s, "w": s, "h": s}], 48)
    return d


# ------------------------------------------------------------------------------------------------ Match Day
def match_day():
    out = os.path.join(ROOT, "D2_MatchDay")
    syne = font("Syne", wght=800)
    arch = font("Archivo", wght=900, wdth=125)
    anyb = font("Anybody", wght=900, wdth=150)
    xs, xa = xheight(syne), xheight(arch)
    opts = {
        "M1_syne_archivo_a": ("Syne with a double-storey a", compose([(arch, "a", xs / xa), (syne, "ren", 1), (arch, "a", xs / xa)], 0.0)),
        "M2_archivo_expanded": ("Archivo Expanded Black, all lowercase", glyphs(arch, "arena", -10)[0]),
        "M3_anybody_expanded": ("Anybody Expanded Black, all lowercase", glyphs(anyb, "arena", -10)[0]),
        "M4_syne_caps": ("Syne ExtraBold in capitals", glyphs(syne, "ARENA", 0)[0]),
    }
    meta = {}
    for k, (label, w) in opts.items():
        d = dot_after(w)
        save(os.path.join(out, f"{k}.svg"), [(w, T.BLACK)])
        save(os.path.join(out, f"{k}_dot.svg"), [(w, T.BLACK), (d, T.PITCH)])
        save(os.path.join(out, f"{k}_reversed_dot.svg"), [(w, T.CHALK), (d, T.LIVE)])
        meta[k] = label
    # recommended (M2) with the stadium pin carved in both a's bowls
    w = opts["M2_archivo_expanded"][1]
    wp = A.pin_counters(w, select=lambda b: b[2] < w.bounds[0] + (w.bounds[2] - w.bounds[0]) * .2 or b[0] > w.bounds[2] - (w.bounds[2] - w.bounds[0]) * .2,
                        style="enclosed", head=0.40, lift=0.14)
    save(os.path.join(out, "M2_archivo_expanded_pin.svg"), [(wp, T.BLACK)])
    save(os.path.join(out, "M2_archivo_expanded_pin_dot.svg"), [(wp, T.BLACK), (dot_after(wp), T.PITCH)])
    meta["M2_archivo_expanded_pin"] = "Archivo Expanded with a pin in each a"
    json.dump(meta, open(os.path.join(out, "options.json"), "w"), indent=1)


# ------------------------------------------------------------------------------------------------ Court Lines
def court_lines():
    out = os.path.join(ROOT, "D1_CourtLines")
    fa = lambda x: L.d1_A(x, top=28, base=84)  # round-1 sketch option 4: narrow flat top, wide base
    g, _ = L.word([fa, L.d1_R, lambda x: L.d1_E(x, float_bar=None), L.d1_N, fa], [5, 11, 15, 8])
    word = A.build_shapes(g, 100)
    bar = A.build_shapes([dict(L.d1_E(5 + 84 + 11 + 68)[0][-1])], 100)
    save(os.path.join(out, "wordmark.svg"), [(word, T.BLACK), (bar, T.PITCH)])
    save(os.path.join(out, "wordmark_reversed.svg"), [(word, T.CHALK), (bar, T.LIVE)])
    a = A.build_shapes([{"shape": "group", "items": fa(0)[0]}], 100)
    save(os.path.join(out, "A.svg"), [(a, T.BLACK)])


# ------------------------------------------------------------------------------------------------ Pin in the A
S6 = 21.0


def arch_A(x, w=80, counter="stadium_pin", over=2.5):
    """Heavy arch A. `over`: optical overshoot of the round top above the cap line (so the A's don't look shorter
    than the flat-topped R E N). Counters: stadium_pin (the new Live Pin), round_pin (the R1 raindrop),
    apex_live (an upward point, so it reads as an A, holding the live light), o_live (R1 circle + light)."""
    r = w / 2
    cy = r - over
    shapes = [{"shape": "rect", "x": x, "y": cy, "w": w, "h": 100 - cy}, {"shape": "circle", "cx": x + r, "cy": cy, "r": r}]
    acc = []
    cr = r - S6
    cx = x + r
    if counter == "round_pin":
        rr = min(cr - 3, 14.5)  # keep the raindrop's proportions on wide A's
        shapes.append({"shape": "group", "op": "cut", "items": L.pin_shapes(cx, 66 - rr * 2.25, rr, 66)})
    elif counter == "stadium_pin":
        hw, hh = 2 * cr - 3, cr * 1.18
        ps, _ = LP.stadium_head_pin(cx=cx, top=cy - hh * .62, w=hw, h=hh, tip=67)
        shapes.append({"shape": "group", "op": "cut", "items": ps})
    elif counter == "apex_live":
        # inverted pin: point up (the A's apex), round below; the live light sits in its round end
        top, rr = cy - cr * .95, cr - 2.5
        ccy = 66 - rr
        l, rt = L.tangent_pin(0, 0, rr, ccy - top)
        pts = [[cx - l[0] * -1, ccy - l[1]], [cx + rt[0], ccy - rt[1]], [cx, top]]
        shapes.append({"shape": "group", "op": "cut", "items": [{"shape": "circle", "cx": cx, "cy": ccy, "r": rr}, {"shape": "polygon", "points": pts}]})
        acc.append({"shape": "circle", "cx": cx, "cy": ccy, "r": rr * .46})
    elif counter == "o_live":
        shapes.append({"shape": "circle", "cx": cx, "cy": cy + 2, "r": cr, "op": "cut"})
        acc.append({"shape": "circle", "cx": cx, "cy": cy + 2, "r": cr * .42})
    shapes.append({"shape": "rect", "x": x + S6, "y": 84, "w": w - 2 * S6, "h": 20, "op": "cut"})
    return shapes, acc, w


def pin_in_a():
    out = os.path.join(ROOT, "D6_PinInTheA")
    opts = {  # round-1 shortlist 1, 3, 4, 5 (widths 72 / 80 / 80 / 88); first and last A now always differ
        "opt1": (72, "stadium_pin", "apex_live", "Narrow A's. First A: the stadium pin. Last A: an upward point holding the live light."),
        "opt3": (80, "stadium_pin", "round_pin", "First A: the stadium pin. Last A: the round pin from round 1."),
        "opt4": (80, "stadium_pin", "apex_live", "Round-1 favourite, fixed: the last A now has an apex and a crossbar, so it reads as an A."),
        "opt5": (88, "round_pin", "apex_live", "Wide A's. First A: the round pin. Last A: apex with the live light."),
    }
    meta = {}
    for k, (w, c1, c2, note) in opts.items():
        acc_all = []
        fa = lambda x, c=c1: arch_A(x, w, c)
        la = lambda x, c=c2: arch_A(x, w, c)
        groups, x = [], 0
        for i, f in enumerate([fa, L.d5_R, L.d5_E, L.d5_N, la]):
            res = f(x)
            if len(res) == 3:
                s, acc, wd = res
                acc_all += acc
            else:
                s, wd = res
            groups.append({"shape": "group", "items": s})
            x += wd + [6, 8, 9, 6, 0][i]
        word = A.build_shapes(groups, 100)
        acc = A.build_shapes(acc_all, 100) if acc_all else pathops.Path()
        save(os.path.join(out, f"{k}.svg"), [(word, T.BLACK), (acc, T.PITCH)])
        save(os.path.join(out, f"{k}_reversed.svg"), [(word, T.CHALK), (acc, T.LIVE)])
        # extractable first A (the app icon)
        s, a1, _ = fa(0)
        save(os.path.join(out, f"{k}_firstA.svg"), [(A.build_shapes(s, 100), T.BLACK)])
        s2, a2, _ = la(0)
        save(os.path.join(out, f"{k}_lastA.svg"), [(A.build_shapes(s2, 100), T.BLACK), (A.build_shapes(a2, 100) if a2 else pathops.Path(), T.PITCH)])
        meta[k] = {"width": w, "first": c1, "last": c2, "note": note}
    json.dump(meta, open(os.path.join(out, "options.json"), "w"), indent=1)


if __name__ == "__main__":
    match_day(); court_lines(); pin_in_a()
    print("ok")
