"""Draws every SVG in ../assets. Run: python build/build.py  (needs fonttools, pillow, matplotlib)

Text is converted to outlines, so it looks the same on every machine.
shortcut: uses fonts that ship with Windows + Office, swap the two paths below on other systems.
"""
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
DISPLAY = TTFont("C:/Windows/Fonts/TCCEB.TTF")    # Tw Cen MT Condensed Extra Bold
BODY = TTFont("C:/Windows/Fonts/FRADMCN.TTF")     # Franklin Gothic Demi Condensed

K, W, RED, YEL, TEAL = "#000", "#fff", "#d3202b", "#f7b50c", "#0a7486"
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
    im = Image.open(HERE / "avatar.jpg").convert("L")
    ink = np.asarray(im) < 128
    flood = Image.fromarray(np.where(ink, 0, 255).astype("uint8")).copy()  # fromarray is read-only, floodfill would silently do nothing
    for corner in ((0, 0), (459, 0)):
        ImageDraw.floodfill(flood, corner, 128)
    return trace(ink), trace(np.asarray(flood) != 128)


def hero():
    ink, body = avatar()
    s = 'transform="translate(664 8) scale(1.2)"'
    save("hero", 1200, 420, "Gokul Iyer", f"""
<defs><path id="b" d="{body}"/><clipPath id="c"><rect width="1200" height="420"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="1200" height="420" fill="{YEL}"/>
<rect class="p" x="720" width="480" height="420" fill="{RED}"/>
<g {s}><g class="f"><use class="e2" href="#b" x="-104" fill="{TEAL}"/><use class="e1" href="#b" x="-52" fill="{K}"/>
<use href="#b" fill="{W}"/><path d="{ink}" fill="{K}" fill-rule="evenodd"/></g></g>
<g class="n1">{text("GOKUL", 52, 200, 224, K, DISPLAY)}</g><g class="n2">{text("IYER", 52, 372, 224, K, DISPLAY)}</g>
<rect class="w w1" width="1200" height="141" fill="{K}"/><rect class="w w2" y="140" width="1200" height="141" fill="{TEAL}"/><rect class="w w3" y="280" width="1200" height="140" fill="{RED}"/></g>""",
f""".w{{transform:translateX(1200px);animation:wipe .9s cubic-bezier(.7,0,.2,1) backwards}}.w1{{animation-delay:.15s}}.w2{{animation-delay:.35s}}.w3{{animation-delay:.55s}}
.p{{animation:drop .6s cubic-bezier(.2,.8,.2,1) .9s backwards}}.f{{animation:up .7s cubic-bezier(.2,.8,.2,1) 1.2s backwards}}
.e1{{animation:e1 .6s cubic-bezier(.2,.8,.2,1) 1.8s backwards}}.e2{{animation:e2 .8s cubic-bezier(.2,.8,.2,1) 1.8s backwards}}
.n1,.n2{{animation:side .5s cubic-bezier(.2,.8,.2,1) 1.3s backwards}}.n2{{animation-delay:1.45s}}
@keyframes wipe{{from{{transform:none}}}}@keyframes drop{{from{{transform:translateY(-560px)}}}}@keyframes up{{from{{transform:translateY(480px)}}}}
@keyframes e1{{from{{transform:translateX(52px)}}}}@keyframes e2{{from{{transform:translateX(104px)}}}}@keyframes side{{from{{transform:translateX(-640px)}}}}""")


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
        art += f'<path class="r r{i}" d="M{880 - r} {cy - r}H880A{r} {r} 0 0 1 880 {cy + r}H{880 - r}Z" fill="none" stroke="{W}" stroke-width="13"/>'
    art += f'<rect x="864" y="184" width="32" height="32" fill="{YEL}"/>'
    for i, (order, a) in enumerate(((0, -38), (2, 24), (1, -14), (4, 0), (3, 42))):
        r, t = 160 - 30 * order + 8, i * 1.4
        art += (f'<g transform="rotate({a} 880 {cy}) translate({880 + r} {cy})"><path class="a" style="animation-delay:{t}s" '
                f'd="M0 0L26 -13V-5H92V5H26V13Z" fill="{K}"/></g>')
        css += f".r{order}{{animation-delay:{t}s}}"
    css = (".a{animation:hit 7s cubic-bezier(.5,0,1,1) infinite backwards}.r{animation:ring 7s infinite}" + css +
           f"@keyframes hit{{0%{{transform:translateX(420px)}}9%,92%{{transform:none;opacity:1}}98%,100%{{transform:none;opacity:0}}}}"
           f"@keyframes ring{{0%,8%{{stroke:{W}}}9%,13%{{stroke:{YEL}}}20%{{stroke:{W}}}}}")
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
        art += f'<rect class="{"bad" if bad else "l"}" style="animation-delay:{0 if bad else i * .7}s" x="{952 + dx}" y="{84 + i * 46}" width="{w}" height="18" fill="{RED if bad else W}"/>'
    art += f'<path class="x" d="M1004 231H1188" stroke="{YEL}" stroke-width="8"/>'
    art += (f'<clipPath id="e"><path id="lid" d="M584 214Q742 10 900 214Q742 418 584 214Z"/></clipPath><use href="#lid" fill="{W}"/><g clip-path="url(#e)"><g class="i"><circle cx="742" cy="214" r="70" fill="{K}"/>'
            f'<circle cx="764" cy="196" r="18" fill="{YEL}"/></g></g>')
    tile("vigil", TEAL, 580, "An eye watching code being written and striking one bad line", art,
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
                          (TEAL, W, "playwright fastapi flask nextdotjs numpy pandas"), (K, W, "docker linux amazonaws git postman visualstudiocode"),
                          (RED, W, "bugcrowd"), (TEAL, W, "linkedin"), (YEL, K, "gmail")):
        for n in names.split():
            save(f"icon-{n}", 96, 96, n, f'<rect width="96" height="96" fill="{bg}"/>{icon(n, 20, 20, 56, fg)}')


for f in (hero, dida, shadow, vigil, cicd, logos):
    f()
