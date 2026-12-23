"""Draws every SVG in ../assets. Run: python build/build.py  (needs fonttools, pillow, matplotlib)

Text is converted to outlines, so it looks the same on every machine.
shortcut: uses fonts that ship with Windows + Office, swap the paths below on other systems.
"""
import random
import re
from pathlib import Path
import numpy as np
from contourpy import contour_generator
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
F = "C:/Windows/Fonts/"
BODY = TTFont(F + "ROCCB___.TTF")     # Rockwell Condensed Bold
TITLE = TTFont(F + "BOOKOSB.TTF")     # Bookman Old Style Bold
WALL = [TTFont(F + f) for f in ("BERNHC.TTF", "LTYPEB.TTF", "ROCCB___.TTF", "FRAHVIT.TTF", "BOOKOSB.TTF", "FRAHVIT.TTF")]

K, W, RED, YEL, BLUE, LIT, ORANGE = "#000", "#fff", "#c4161c", "#f2c81c", "#15558f", "#4a97d6", "#f29a1f"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def text(s, x, y, size, fill, font=BODY, anchor="start", track=0):
    cmap, glyphs, k = font.getBestCmap(), font.getGlyphSet(), size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    kern = font["kern"].kernTables[0].kernTable if "kern" in font else {}
    pos, cx = [], 0
    for i, n in enumerate(names):
        pos.append(cx)
        cx += (glyphs[n].width + kern.get((n, names[i + 1]), 0) if i + 1 < len(names) else glyphs[n].width) * k + track
    x -= {"start": 0, "middle": cx / 2, "end": cx}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n, p in zip(names, pos):
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x + p, y)))
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def icon(name, x, y, size, fill):
    d = re.search(r' d="([^"]+)"', (HERE / f"icons/{name}.svg").read_text(encoding="utf8"))[1]
    return f'<path fill="{fill}" transform="translate({x:g} {y:g}) scale({size / 24:g})" d="{d}"/>'


def save(name, w, h, label, body, css=""):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
        f"<style>{css}{STILL}</style>{body}</svg>", encoding="utf8")


def trace(mask):
    """Boolean image -> SVG path, smoothed."""
    im = Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8))
    z = np.pad(np.asarray(im, float), 1)
    d = ""
    for line in contour_generator(z=z).lines(127.5):
        if len(line) > 8:
            d += "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in line[:-1:2] - 1) + "Z"
    return d


def avatar():
    """(whole silhouette, the lit areas inside it)"""
    im = Image.open(HERE / "avatar.jpg").convert("L")
    ink = np.asarray(im) < 128
    flood = Image.fromarray(np.where(ink, 0, 255).astype("uint8")).copy()  # fromarray is read-only, floodfill would silently do nothing
    for corner in ((0, 0), (459, 0)):
        ImageDraw.floodfill(flood, corner, 128)
    body = np.asarray(flood) != 128
    return trace(body), trace(body & ~ink)


LINES = """the build is green and nobody is looking.|read the source, follow the map, knock politely.
an agent writes the code, and another one reads it.|who reads the reader?
somewhere in ten thousand lines of bundle|there is an endpoint with no name.
late night in Mumbai.....burp is open, the chai is cold.
if the scope says no, the answer is no.|check your tokens.
it worked on my machine, so I broke it there too.
every app has a door that somebody forgot to lock.
the prompt said please,|and the agent opened the file.
pin your actions. rotate your keys.|trust nothing that ends in .min.js
200 OK is not always good news.|try it again without the cookie.""".replace("\n", "|").split("|")


def wall(top, bottom):
    """Scattered lines of mixed type. Each glyph is defined once and reused, to keep the file small."""
    rnd, defs, out, y, i = random.Random(7), {}, "", top + 14, 0
    while y < bottom + 10:
        f = i % len(WALL)
        font, size = WALL[f], rnd.choice((25, 28, 31)) - (4 if f in (1, 4) else 0)
        cmap, glyphs, upm = font.getBestCmap(), font.getGlyphSet(), font["head"].unitsPerEm
        track, x, row = upm * (.16 if f in (0, 2) else .02), rnd.randint(-160, 60) * upm / size, ""
        n = i * 3
        while x * size / upm < 1300:
            for ch in LINES[n % len(LINES)]:
                g = cmap[ord(ch)]
                if ch != " ":
                    if (f, g) not in defs:
                        pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
                        glyphs[g].draw(pen)
                        defs[f, g] = (f"g{len(defs)}", pen.getCommands())
                    row += f'<use href="#{defs[f, g][0]}" x="{x:.0f}"/>'
                x += glyphs[g].width + track
            x += rnd.randint(50, 190) * upm / size
            n += 1
        out += f'<g class="d{i % 2}" style="animation-duration:{36 + i * 7 % 25}s"><g transform="translate(0 {y:.0f}) scale({size / upm:.5f} {-size / upm:.5f})">{row}</g></g>'
        y += rnd.choice((20, 26, 30))
        i += 1
    return "".join(f'<path id="{i}" d="{d}"/>' for i, d in defs.values()), out


