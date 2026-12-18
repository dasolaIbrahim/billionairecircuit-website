"""ARENA Round 2 icon set: original line icons on a 24 px grid.

Language: 24x24, live area 2..22, stroke 1.75, round caps + joins, rx 2 on rectangles, no fills except small
solid dots (r >= 1.25), geometric construction. Sports are drawn as the PLACE of play, seen from above.
Status icons are not redrawn here: they come from r2_tokens.badge().

Run: python3 r2_icons.py  -> SVGs, icons.json, light/dark labelled sheets, 16 px legibility strip.
"""
import json
import math
import os
import re
import sys

import resvg_py

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r2_tokens import BLACK, CHALK, STATUS, STONE, badge  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "06_Brand_Elements", "icons"))
SW = 1.75
FONT = "'Inter Tight', Inter, sans-serif"


def P(d):
    return f'<path d="{d}"/>'


def R(x, y, w, h, rx=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'


def C(cx, cy, r):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'


def DOT(cx, cy, r=1.25):
    assert r >= 1.25
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="currentColor" stroke="none"/>'


def seal(cx=12, cy=12, n=12, ro=9.6, ri=8.1):
    """Rosette seal: n soft scallops, built from alternating radii joined by round joins."""
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n - math.pi / 2
        r = ro if i % 2 == 0 else ri
        pts.append(f"{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}")
    return "M" + " L".join(pts) + " Z"


def wave(x0, y, n, w=3.5, amp=1.5):
    d = f"M{x0} {y} q{w/2} {-amp} {w} 0"
    for _ in range(n - 1):
        d += f" t{w} 0"
    return d


ICONS = {
    "sports": [
        ("football", "Football (5-a-side)", [
            R(2.5, 5, 19, 14), P("M12 5V19"), C(12, 12, 2.75),
            P("M2.5 9.5H5.5V14.5H2.5"), P("M21.5 9.5H18.5V14.5H21.5")]),
        ("basketball", "Basketball", [
            R(2.5, 4.5, 19, 15), P("M12 4.5V19.5"), C(12, 12, 2.25),
            P("M2.5 8.5H3.5A3.5 3.5 0 0 1 3.5 15.5H2.5"), P("M21.5 8.5H20.5A3.5 3.5 0 0 0 20.5 15.5H21.5")]),
        ("tennis", "Tennis", [
            R(2.5, 5, 19, 14), P("M12 2.5V21.5"), P("M7 5V19M17 5V19M7 12H17")]),
        ("volleyball", "Volleyball", [
            P("M4 21.5V9.5M20 21.5V9.5"), P("M4 10.5H20M4 14H20"), P("M9.33 10.5V14M14.67 10.5V14"),
            C(16.5, 5, 2.5), P("M3.5 7.25Q8 2.25 13.6 4.35")]),
        ("padel", "Padel", [
            P("M8 4H4.5A2 2 0 0 0 2.5 6V18A2 2 0 0 0 4.5 20H8"),
            P("M16 4H19.5A2 2 0 0 1 21.5 6V18A2 2 0 0 1 19.5 20H16"),
            P("M12 2.5V21.5"), P("M7 8V16M17 8V16M7 12H17")]),
        ("track_and_field", "Track and field", [
            R(2.5, 5, 19, 14, 7), R(6.5, 9, 11, 6, 3), P("M14.5 15V19")]),
        ("swimming", "Swimming", [
            R(2.5, 3.5, 19, 17), P("M2.5 8.5H21.5M2.5 13H21.5"), P(wave(5, 16.75, 4))]),
    ],
    "amenities": [
        ("floodlights", "Floodlights", [
            R(5.5, 2.5, 13, 6), DOT(9, 5.5), DOT(12, 5.5), DOT(15, 5.5),
            P("M12 8.5V21.5M8.5 21.5H15.5"), P("M7 11.5L4.5 14.5M17 11.5L19.5 14.5")]),
        ("showers", "Showers", [
            P("M4.5 21.5V7A3.5 3.5 0 0 1 8 3.5H10.5A3.5 3.5 0 0 1 14 7V8"),
            P("M8.5 12.5A5.5 4.5 0 0 1 19.5 12.5Z"),
            P("M10 16L9.5 17.5M14 16V17.5M18 16L18.5 17.5M11.5 20L11 21.5M16.5 20L17 21.5")]),
        ("parking", "Parking", [
            R(3, 3, 18, 18), P("M9.5 17V7H13.25A3.25 3.25 0 0 1 13.25 13.5H9.5")]),
        ("tuck_shop", "Tuck shop", [
            P("M3 9L4.75 3.5H19.25L21 9"),
            P("M3 9a2.25 2.25 0 0 0 4.5 0a2.25 2.25 0 0 0 4.5 0a2.25 2.25 0 0 0 4.5 0a2.25 2.25 0 0 0 4.5 0"),
            P("M4.5 12.5V19.5A2 2 0 0 0 6.5 21.5H17.5A2 2 0 0 0 19.5 19.5V12.5"), P("M9 21.5V16H15V21.5")]),
        ("seating", "Seating", [
            R(6.5, 2.5, 11, 9), R(4.5, 13.5, 15, 3.5, 1.75), P("M7.5 17V21.5M16.5 17V21.5")]),
        ("cctv", "CCTV", [
            '<rect x="3" y="4" width="13.5" height="7" rx="2" transform="rotate(18 9.75 7.5)"/>',
            P("M16.6 9.8L20.5 10.6L19.4 14.1L15.2 13.2"),
            P("M8.5 12.5L7.5 16H3.5M2.5 13V19")]),
        ("accessibility", "Accessibility", [
            DOT(11, 3.75, 1.75), P("M11 7.5V13H16L18.5 19.5H20.5"), P("M11 10H15"),
            P("M15.4 17.8A5.25 5.25 0 1 1 8 11.6")]),
        ("verified", "Verified arena", [P(seal()), P("M8.25 12.25L10.75 14.75L15.75 9.5")]),
        ("location", "Location pin", [
            P("M12 21.5C12 21.5 4.75 15.25 4.75 9.75A7.25 7.25 0 0 1 19.25 9.75C19.25 15.25 12 21.5 12 21.5Z"),
            C(12, 9.75, 2.75)]),
    ],
    "navigation": [
        ("home", "Home", [
            P("M3 10.5L12 3L21 10.5"), P("M5.5 8.75V19.5A2 2 0 0 0 7.5 21.5H16.5A2 2 0 0 0 18.5 19.5V8.75"),
            P("M10 21.5V16.5A2 2 0 0 1 14 16.5V21.5")]),
        ("search", "Search", [C(10.5, 10.5, 7), P("M15.5 15.5L21 21")]),
        ("map", "Map", [
            P("M2.5 6L8.5 3.75L15.5 6L21.5 3.75V18L15.5 20.25L8.5 18L2.5 20.25Z"), P("M8.5 3.75V18M15.5 6V20.25")]),
        ("list", "List", [
            DOT(4.5, 6), DOT(4.5, 12), DOT(4.5, 18), P("M8.5 6H20.5M8.5 12H20.5M8.5 18H20.5")]),
        ("filter", "Filter", [
            P("M3 6H11M16 6H21"), C(13.5, 6, 2.5), P("M3 12H5.5M10.5 12H21"), C(8, 12, 2.5),
            P("M3 18H13M18 18H21"), C(15.5, 18, 2.5)]),
        ("tournaments", "Tournaments", [
            P("M2.5 4H8V9H2.5"), P("M2.5 15H8V20H2.5"), P("M8 6.5H13V17.5H8"), P("M13 12H18"), DOT(20.25, 12, 1.75)]),
        ("live_feed", "Live feed", [
            R(2.5, 5.5, 13, 13), P("M15.5 10.5L21.5 7V17L15.5 13.5"), P("M7.25 9.5V14.5L11.25 12Z")]),
        ("notifications", "Notifications", [
            P("M3.5 17.5H20.5"), P("M6 17.5V11a6 6 0 0 1 12 0V17.5"), P("M12 2.5V5"), P("M10 20.5A2 2 0 0 0 14 20.5")]),
        ("profile", "Profile", [C(12, 8, 4.25), P("M4.5 21.5a7.5 7.5 0 0 1 15 0")]),
        ("bookings", "Bookings", [
            R(3, 5, 18, 16.5), P("M3 10H21"), P("M8 2.5V7M16 2.5V7"), P("M9 15.5L11 17.5L15 13.5")]),
    ],
}

GROUP_TITLES = {"sports": "Sports", "amenities": "Amenities", "navigation": "Navigation", "status": "Status"}


def icon_svg(elems, size=24, color="currentColor"):
    body = "".join(elems).replace("currentColor", color)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round">'
            f'{body}</svg>')


