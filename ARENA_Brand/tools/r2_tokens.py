"""Round 2 tokens: ARENA is green and black. Plus the functional status system (the only non-brand hues).

Brand palette (three-colour logic: dark green + bright green + black/white, as in the approved Live Pin icon)."""

BLACK = "#0A0B0A"
NIGHT = "#0F3B2B"      # dark green: the approved pin icon's circle
PITCH = "#1F9D63"      # pitch green: the Match Day green the team loved (page 26)
LIVE = "#22E27A"       # bright green: the approved live dot; live is always this
CHALK = "#F3F1EA"      # off-white: the approved pin's body
MINT = "#DDEFE4"       # light green tint for light surfaces
GRAPHITE = "#2A2E2C"   # dark neutral for dark surfaces
STONE = "#8A918D"      # neutral gray (also the Ask status)

BRAND = {"Black": BLACK, "Night green": NIGHT, "Pitch green": PITCH, "Live green": LIVE, "Chalk": CHALK,
         "Mint": MINT}

# Full: the team asked for a colour that is not red; three candidates that sit with green and black.
FULL_OPTIONS = {"A · Amber": "#F5A524", "B · Tangerine": "#FF7A1A", "C · Sun": "#FFC93C"}
FULL = "#F5A524"       # recommended (A)
CLOSED = "#E5484D"     # red: ONLY for an arena that is closed / not functioning

STATUS = [  # key, label, fill, glyph, outline-only?, meaning
    ("live", "Live", LIVE, "pulse", False, "People are playing now"),
    ("available", "Available", PITCH, None, True, "You can book a slot"),
    ("booked", "Booked", PITCH, "tick", False, "Your slot is confirmed"),
    ("full", "Full", FULL, "bars", False, "No slots left today"),
    ("ask", "Ask", STONE, "ask", False, "Ask the venue owner"),
    ("closed", "Closed", CLOSED, "closed", False, "This arena is closed"),
]


def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True)
    return (x + 0.05) / (y + 0.05)


def ink_on(bg):
    return BLACK if contrast(BLACK, bg) >= contrast("#FFFFFF", bg) else "#FFFFFF"


def glyph(kind, col, cx=12, cy=12, s=1.0):
    """Stroke glyphs on a 24-unit badge, round caps (the icon set's corner language)."""
    w = 2.4 * s
    if kind == "pulse":
        return (f'<circle cx="{cx}" cy="{cy}" r="{2.6*s}" fill="{col}"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{6.2*s}" fill="none" stroke="{col}" stroke-width="{1.9*s}"/>')
    if kind == "tick":
        return f'<path d="M{cx-5*s} {cy+.2*s} L{cx-1.4*s} {cy+3.6*s} L{cx+5.2*s} {cy-3.6*s}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    if kind == "bars":
        return "".join(f'<rect x="{cx-5.6*s+i*4.2*s:.2f}" y="{cy+4.6*s-(3+i*2.6)*s:.2f}" width="{2.6*s:.2f}" height="{(3+i*2.6)*s:.2f}" rx="{.8*s:.2f}" fill="{col}"/>' for i in range(3))
    if kind == "ask":
        return (f'<path d="M{cx-3.2*s} {cy-2.6*s} a{3.3*s} {3.3*s} 0 1 1 {4.6*s} {3.0*s} c{-1.2*s} {.6*s} {-1.4*s} {1.2*s} {-1.4*s} {2.4*s}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
                f'<circle cx="{cx}" cy="{cy+5.4*s}" r="{1.35*s}" fill="{col}"/>')
    if kind == "closed":
        return f'<path d="M{cx-5*s} {cy} H{cx+5*s}" stroke="{col}" stroke-width="{w*1.15}" stroke-linecap="round"/>'
    return ""


def badge(key, size=24, ring=None):
    """A status badge as inline SVG. `ring` draws a knock-out ring in that colour (for sitting on a mark)."""
    k = next(s for s in STATUS if s[0] == key)
    _, _, fill, g, outline, _ = k
    r = 12
    body = (f'<circle cx="12" cy="12" r="{r - 1.6}" fill="none" stroke="{fill}" stroke-width="3.2"/>' if outline
            else f'<circle cx="12" cy="12" r="{r}" fill="{fill}"/>')
    ringsvg = f'<circle cx="12" cy="12" r="14.6" fill="{ring}"/>' if ring else ""
    vb = "-3 -3 30 30" if ring else "0 0 24 24"
    return (f'<svg width="{size}" height="{size}" viewBox="{vb}" style="display:block;overflow:visible">{ringsvg}{body}'
            f'{glyph(g, ink_on(fill)) if g else ""}</svg>')
