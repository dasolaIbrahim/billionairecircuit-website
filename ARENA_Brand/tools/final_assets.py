"""ARENA final asset package -> 07_Final_Assets/. Every file is generated from the Live Pin build files and the
existing brand elements; nothing is drawn by hand.

    python3 final_assets.py

Folders: logos/ (mark, lockup, stacked, wordmark; colourways; SVG + PNG 512/1024/2048; transparent and on grounds),
app-icon/ (iOS, Android adaptive and legacy, web), status/ (six badges, the mark carrying each status), pins/ (seven
sports), icons/ (32 icons, SVG + PNG), tokens/ (CSS and JSON), fonts/ (Sora, TTF and WOFF2, with its OFL licence), README.md.
"""
import io
import json
import os
import re
import shutil
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_lib as F  # noqa: E402
import r2_tokens as T  # noqa: E402

OUT = F.ASSETS
SIZES = (512, 1024, 2048)
CLEAR = 13.0  # clear-space unit X in grid units: the live dot with its cut ring (2 x (4.25 + 2.25))
GROUNDS = {"black": F.BLACK, "night": F.NIGHT, "chalk": F.CHALK}
WAYS = {  # colourway -> grounds it is approved on
    "colour-on-dark": ("black", "night"),
    "colour-on-light": ("chalk",),
    "black": ("chalk",),
    "chalk": ("black", "night"),
}
KIND_NAME = {"mark": "mark", "lockup": "lockup-horizontal", "stacked": "lockup-stacked", "wordmark": "wordmark"}
FILES = []  # (relative path, description, when to use) for the README


def rel(p):
    return os.path.relpath(p, OUT)


def note(path, what, when):
    FILES.append((rel(path), what, when))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    return path