def status_svg(key, size=24):
    s = badge(key, size)
    s = s.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1).replace(' style="display:block;overflow:visible"', "")
    return s


def nest(svg, x, y, size):
    """Place a standalone icon SVG inside a sheet."""
    s = re.sub(r'^<svg xmlns="[^"]+" ', "<svg ", svg)
    s = re.sub(r'width="[\d.]+" height="[\d.]+"', f'x="{x}" y="{y}" width="{size}" height="{size}"', s, count=1)
    return s


def all_items():
    for g, items in ICONS.items():
        for name, label, elems in items:
            yield g, name, label, elems
    for key, label, *_ in STATUS:
        yield "status", key, label, None


def write_files():
    manifest = []
    for g, name, label, elems in all_items():
        d = os.path.join(ROOT, "svg", g)
        os.makedirs(d, exist_ok=True)
        f = os.path.join(d, f"{name}.svg")
        svg = icon_svg(elems) if elems else status_svg(name)
        with open(f, "w") as fh:
            fh.write(svg + "\n")
        manifest.append({"group": g, "name": name, "label": label, "file": f"svg/{g}/{name}.svg"})
    with open(os.path.join(ROOT, "icons.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)
    return manifest


def sheet(fg, bg, sub, path, cols=10, cell=104, isz=40, pad=48):
    groups = ["sports", "amenities", "navigation", "status"]
    items = {g: [] for g in groups}
    for g, name, label, elems in all_items():
        items[g].append((name, label, elems))
    W = pad * 2 + cols * cell
    y = pad
    out = []
    out.append(f'<text x="{pad}" y="{y + 22}" font-family="{FONT}" font-size="24" font-weight="600" fill="{fg}">ARENA icons · Round 2</text>')
    out.append(f'<text x="{pad}" y="{y + 46}" font-family="{FONT}" font-size="13" fill="{sub}">24 px grid · 1.75 stroke · round caps and joins · corner radius 2 · status from the R2 status system</text>')
    y += 84
    for g in groups:
        out.append(f'<text x="{pad}" y="{y + 12}" font-family="{FONT}" font-size="13" font-weight="600" fill="{sub}">{GROUP_TITLES[g]} · {len(items[g])}</text>')
        out.append(f'<line x1="{pad}" y1="{y + 22}" x2="{W - pad}" y2="{y + 22}" stroke="{sub}" stroke-opacity=".35" stroke-width="1"/>')
        y += 36
        for i, (name, label, elems) in enumerate(items[g]):
            cx = pad + (i % cols) * cell + cell / 2
            cy = y + (i // cols) * cell
            svg = icon_svg(elems, isz, fg) if elems else status_svg(name, isz)
            out.append(nest(svg, cx - isz / 2, cy + 10, isz))
            out.append(f'<text x="{cx}" y="{cy + isz + 34}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{fg}">{label}</text>')
        y += ((len(items[g]) - 1) // cols + 1) * cell + 12
    H = y + pad - 12
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="{bg}"/>' + "".join(out) + "</svg>")
    with open(path, "wb") as fh:
        fh.write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=W * 2)))


def strip16(path):
    """Every icon at true 16 px, in rows: light and dark bands, labels kept tiny, rendered 2x."""
    its = list(all_items())
    cols, cw, pad = 12, 80, 20
    rows = (len(its) - 1) // cols + 1
    bandh = rows * 40 + 16
    W = pad * 2 + cols * cw
    H = pad * 2 + 22 + bandh * 2 + 12
    out = [f'<text x="{pad}" y="{pad + 12}" font-family="{FONT}" font-size="12" font-weight="600" fill="{BLACK}">16 px legibility strip · every icon at 16 × 16</text>']
    for b, (fg, bg) in enumerate([(BLACK, CHALK), (CHALK, BLACK)]):
        top = pad + 22 + b * (bandh + 12)
        out.append(f'<rect x="{pad}" y="{top}" width="{W - 2 * pad}" height="{bandh}" rx="8" fill="{bg}"/>')
        for i, (g, name, label, elems) in enumerate(its):
            x = pad + (i % cols) * cw + cw / 2 - 8
            y = top + 10 + (i // cols) * 40
            svg = icon_svg(elems, 16, fg) if elems else status_svg(name, 16)
            out.append(nest(svg, x, y, 16))
            short = label.split(" (")[0]
            out.append(f'<text x="{x + 8}" y="{y + 27}" text-anchor="middle" font-family="{FONT}" font-size="8" fill="{fg}" fill-opacity=".75">{short}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>' + "".join(out) + "</svg>")
    with open(path, "wb") as fh:
        fh.write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=W * 2)))


if __name__ == "__main__":
    m = write_files()
    sheet(BLACK, CHALK, "#4A514D", os.path.join(ROOT, "icons_sheet_light.png"))
    sheet(CHALK, BLACK, STONE, os.path.join(ROOT, "icons_sheet_dark.png"))
    strip16(os.path.join(ROOT, "icons_16px.png"))
    counts = {}
    for e in m:
        counts[e["group"]] = counts.get(e["group"], 0) + 1
    print(counts, "total", len(m))
