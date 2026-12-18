"""Reads each direction's build SVGs and writes src/arena/marks.json: the lockup split into glyphs (subpaths grouped
by x overlap, holes kept with their letter), the colour mark's parts, and viewBoxes. Run from the project root:
python3 -I tools/extract_marks.py"""
import json, re, sys, pathlib

R2 = pathlib.Path(__file__).resolve().parents[4] / '04_Directions' / 'R2' / 'builds'
DIRS = ['D1_CourtLines_1.1', 'D2_MatchDay_2.2', 'D3_PixelScoreboard_3.1', 'D4_LivePin_4.2',
        'D5_ConvergenceCrest_5.1', 'D6_PinInTheA_6.4', 'D7_CentreLight_7.1']
TOK = re.compile(r'[MLHVCQSTZ]|-?\d*\.?\d+(?:e-?\d+)?', re.I)
ARGS = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'Q': 4, 'S': 4, 'T': 2, 'Z': 0}


def subpaths(d):
    """[(d_string, bbox)] per subpath, absolute commands only."""
    toks = TOK.findall(d)
    out, cur, pts = [], [], []
    x = y = 0
    i, cmd = 0, None
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t.upper(); i += 1
            if cmd == 'Z':
                cur.append('Z')
                continue
            if cmd == 'M' and cur:
                out.append((cur, pts)); cur, pts = [], []
        n = ARGS[cmd]
        vals = [float(v) for v in toks[i:i + n]]; i += n
        c = cmd
        if c == 'M' and cur and cur[-1] != 'Z' and cur[0][0] == 'M' and len(cur) > 0 and not toks[i - n - 1].isalpha():
            c = 'L'  # implicit lineto after moveto
        if c == 'H': x = vals[0]; pts.append((x, y))
        elif c == 'V': y = vals[0]; pts.append((x, y))
        else:
            for k in range(0, n, 2): pts.append((vals[k], vals[k + 1]))
            x, y = vals[-2], vals[-1]
        cur.append(c + ' '.join(f'{v:g}' for v in vals))
        if c == 'M': cmd = 'L'  # following pairs are linetos
    if cur: out.append((cur, pts))
    res = []
    for cmds, p in out:
        xs = [a for a, _ in p]; ys = [b for _, b in p]
        res.append({'d': ''.join(cmds), 'box': [min(xs), min(ys), max(xs), max(ys)]})
    return res


def paths(svg):
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    ps = [(m.group(1), m.group(2)) for m in re.finditer(r'<path fill="([^"]+)"[^>]*? d="([^"]*)"', svg)]
    return vb, ps


def glyphs(svg):
    vb, ps = paths(svg)
    subs = []
    for fill, d in ps:
        if not d: continue
        for s in subpaths(d): subs.append({**s, 'fill': fill})
    # cluster by x overlap of boxes (holes sit inside their letter)
    subs.sort(key=lambda s: s['box'][0])
    groups = []
    for s in subs:
        for g in groups:
            if s['box'][0] < g['box'][2] - 0.5 and s['box'][2] > g['box'][0] + 0.5:
                g['parts'].append(s)
                g['box'] = [min(g['box'][0], s['box'][0]), min(g['box'][1], s['box'][1]), max(g['box'][2], s['box'][2]), max(g['box'][3], s['box'][3])]
                break
        else:
            groups.append({'box': list(s['box']), 'parts': [s]})
    groups.sort(key=lambda g: g['box'][0])
    for g in groups:
        g['box'] = [round(v, 2) for v in g['box']]
        for p in g['parts']: p['box'] = [round(v, 2) for v in p['box']]
    return {'viewBox': vb, 'glyphs': groups}


out = {}
for i, name in enumerate(DIRS, 1):
    b = R2 / name / 'build'
    meta = json.loads((b / 'build.json').read_text())
    vb, ps = paths((b / 'mark-colour.svg').read_text())
    out[f'd{i}'] = {
        'folder': name, 'title': meta['title'], 'idea': meta['idea'], 'kind': meta['kind'], 'palette': meta.get('palette', {}),
        'mark': {'viewBox': vb, 'parts': [{'fill': f, 'd': d} for f, d in ps if d]},
        'lockup': glyphs((b / 'lockup-colour.svg').read_text()),
    }
dest = pathlib.Path('src/arena/marks.json')
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(k, v['title'], v['kind'], 'glyphs', len(v['lockup']['glyphs']), [len(g['parts']) for g in v['lockup']['glyphs']], [g['parts'][0]['fill'] for g in v['lockup']['glyphs']])


# ---- the pixel direction: status poses and the mark as LED cells ----
POSES = R2.parent / 'D3_PixelScoreboard'


def polys(d):
    """Polygons of an M/H/V/L/Z path (the pixel marks), as point lists."""
    out = []
    for s in subpaths(d):
        pts, x, y = [], 0, 0
        for m in re.finditer(r'([MLHVZ])([^MLHVZ]*)', s['d']):
            c, a = m.group(1), [float(v) for v in m.group(2).split()] if m.group(2).strip() else []
            if c in 'ML': x, y = a[0], a[1]
            elif c == 'H': x = a[0]
            elif c == 'V': y = a[0]
            elif c == 'Z': continue
            pts.append((x, y))
        out.append(pts)
    return out


def inside(px, py, ps):
    n = 0
    for pts in ps:
        for i in range(len(pts)):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
            if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
                n += 1
    return n % 2 == 1


def cells(svg, step=2.75):
    _, ps = paths(svg)
    res = []
    for fill, d in ps:
        if not d: continue
        P = polys(d)
        for j in range(-1, 18):
            for i in range(0, 17):
                cx, cy = (i + 0.5) * step, (j + 0.5) * step
                if inside(cx, cy, P): res.append([i, j])
    return res


poses = {}
for st in ['live', 'available', 'booked', 'full', 'ask', 'closed']:
    svg = (POSES / f'pose_{st}.svg').read_text()
    vb, ps = paths(svg)
    poses[st] = {'viewBox': vb, 'parts': [{'fill': f, 'd': d} for f, d in ps if d], 'cells': cells(svg)}
out['poses'] = poses
dest.write_text(json.dumps(out, indent=1))
print('live cells', len(poses['live']['cells']), 'available cells', len(poses['available']['cells']))


# ---- explainer extras: Centre Light 7.2 (solid) and the sport pin tiles (Live Pin's map pins) ----
svg72 = (R2.parent / 'D7_CentreLight' / 'solid_mark_colour.svg').read_text()
vb, ps = paths(svg72)
out['d7_2'] = {'viewBox': vb, 'parts': [{'fill': f, 'd': d} for f, d in ps if d]}
PINS = R2.parents[2] / '06_Brand_Elements' / 'icons' / 'pins_by_sport'
sports = {}
for sp in ['football', 'basketball', 'tennis', 'padel', 'volleyball', 'swimming', 'track']:
    svg = (PINS / f'pin_{sp}_tile.svg').read_text()
    vb, ps = paths(svg)
    sports[sp] = {'viewBox': vb, 'parts': [{'fill': f, 'd': d} for f, d in ps if d]}
out['sports'] = sports
dest.write_text(json.dumps(out, indent=1))
print('7.2 parts', len(out['d7_2']['parts']), 'sports', list(sports))
