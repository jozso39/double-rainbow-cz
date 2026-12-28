#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The Czech guide, one file with its pictures inside: landing/navod/index.html
  node tools/landing/guide_shots.mjs build/emu/melodee.wasm RAW_DIR     (a browser build with DR_LANG=cs)
  python3 tools/landing/make_navod.py RAW_DIR
Its text is tools/landing/navod.html (@name@: a screen of RAW_DIR, @SITE@: the original's site); the head and the
styles are the English guide's (landing/guide/index.html), and so is the panel's picture, with a Czech screen, the
button SEL named as on the FM-1 and ENV in use."""
import base64
import io
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "landing"))
from make_guide import FONT, GH, GOLD, GW, INK, OUT as GUIDE, btn   # noqa: E402
from make_landing import screen   # noqa: E402

SITE = "https://joshbartlettband-web.github.io/Double-Rainbow"
SCREEN = (420, 73, 336)                                    # panel.png: the FM-1's screen
SEL_ENV = ((1, "SEL", 8), (2, "ENV", 17))                 # buttons to draw anew: column, name, number


def uri(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def panel(home, used):
    im = Image.open(GUIDE / "panel.png").convert("RGB")
    k, d = im.width / 1000, ImageDraw.Draw(im)
    x, y, w = SCREEN
    im.paste(home.resize((w, w), Image.LANCZOS), (x, y))

    def font(px):
        f = ImageFont.truetype(FONT, int(px * k))
        f.set_variation_by_axes([800 if px > 13 else 600])
        return f

    sx, sy = btn(5, 0)                                     # (a button in use: GLO's colour)
    face = im.getpixel((round((sx - GW / 2 + 6) * k), round((sy + 14) * k)))
    for col, name, n in used:
        x, y = btn(col, 0)
        d.rounded_rectangle([(x - GW / 2) * k, (y - GH / 2) * k, (x + GW / 2) * k, (y + GH / 2) * k], 8 * k, fill=face)
        d.text((x * k, y * k), name, font=font(12.6), fill=(236, 236, 236), anchor="mm")
        x, y, r = (x + 22) * k, (y - 20) * k, 11 * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=INK, width=int(1.5 * k))
        d.text((x, y + 1), str(n), font=font(15), fill=INK, anchor="mm")
    return im


def head(swaps, description, source):
    s = (GUIDE / "index.html").read_text()
    s = s[:s.index("<body>")]
    for a, b in swaps + (("  table { width", "  .note { background: var(--panel); border-left: 4px solid var(--gold); "
                          "border-radius: 6px 14px 14px 6px; padding: 12px 16px; }\n  table { width"),):
        if s.count(a) != 1:
            sys.exit(f"make_navod: not once in the English guide's head: {a}")
        s = s.replace(a, b)
    s = re.sub(r'<meta name="description".*?<meta property="og:image"[^>]*>',
               f'<meta name="description" content="{description}">', s, flags=re.S)
    return re.sub(r"<!-- (SPDX[^\n]*)\n.*?-->", "<!-- \\1\n     " + source + " -->", s, flags=re.S)


def page(text, shots, used):
    """The page's text with its pictures inside: @panel@, @name@ (a screen)."""
    body = (ROOT / "tools" / "landing" / text).read_text().replace("@SITE@", SITE)
    body = body.replace("@panel@", uri(panel(shots["home"], used)))
    body = re.sub(r'"@(\w+)@"', lambda m: f'"{uri(shots[m[1]].resize((480, 480), Image.NEAREST))}"', body)
    refs, ids = set(re.findall(r'href="#(\w+)"', body)), set(re.findall(r'id="(\w+)"', body))
    if refs - ids:
        sys.exit(f"{text}: links to nowhere: {refs - ids}")
    return body


def main():
    shots = {r.stem: screen(r) for r in Path(sys.argv[1]).glob("*.raw")}
    body = page("navod.html", shots, SEL_ENV)
    top = head((('<html lang="en">', '<html lang="cs">'),
                ("<title>How to play Double Rainbow</title>", "<title>Jak se hraje na Double Rainbow</title>"),
                ('"From the Keeper\'s ledger"', '"Ze Strážcovy knihy"'), ('"Try this: "', '"Zkus tohle: "')),
               "Jak hrát na Double Rainbow na M-VAVE FM-1, tlačítko po tlačítku, "
               "s obrázky a poznámkami Strážce. Pro hráče asi od deseti let.",
               "The Czech translation of " + SITE + "/guide/, made by tools/landing/make_navod.py.")
    out = ROOT / "landing" / "navod" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(top + body)
    print(f"guide in Czech: {out.stat().st_size} B -> {out}")


if __name__ == "__main__":
    main()