def specks(x, y, w, h, n, seed=3):
    """Little chips that make flat ink look like worn print."""
    rnd, d = random.Random(seed), ""
    for _ in range(n):
        r = rnd.choice((.8, 1, 1.2, 1.6, 2.6))
        pts = [(rnd.uniform(-r, r) * 1.5, rnd.uniform(-r, r)) for _ in range(4)]
        cx, cy = x + rnd.random() * w, y + rnd.random() * h
        d += "M" + "L".join(f"{cx + a:.1f} {cy + b:.1f}" for a, b in pts) + "Z"
    return d


def label(s, x, y):
    """Boxed credit, as in the opening titles. Returns (svg, right edge)."""
    w = sum(BODY.getGlyphSet()[BODY.getBestCmap()[ord(c)]].width for c in s) * 25 / BODY["head"].unitsPerEm + 2 * len(s) + 18
    return f'<rect x="{x}" y="{y}" width="{w:.0f}" height="32" fill="none" stroke="{ORANGE}" stroke-width="2"/>{text(s, x + 10, y + 24, 25, ORANGE, track=2)}', x + w + 14


def hero():
    body, lit = avatar()
    top, bottom = 58, 392
    defs, lines = wall(top, 268)
    boxes, x = "", 40
    for s in ("SECURITY", "MUMBAI"):
        b, x = label(s, round(x), 14)
        boxes += b
    name = f'<g transform="translate(34 384) scale(.62 1)" stroke="{K}" stroke-width="5" stroke-linejoin="round">{text("GOKUL IYER", 0, 0, 172, K, TITLE)}</g>'
    save("hero", 1200, 420, "Gokul Iyer", f"""<defs>{defs}<clipPath id="c"><rect y="{top}" width="1200" height="{bottom - top}"/></clipPath></defs>
<rect width="1200" height="420" fill="{K}"/><g clip-path="url(#c)"><rect y="{top}" width="1200" height="{bottom - top}" fill="{BLUE}"/>{lines}
<g class="n">{name}</g><path fill="{BLUE}" d="{specks(0, top, 760, bottom - top, 1500)}"/></g><g class="b">{boxes}</g>
<clipPath id="v"><rect width="1200" height="{bottom}"/></clipPath><g clip-path="url(#v)"><g class="f"><g transform="translate(690 6) scale(1.3)"><path d="{body}"/><path fill="{LIT}" d="{lit}"/></g></g></g>""",
         """.d0{animation:d 40s linear infinite alternate}.d1{animation:d 40s linear infinite alternate-reverse}@keyframes d{to{transform:translateX(-150px)}}
.f{animation:f .7s cubic-bezier(.2,.8,.2,1) .5s backwards}@keyframes f{from{transform:translateY(420px)}}
.n{animation:n .6s cubic-bezier(.2,.8,.2,1) .2s backwards}@keyframes n{from{transform:translateX(-760px)}}
.b{animation:b .01s 1.3s backwards}@keyframes b{from{opacity:0}}""")


def tile(name, bg, x, label, art, css):
    """620x400 illustration; x is the left edge of the visible area."""
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} 0 620 400" width="620" height="400" role="img" aria-label="{label}">'
        f'<style>{css}{STILL}</style><rect x="{x}" width="620" height="400" fill="{bg}"/>{art}</svg>', encoding="utf8")


def dida():
    # five nested D's: the project's own logo, with one attack stopped at each layer
    art, css, cy = "", "", 200
    for i in range(5):
        r = 160 - 30 * i
        art += f'<path class="r r{i}" d="M{880 - r} {cy - r}H880A{r} {r} 0 0 1 880 {cy + r}H{880 - r}Z" fill="none" stroke="{K}" stroke-width="13"/>'
    art += f'<rect x="864" y="184" width="32" height="32" fill="{YEL}"/>'
    for i, (order, a) in enumerate(((0, -38), (2, 24), (1, -14), (4, 0), (3, 42))):
        r, t = 160 - 30 * order + 8, i * 1.4
        art += (f'<g transform="rotate({a} 880 {cy}) translate({880 + r} {cy})"><path class="a" style="animation-delay:{t}s" '
                f'd="M0 0L26 -13V-5H92V5H26V13Z" fill="{YEL}"/></g>')
        css += f".r{order}{{animation-delay:{t}s}}"
    css = (".a{animation:hit 7s cubic-bezier(.5,0,1,1) infinite backwards}.r{animation:ring 7s infinite}" + css +
           f"@keyframes hit{{0%{{transform:translateX(420px)}}9%,92%{{transform:none;opacity:1}}98%,100%{{transform:none;opacity:0}}}}"
           f"@keyframes ring{{0%,8%{{stroke:{K}}}9%,13%{{stroke:{YEL}}}20%{{stroke:{K}}}}}")
    tile("dida", RED, 630, "Five nested layers, each stopping an attack", art, css)