def png(svg, path, w, h=None, rgb=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    F.rasterise(svg, path, w, h)
    if rgb:  # store icons must not carry an alpha channel
        Image.open(path).convert("RGB").save(path, optimize=True)
    else:
        Image.open(path).save(path, optimize=True)
    return path


def unit(kind):
    """Grid units -> file units for each logo file (the mark is scaled inside the lockups)."""
    if kind == "mark":
        return 1.0
    if kind == "wordmark":
        return F.bounds("wordmark", "word")[3] - F.bounds("wordmark", "word")[1]  # handled separately
    x0, y0, x1, y1 = F.bounds(kind, "body")
    return (x1 - x0) / 36.0  # the pin head is 36 grid units wide


def clear_unit(kind):
    if kind == "wordmark":
        cap = F.bounds("wordmark", "word")[3] - F.bounds("wordmark", "word")[1]
        return 0.5 * cap  # same physical size as X in the horizontal lockup
    return CLEAR * unit(kind)


def logo_file(kind, way, ground=None, pad_units=0.0):
    """SVG text for a logo file. pad_units: clear space around it, in clear-space units X."""
    box = F.LOGOS[kind][0]
    p = pad_units * clear_unit(kind)
    x0, y0, w, h = box[0] - p, box[1] - p, box[2] + 2 * p, box[3] + 2 * p
    if ground and kind in ("mark", "stacked"):  # square canvas for the mark and the stacked lockup
        side = max(w, h)
        x0, y0, w, h = x0 - (side - w) / 2, y0 - (side - h) / 2, side, side
    return F.logo_svg(kind, way, w=w, h=h, vb=[x0, y0, w, h], bg=F.__dict__[ground.upper()] if ground else None,
                      xmlns=True, style="")


def logos():
    for kind, nm in KIND_NAME.items():
        ways = ("black", "chalk") if kind == "wordmark" else tuple(WAYS)
        for way in ways:
            d = os.path.join(OUT, "logos", nm)
            base = f"arena-{nm}-{way}"
            what = {"colour-on-dark": "chalk with a Live green dot, the primary logo",
                    "colour-on-light": "black with a Live green dot, the light variant",
                    "black": "one colour, black", "chalk": "one colour, chalk"}[way]
            when = {"colour-on-dark": "Default. On Black or Night grounds and dark photography",
                    "colour-on-light": "On Chalk, Mint or white when a light ground is needed",
                    "black": "One-colour print, stamps, forms, engraving on light material",
                    "chalk": "One-colour on dark grounds, embroidery, foil, video overlays"}[way]
            svg = logo_file(kind, way)
            p = write(os.path.join(d, "transparent", base + ".svg"), svg)
            note(p, f"{nm.replace('-', ' ').capitalize()}, {what}, transparent, vector", when)
            asp = F.logo_aspect(kind)
            for s in SIZES:
                w, h = (s, s / asp) if asp >= 1 else (s * asp, s)
                p = png(svg, os.path.join(d, "transparent", f"{base}-{s}.png"), round(w), round(h))
                note(p, f"{nm.replace('-', ' ').capitalize()}, {way}, transparent, {s} px on the long side", when)
            for g in WAYS[way] if kind != "wordmark" else {"black": ("chalk",), "chalk": ("black", "night")}[way]:
                svg = logo_file(kind, way, ground=g, pad_units=2)
                gb = f"{base}-on-{g}"
                p = write(os.path.join(d, "on-ground", gb + ".svg"), svg)
                note(p, f"{nm.replace('-', ' ').capitalize()}, {way}, on {g.capitalize()} with 2X clear space, vector",
                     f"Ready-made tile for slides, social posts and documents on {g.capitalize()}")
                vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
                a = vb[2] / vb[3]
                for s in SIZES:
                    w, h = (s, s / a) if a >= 1 else (s * a, s)
                    p = png(svg, os.path.join(d, "on-ground", f"{gb}-{s}.png"), round(w), round(h), rgb=True)
                    note(p, f"{nm.replace('-', ' ').capitalize()}, {way}, on {g.capitalize()}, {s} px", "As above, as a bitmap")


def circle_mask(path):
    im = Image.open(path).convert("RGBA")
    s = im.size[0]
    m = Image.new("L", (s * 4, s * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
    im.putalpha(m.resize((s, s), Image.LANCZOS))
    im.save(path, optimize=True)


def app_icons():
    base = os.path.join(OUT, "app-icon")
    master = F.appicon_svg(1024)
    p = write(os.path.join(base, "arena-app-icon-master.svg"), master)
    note(p, "App icon master, square, unrounded, vector (night ground, chalk pin, live dot)", "Source for every app icon size. The stores and the system round the corners")
    # iOS
    for s in (1024, 180, 167, 152, 120, 87, 80, 76, 60, 58, 40, 29, 20):
        p = png(master, os.path.join(base, "ios", f"arena-ios-{s}.png"), s, rgb=True)
        use = {1024: "App Store listing and the single-size Xcode asset", 180: "iPhone home screen @3x", 167: "iPad Pro home screen @2x",
               152: "iPad home screen @2x", 120: "iPhone home screen @2x, Spotlight @3x", 87: "Settings @3x", 80: "Spotlight @2x",
               76: "iPad home screen @1x", 60: "Notifications @3x", 58: "Settings @2x", 40: "Notifications @2x, Spotlight @1x",
               29: "Settings @1x", 20: "Notifications @1x"}[s]
        note(p, f"iOS app icon, {s} px, no transparency", use)
    dark = F.appicon_svg(1024, bg=F.BLACK)
    p = png(dark, os.path.join(base, "ios", "arena-ios-1024-dark.png"), 1024, rgb=True)
    note(p, "iOS dark appearance, 1024 px: black ground, chalk pin, live dot", "The dark icon variant in Xcode (iOS 18 and later)")
    tint = F.appicon_svg(1024, bg=F.BLACK, body="#FFFFFF", dot="#FFFFFF")
    p = png(tint, os.path.join(base, "ios", "arena-ios-1024-tinted.png"), 1024, rgb=True)
    note(p, "iOS tinted appearance, 1024 px: white pin on black, the system tints it", "The tinted icon variant in Xcode (iOS 18 and later)")
    # Android adaptive (108 dp) and legacy launcher icons
    fg, bg = F.adaptive_fg_svg(432), F.adaptive_bg_svg(432)
    mono = F.adaptive_fg_svg(432, body="#FFFFFF", dot="#FFFFFF")
    for nm, s, what in (("ic_launcher_foreground.svg", fg, "foreground layer"), ("ic_launcher_background.svg", bg, "background layer"),
                        ("ic_launcher_monochrome.svg", mono, "monochrome layer")):
        p = write(os.path.join(base, "android", "adaptive-src", nm), s)
        note(p, f"Android adaptive {what}, 108 dp canvas, vector", "Source for the adaptive icon layers; convert to a vector drawable if needed")
    dens = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
    for dn, k in dens.items():
        d = os.path.join(base, "android", f"mipmap-{dn}")
        a = round(108 * k)
        p = png(fg, os.path.join(d, "ic_launcher_foreground.png"), a)
        note(p, f"Adaptive foreground, {a} px ({dn}, 108 dp)", "Android 8+ launcher icon, foreground layer. The pin stays inside the 66 dp safe circle")
        p = png(bg, os.path.join(d, "ic_launcher_background.png"), a, rgb=True)
        note(p, f"Adaptive background, {a} px ({dn}, 108 dp), Night", "Android 8+ launcher icon, background layer")
        p = png(mono, os.path.join(d, "ic_launcher_monochrome.png"), a)
        note(p, f"Adaptive monochrome, {a} px ({dn}, 108 dp)", "Android 13+ themed icons; the system tints it")
        L = round(48 * k)
        p = png(master, os.path.join(d, "ic_launcher.png"), L, rgb=True)
        note(p, f"Legacy launcher icon, {L} px ({dn}, 48 dp)", "Android 7 and earlier")
        p = png(master, os.path.join(d, "ic_launcher_round.png"), L)
        circle_mask(p)
        note(p, f"Legacy round launcher icon, {L} px ({dn}, 48 dp)", "Android 7.1 round icon slot")
    p = write(os.path.join(base, "android", "mipmap-anydpi-v26", "ic_launcher.xml"),
              '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
              '    <background android:drawable="@mipmap/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
              '    <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>\n</adaptive-icon>\n')
    note(p, "Adaptive icon definition", "Drop into res/ with the mipmap folders")
    p = png(master, os.path.join(base, "android", "arena-play-store-512.png"), 512, rgb=True)
    note(p, "Google Play listing icon, 512 px, square (Play rounds it)", "Google Play store listing")
    # notification small icon: one colour, white on transparent, 24 dp
    nsvg = F.logo_svg("mark", "chalk", h=24, pad=0.03, xmlns=True, style="", fills=("#FFFFFF", "#FFFFFF", "#FFFFFF"))
    for dn, k in dens.items():
        s = round(24 * k)
        p = png(nsvg, os.path.join(base, "android", f"drawable-{dn}", "ic_stat_arena.png"), round(s * F.logo_aspect("mark")), s)
        note(p, f"Notification small icon, {s} px tall ({dn}, 24 dp), white on transparent", "Android status bar and notification header (Android requires one colour)")
    # web
    for s in (16, 32, 48):
        p = png(master, os.path.join(base, "web", f"favicon-{s}.png"), s, rgb=True)
        note(p, f"Favicon, {s} px", "Browser tabs and bookmarks")
    ims = [Image.open(os.path.join(base, "web", f"favicon-{s}.png")) for s in (16, 32, 48)]
    ims[2].save(os.path.join(base, "web", "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    note(os.path.join(base, "web", "favicon.ico"), "Favicon, 16, 32 and 48 px in one file", "Legacy browsers; link it as /favicon.ico")
    p = write(os.path.join(base, "web", "favicon.svg"), F.appicon_svg(32, rounded=True))
    note(p, "Favicon, vector, rounded tile", "Modern browsers (link rel=icon type=image/svg+xml)")
    for s, nm, use in ((180, "apple-touch-icon.png", "iOS home-screen bookmark"), (192, "icon-192.png", "Web app manifest"),
                       (512, "icon-512.png", "Web app manifest and install prompts")):
        p = png(master, os.path.join(base, "web", nm), s, rgb=True)
        note(p, f"Web icon, {s} px", use)


def status():
    base = os.path.join(OUT, "status")
    for key, label, fill, g, outline, meaning in T.STATUS:
        s = T.badge(key, 24).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1).replace(' style="display:block;overflow:visible"', "")
        p = write(os.path.join(base, "badges", f"status-{key}.svg"), s)
        note(p, f"{label} badge, vector ({meaning.lower()}). Fill {fill}{', outline only' if outline else ''}", "Status pills, map pins, lists. Always with its glyph")
        for px in (24, 48, 96):
            p = png(s, os.path.join(base, "badges", f"status-{key}-{px}.png"), px)
            note(p, f"{label} badge, {px} px", "Bitmap for tools that can't take SVG")
        for way, ground in (("colour-on-dark", "black"), ("colour-on-light", "chalk")):
            svg = F.mark_status_svg(key, 512, way, F.__dict__[ground.upper()])
            p = write(os.path.join(base, "on-mark", f"mark-{key}-on-{ground}.svg"), svg)
            note(p, f"The mark carrying {label}, on {ground.capitalize()}, vector", "Profile and venue tiles: the badge takes the live dot's place")
            p = png(svg, os.path.join(base, "on-mark", f"mark-{key}-on-{ground}-512.png"), 512, rgb=True)
            note(p, f"The mark carrying {label}, on {ground.capitalize()}, 512 px", "As above, as a bitmap")


SPORTS = [("football", "Football (5-a-side)"), ("basketball", "Basketball"), ("tennis", "Tennis"), ("volleyball", "Volleyball"),
          ("padel", "Padel"), ("track", "Track and field"), ("swimming", "Swimming")]


def pins():
    base = os.path.join(OUT, "pins")
    for sport, label in SPORTS:
        night = open(os.path.join(F.PINS, f"pin_{sport}_night.svg")).read()
        variants = {"night": night,
                    "black": open(os.path.join(F.PINS, f"pin_{sport}_black.svg")).read(),
                    "chalk": night.replace(f'fill="{F.NIGHT}"', f'fill="{F.CHALK}"')}
        for v, s in variants.items():
            when = {"night": "Map pins and lists on light grounds", "black": "One-colour print on light grounds",
                    "chalk": "Map pins on dark maps (the default app theme)"}[v]
            p = write(os.path.join(base, f"pin-{sport}-{v}.svg"), s)
            note(p, f"{label} pin, {v}{' with the live dot' if v != 'black' else ''}, vector", when)
            for px in (128, 256, 512):
                p = png(s, os.path.join(base, "png", f"pin-{sport}-{v}-{px}.png"), px)
                note(p, f"{label} pin, {v}, {px} px", "As above, as a bitmap")
        tile = open(os.path.join(F.PINS, f"pin_{sport}_tile.svg")).read()
        p = write(os.path.join(base, f"pin-{sport}-tile.svg"), tile)
        note(p, f"{label} pin on a Night tile, vector", "Sport filters, venue cards and sport pages")
        p = png(tile, os.path.join(base, "png", f"pin-{sport}-tile-512.png"), 512, rgb=True)
        note(p, f"{label} pin on a Night tile, 512 px", "As above, as a bitmap")


def icons():
    base = os.path.join(OUT, "icons")
    man = json.load(open(os.path.join(F.ICONS, "icons.json")))
    out = []
    for m in man:
        src = os.path.join(F.ICONS, m["file"])
        s = open(src).read()
        p = write(os.path.join(base, "svg", m["group"], f"{m['name']}.svg"), s)
        note(p, f"{m['label']} icon ({m['group']}), 24 px grid, vector" + (", uses currentColor" if "currentColor" in s else ""), "UI, web and print; set its colour with CSS")
        for colour, cname in ((F.BLACK, "black"), (F.CHALK, "chalk")):
            if m["group"] == "status" and cname == "chalk":
                continue  # status icons keep their own badge colours
            sc = s.replace("currentColor", colour)
            for px in (24, 48, 96):
                nm = f"{m['name']}-{px}.png" if m["group"] == "status" else f"{m['name']}-{cname}-{px}.png"
                p = png(sc, os.path.join(base, "png", m["group"], nm), px)
                note(p, f"{m['label']} icon, {'badge colours' if m['group'] == 'status' else cname}, {px} px", "Bitmap for tools that can't take SVG")
        out.append({**m, "file": f"svg/{m['group']}/{m['name']}.svg"})
    p = write(os.path.join(base, "icons.json"), json.dumps(out, indent=1))
    note(p, "Icon list: group, name, label, file", "Wire the set into code or a design library")


def tokens():
    base = os.path.join(OUT, "tokens")
    pal = {n.lower(): h for n, h, _, _ in F.PALETTE}
    st = {k: f for k, _, f, _, _, _ in T.STATUS}
    data = {
        "colour": pal,
        "status": st,
        "type": {"display": {"family": "Sora", "weight": 800, "case": "uppercase", "tracking_em": 0},
                 "text": {"family": "Sora", "weights": {"regular": 400, "emphasis": 600}},
                 "scale_px": [14, 17, 20, 24, 40, 56]},
        "radius_px": {"thumbnail": 8, "tile": 16, "panel": 24, "poster_frame_at_1200": 36, "pill": "half the height"},
        "motion": {"live_pulse_period_ms": 2000, "ease": "cubic-bezier(0.22, 1, 0.36, 1)", "durations_ms": [150, 250, 400]},
        "base": "dark",
    }
    p = write(os.path.join(base, "arena-tokens.json"), json.dumps(data, indent=1))
    note(p, "Design tokens: colour, status, type, radius, motion", "Engineering handoff and design tools")
    css = [":root {", "  /* ARENA is dark first: Black is the default ground */"]
    css += [f"  --arena-{k}: {v};" for k, v in pal.items()]
    css += [f"  --arena-status-{k}: {v};" for k, v in st.items()]
    css = ['@font-face { font-family: "Sora"; src: url("../fonts/sora/Sora.woff2") format("woff2"); font-weight: 100 800; font-display: swap; }', ""] + css
    css += ['  --arena-font-display: "Sora", system-ui, sans-serif; /* weight 800, uppercase */',
            '  --arena-font-text: "Sora", system-ui, sans-serif; /* 400 text, 600 emphasis */',
            "  --arena-radius-tile: 16px;", "  --arena-radius-panel: 24px;",
            "  --arena-ease: cubic-bezier(0.22, 1, 0.36, 1);", "  --arena-pulse: 2000ms;", "}",
            ".arena-display { font-family: var(--arena-font-display); font-weight: 800; text-transform: uppercase; letter-spacing: 0; }",
            ".arena-text { font-family: var(--arena-font-text); font-weight: 400; }"]
    p = write(os.path.join(base, "arena-tokens.css"), "\n".join(css) + "\n")
    note(p, "Design tokens as CSS custom properties", "Web builds")


def fonts():
    base = os.path.join(OUT, "fonts")
    from fontTools.ttLib import TTFont
    fam = "sora"
    p = os.path.join(base, fam, "Sora[wght].ttf")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copy(F.FONT, p)
    note(p, "Sora, variable (weight 100 to 800), ARENA's one typeface", "Design files and apps: 800 capitals for display, 400 for text, 600 for emphasis")
    f = TTFont(F.FONT)
    f.flavor = "woff2"
    q = os.path.join(base, fam, "Sora.woff2")
    f.save(q)
    note(q, "Sora, variable, for the web", "Websites and web apps, with tokens/arena-tokens.css")
    r = os.path.join(base, fam, "OFL.txt")
    shutil.copy(F.FONT_LICENCE, r)
    note(r, "SIL Open Font License 1.1", "Keep it next to the font when you share the font file")


def readme():
    groups = {}
    for path, what, when in FILES:
        top = path.split("/")[0]
        groups.setdefault(top, []).append((path, what, when))
    intro = {
        "logos": "The four logo files in each colourway. `transparent/` is trimmed to the logo; `on-ground/` adds 2X clear space on an approved ground. PNGs are 512, 1024 and 2048 px on the long side. The wordmark has no live dot, so its colour version is the black or chalk file.",
        "app-icon": "App icons for iOS, Android and the web, all from one master: Night ground, Chalk pin, Signal dot.",
        "status": "The six status badges, and the mark carrying each status at the live dot's place.",
        "pins": "The pin for each sport: the same pin with its court drawn inside.",
        "icons": "The 32-icon set on a 24 px grid: 1.75 stroke, round caps and joins, corner radius 2.",
        "tokens": "Colour, status, type, radius and motion values for code and design tools.",
        "fonts": "Sora is ARENA's one typeface, for display and text. It is free and open source under the SIL Open Font License 1.1.",
    }
    lines = ["# ARENA final assets", "",
             "Generated by `tools/final_assets.py` from the Live Pin build files (04_Directions/R2/builds/D4_LivePin_4.2/build) "
             "and the brand elements in 06_Brand_Elements. Don't edit these files by hand: change the source and run the script again.", "",
             "ARENA is dark first. Use `colour-on-dark` files on Black or Night wherever you can; the light files are the secondary variant. "
             "Rules for clear space, minimum sizes and misuse are in `05_Logo_Book/ARENA_Brand_Identity_Final.pdf`.", "",
             "Clear space X = the live dot with its ring (13 of the 48 grid units). Keep X free on every side of every logo.", "",
             "Trademark: the logo has not been through a trademark search. A search and registration in the markets you launch in are your next step before wide use.", "",
             "| Folder | Files |", "|---|---|"]
    order = ["logos", "app-icon", "status", "pins", "icons", "tokens", "fonts"]
    for g in order:
        lines.append(f"| `{g}/` | {len(groups.get(g, []))} |")
    lines.append("")
    for g in order:
        lines += [f"## {g}/", "", intro[g], "", "| File | What it is | When to use it |", "|---|---|---|"]
        for path, what, when in groups.get(g, []):
            lines.append(f"| `{path}` | {what} | {when} |")
        lines.append("")
    write(os.path.join(OUT, "README.md"), "\n".join(lines))


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    logos()
    app_icons()
    status()
    pins()
    icons()
    tokens()
    fonts()
    readme()
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
    print(f"wrote {len(FILES)} files to {OUT}, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
