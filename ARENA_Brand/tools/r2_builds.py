"""R2 lead options as full make-logo builds (recipe -> arena_build -> mark, wordmark, lockups, construction drawing,
build.json), so make-logo's check_logo.py and logo_book.py run on them exactly as in round 1.

    python3 r2_builds.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_build as A  # noqa: E402
import build_logo as B  # noqa: E402
import letters as L  # noqa: E402
import pixel as PX  # noqa: E402
import r2_livepin as LP  # noqa: E402
import r2_tokens as T  # noqa: E402
import r2_type as RT  # noqa: E402
from directions import scale_shapes  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "04_Directions", "R2", "builds")
PAL = {"ink": T.BLACK, "paper": T.CHALK, "accent": T.NIGHT, "neutral": T.PITCH, "tint": T.MINT}
WORD = {"text": "ARENA", "font": "Archivo", "weight": 800, "axes": {"wght": 800, "wdth": 125}, "tracking": 30}
# The final Live Pin wordmark is set in Sora ExtraBold (the brand typeface from the final edition on)
WORD_SORA = {"text": "ARENA", "font": "Sora", "weight": 800, "axes": {"wght": 800}, "tracking": 40}


def centred(shapes, w, h, cap=40, grid=48):
    sc = cap / max(w, h)
    return [{"shape": "group", "items": scale_shapes(shapes, sc, (grid - w * sc) / 2, (grid - h * sc) / 2 - .5)}]


def path_shape(p, cap=40, grid=48):
    x0, y0, x1, y1 = p.bounds
    sc = cap / max(x1 - x0, y1 - y0)
    q = A.xform(p, (sc, 0, 0, sc, (grid - (x1 - x0) * sc) / 2 - x0 * sc, (grid - (y1 - y0) * sc) / 2 - y0 * sc))
    return {"shape": "path", "d": B.d_of(q)}


SPECS = {}

# 1.1 Court Lines
fa = lambda x: L.d1_A(x, top=28, base=84)
g1, _ = L.word([fa, L.d1_R, lambda x: L.d1_E(x, float_bar=None), L.d1_N, fa], [5, 11, 15, 8])
SPECS["D1_CourtLines_1.1"] = {"name": "ARENA", "title": "1.1 Court Lines", "kind": "wordmark",
    "idea": "ARENA drawn in court lines. The A is the painted shape under the hoop, and the E's middle arm is a lane line.",
    "grid": 48, "mark": centred(fa(0)[0], 84, 100),
    "wordmark_shapes": {"grid": 100, "cap": 100, "shapes": g1, "accent": [dict(L.d1_E(5 + 84 + 11 + 68)[0][-1])]},
    "lockup": {"mode": "word"}, "palette": dict(PAL, accent=T.NIGHT)}

# 2.2 Match Day (Archivo Expanded Black, lowercase), mark = its double-storey a
arch = RT.font("Archivo", wght=900, wdth=125)
SPECS["D2_MatchDay_2.2"] = {"name": "ARENA", "title": "2.2 Match Day", "kind": "wordmark",
    "idea": "ARENA set big and wide like a match-day poster, in heavy lowercase with a proper two-storey a, and a green full stop: game on.",
    "grid": 48, "mark": [path_shape(RT.glyphs(arch, "a")[0], cap=36)],
    "wordmark": {"text": "arena", "font": "Archivo", "weight": 900, "axes": {"wght": 900, "wdth": 125}, "tracking": -10,
                 "dot": True, "dot_size": 0.167},  # the square green full stop: the only Match Day option kept (2.2 with full stop)
    "lockup": {"mode": "word"}, "palette": dict(PAL), "colour_accent": T.PITCH}

# 3.1 Pixel Scoreboard
_s, _a = PX.pose("idle")
SPECS["D3_PixelScoreboard_3.1"] = {"name": "ARENA", "title": "3.1 Pixel Scoreboard", "kind": "symbol",
    "idea": "A map pin made of scoreboard pixels. Its face is a tiny pin, and it changes face for each status in the app.",
    "grid": 48, "mark": _s,
    "wordmark": {"text": "arena", "font": "Familjen Grotesk", "weight": 700, "tracking": -30},
    "lockup": {"mark_scale": 1.9, "gap": 0.7}, "palette": dict(PAL, accent="#B8FF2C")}

# 4.2 Live Pin, stadium head
_p, (_cx, _cy, _w, _h) = LP.stadium_head_pin()
SPECS["D4_LivePin_4.2"] = {"name": "ARENA", "title": "4.2 Live Pin", "kind": "symbol",
    "idea": "There's a game near you and it's on now. The pin's head is a stadium with the pitch inside, and the live light sits at its shoulder.",
    "grid": 48, "mark": _p + [LP.R(_cx - 12, _cy - 7, 24, 14, 7, "cut"), LP.R(_cx - 7.5, _cy - 2.5, 15, 5, 2.5)],
    "accent": [{"shape": "circle", "cx": 40.5, "cy": 5.5, "r": 4.25}], "accent_halo": 2.25,
    "wordmark": WORD_SORA, "lockup": {"mark_scale": 1.75, "gap": 0.55}, "palette": dict(PAL)}

# 5.1 Convergence Crest (bracket)
w = 5.2
SPECS["D5_ConvergenceCrest_5.1"] = {"name": "ARENA", "title": "5.1 Convergence Crest", "kind": "symbol",
    "idea": "A tournament bracket that reads left to right. Four teams play two semi-finals, and the winner lights up green.",
    "grid": 48,
    "mark": [{"shape": "stroke", "a": a, "b": b, "w": w, "extend": w / 2} for a, b in
             [([4, 8], [16, 8]), ([4, 18], [16, 18]), ([4, 30], [16, 30]), ([4, 40], [16, 40]), ([16, 8], [16, 18]), ([16, 30], [16, 40]),
              ([16, 13], [28, 13]), ([16, 35], [28, 35]), ([28, 13], [28, 35]), ([28, 24], [37, 24])]],
    "accent": [{"shape": "circle", "cx": 42, "cy": 24, "r": 5}],
    "keylines": [{"shape": "keyline", "a": [0, 24], "b": [48, 24]}],
    "wordmark": WORD, "lockup": {"mark_scale": 1.7, "gap": 0.6}, "palette": dict(PAL)}

# 6.4 Pin in the A
groups, x, acc_all = [], 0, []
for i, f in enumerate([lambda x: RT.arch_A(x, 80, "stadium_pin"), L.d5_R, L.d5_E, L.d5_N, lambda x: RT.arch_A(x, 80, "apex_live")]):
    res = f(x)
    if len(res) == 3:
        s, acc, wd = res
        acc_all += acc
    else:
        s, wd = res
    groups.append({"shape": "group", "items": s})
    x += wd + [6, 8, 9, 6, 0][i]
fs, _, _ = RT.arch_A(0, 80, "stadium_pin")
SPECS["D6_PinInTheA_6.4"] = {"name": "ARENA", "title": "6.4 Pin in the A", "kind": "integrated",
    "idea": "The first A holds a map pin to find a game. The last A points up and holds the live light to show it's on.",
    "grid": 48, "mark": centred(fs, 80, 100),
    "wordmark_shapes": {"grid": 100, "cap": 100, "shapes": groups, "accent": acc_all},
    "lockup": {"mode": "integrated"}, "palette": dict(PAL)}

# 7.1 Centre Light
SPECS["D7_CentreLight_7.1"] = {"name": "ARENA", "title": "7.1 Centre Light", "kind": "symbol",
    "idea": "The centre circle seen from the floodlights, split into two halves by the halfway line, with the centre spot lit green.",
    "grid": 48, "mark": [{"shape": "ring", "cx": 24, "cy": 24, "r": 21.5, "width": 10}, {"shape": "rect", "x": 21, "y": 0, "w": 6, "h": 48, "op": "cut"}],
    "accent": [{"shape": "circle", "cx": 24, "cy": 24, "r": 5}],
    "wordmark": WORD, "lockup": {"mark_scale": 1.6, "gap": 0.6}, "palette": dict(PAL)}


if __name__ == "__main__":
    only = sys.argv[1:]
    for k, spec in SPECS.items():
        if only and k not in only:
            continue
        d = os.path.join(OUT, k)
        os.makedirs(d, exist_ok=True)
        json.dump(spec, open(os.path.join(d, "recipe.json"), "w"), indent=1)
        r = A.build(spec, os.path.join(d, "build"))
        # colour versions: the accent layer (live light / winner / lane line) is live green, not the icon field green
        for f in os.listdir(os.path.join(d, "build")):
            if f.endswith("-colour.svg"):
                p = os.path.join(d, "build", f)
                s = open(p).read().replace(f'fill="{spec["palette"]["accent"]}"', f'fill="{spec.get("colour_accent", T.LIVE)}"')
                open(p, "w").write(s)
        print(k, r["mark_box"])