def shadow():
    # black text on black: only the moving torch beam makes the endpoints visible
    paths = [("/api/v2/orders", 610, 62), ("/graphql", 960, 84), ("/internal/flags", 690, 132), ("/auth/refresh", 960, 178), ("/admin/export", 610, 204),
             ("wss://live", 850, 262), ("/users/{id}", 620, 320), ("/debug", 1060, 268)]
    art = (f'<clipPath id="c"><rect x="580" width="620" height="400"/></clipPath><g clip-path="url(#c)">'
           f'<path class="b" d="M1200 400L330 150L660 -290Z" fill="{YEL}"/>' + "".join(text(p, x, y, 46, K) for p, x, y in paths) +
           f'</g>')
    tile("shadow-endpoints", K, 580, "A torch beam revealing hidden API paths", art,
         ".b{transform-origin:1200px 400px;animation:sweep 9s ease-in-out infinite alternate}@keyframes sweep{from{transform:rotate(-24deg)}to{transform:rotate(38deg)}}")


def vigil():
    # an eye reads each line as it is written and strikes the bad one
    rows = [(0, 190), (34, 150), (34, 205), (68, 150), (34, 120), (0, 90)]
    art = f'<rect x="920" y="48" width="280" height="352" fill="{K}"/>'
    for i, (dx, w) in enumerate(rows):
        bad = i == 3
        art += f'<rect class="{"bad" if bad else "l"}" style="animation-delay:{0 if bad else i * .7}s" x="{952 + dx}" y="{84 + i * 46}" width="{w}" height="18" fill="{ORANGE if bad else LIT}"/>'
    art += f'<path class="x" d="M1004 231H1188" stroke="{W}" stroke-width="6"/>'
    art += (f'<clipPath id="e"><path id="lid" d="M584 214Q742 10 900 214Q742 418 584 214Z"/></clipPath><use href="#lid" fill="{LIT}"/><g clip-path="url(#e)"><g class="i"><circle cx="742" cy="214" r="70" fill="{K}"/>'
            f'<circle cx="764" cy="196" r="18" fill="{LIT}"/></g></g>')
    tile("vigil", BLUE, 580, "An eye watching code being written and striking one bad line", art,
         ".l{animation:type 8s steps(12) infinite backwards;transform-box:fill-box}.bad{transform-box:fill-box;animation:bad 8s steps(12) infinite}.x{stroke-dasharray:184;animation:x 8s infinite}.i{animation:look 8s ease-in-out infinite}"
         "@keyframes type{0%{transform:scaleX(0)}7%,100%{transform:none}}"
         "@keyframes bad{0%,26%{transform:scaleX(0)}34%,100%{transform:none}}"
         "@keyframes x{0%,38%{stroke-dashoffset:184}43%,100%{stroke-dashoffset:0}}"
         "@keyframes look{0%{transform:translate(18px,-26px)}26%,60%{transform:translate(34px,4px)}80%{transform:translate(18px,26px)}100%{transform:translate(18px,-26px)}}")


def cicd():
    # three pipelines; one stage is unsafe
    art = f'<g fill="none" stroke="{K}" stroke-width="16"><path d="M720 190H1400"/><path d="M800 190L880 90H1400"/><path d="M800 190L880 290H1400"/></g>'
    for x, y in ((730, 190), (930, 90), (1100, 90), (930, 190), (1100, 190), (930, 290)):
        art += f'<circle cx="{x}" cy="{y}" r="28" fill="{YEL}" stroke="{K}" stroke-width="14"/>'
    art += (f'<circle class="ping" cx="1100" cy="290" r="36" fill="none" stroke="{RED}" stroke-width="10"/><circle cx="1100" cy="290" r="38" fill="{RED}"/>'
            f'<path d="M1100 268V294M1100 302V312" stroke="{W}" stroke-width="10"/>')
    for i, p in enumerate(("M730 190H800L880 90H1340", "M730 190H1340", "M730 190H800L880 290H1052")):
        art += f'<circle class="m" style="offset-path:path(\'{p}\');animation-delay:{i * .5}s" r="13" fill="{RED}"/>'
    tile("cicd-analyzer", YEL, 680, "A branching pipeline with one unsafe stage", art,
         ".m{animation:go 4s cubic-bezier(.4,0,.6,1) infinite backwards}@keyframes go{from{offset-distance:0%}80%,to{offset-distance:100%}}"
         ".ping{transform-origin:1100px 290px;animation:ping 4s infinite}@keyframes ping{0%,85%{transform:none;opacity:0}86%{opacity:1}100%{transform:scale(2);opacity:0}}")


def logos():
    for bg, fg, names in ((RED, W, "burpsuite owasp metasploit wireshark kalilinux trivy"), (YEL, K, "python typescript javascript c gnubash graphql"),
                          (BLUE, W, "playwright fastapi flask nextdotjs numpy pandas"), (K, W, "docker linux amazonaws git postman visualstudiocode"),
                          (BLUE, W, "linkedin"), (YEL, K, "gmail")):
        for n in names.split():
            save(f"icon-{n}", 96, 96, n, f'<rect width="96" height="96" fill="{bg}"/>{icon(n, 20, 20, 56, fg)}')


for f in (hero, dida, shadow, vigil, cicd, logos):
    f()
