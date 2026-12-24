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

K, W, RED, YEL, BLUE, LIT, ORANGE, PINK = "#000", "#fff", "#c4161c", "#f2c81c", "#15558f", "#4a97d6", "#f29a1f", "#b3207f"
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
    im.paste(255, (332, 74, 364, 136))  # drop the small lines beside the hand, they clash with text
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
    rnd, defs, out, y, i = random.Random(7), {}, "", top + 25, 0
    while y < bottom:
        f = i % len(WALL)
        font, size = WALL[f], rnd.choice((24, 26, 28)) - (4 if f in (1, 4) else 0)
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
        y += 29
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
    defs, lines = wall(top, 262)
    boxes, x = "", 40
    for s in ("SECURITY", "MUMBAI"):
        b, x = label(s, round(x), 14)
        boxes += b
    name = f'<g transform="translate(34 384) scale(.62 1)" stroke="{K}" stroke-width="5" stroke-linejoin="round">{text("GOKUL IYER", 0, 0, 165, K, TITLE, track=10)}</g>'
    save("hero", 1200, 420, "Gokul Iyer", f"""<defs>{defs}<clipPath id="c"><rect y="{top}" width="1200" height="{bottom - top}"/></clipPath></defs>
<rect width="1200" height="420" fill="{K}"/><g clip-path="url(#c)"><rect y="{top}" width="1200" height="{bottom - top}" fill="{BLUE}"/>{lines}
<g class="f"><path transform="translate(690 6) scale(1.3)" d="{body}" stroke="{BLUE}" stroke-width="9"/></g><g class="n">{name}</g><path fill="{BLUE}" d="{specks(0, 266, 790, bottom - 266, 700)}"/></g><g class="b">{boxes}</g>
<clipPath id="v"><rect width="1200" height="{bottom}"/></clipPath><g clip-path="url(#v)"><g class="f"><g transform="translate(690 6) scale(1.3)"><path d="{body}"/><path fill="{LIT}" d="{lit}"/></g></g></g>""",
         """.d0{animation:d 40s linear infinite alternate}.d1{animation:d 40s linear infinite alternate-reverse}@keyframes d{to{transform:translateX(-150px)}}
.f{animation:f .7s cubic-bezier(.2,.8,.2,1) .5s backwards}@keyframes f{from{transform:translateY(420px)}}
.n{animation:n .6s cubic-bezier(.2,.8,.2,1) .2s backwards}@keyframes n{from{transform:translateX(-760px)}}
.b{animation:b .01s 1.3s backwards}@keyframes b{from{opacity:0}}""")


def scene(name, label, bg, art, css=""):
    save(name, 1200, 340, label, f'<clipPath id="z"><rect width="1200" height="340"/></clipPath><g clip-path="url(#z)"><rect width="1200" height="340" fill="{bg}"/>{art}</g>', css)


def person(scale, x, y, lit):
    body, light = avatar()
    return f'<g transform="translate({x} {y}) scale({scale})"><path d="{body}"/><path fill="{lit}" d="{light}"/></g>'


def dida():
    # someone calm in the middle of five walls (the D from the project logo) while knives stop at each one
    cx, cy, dark, art, css = 560, 190, "#8d0d13", "", ""
    for i in range(5):
        r = 460 - 82 * i
        art += f'<path class="r r{i}" d="M{cx - r} {cy - r}H{cx}A{r} {r} 0 0 1 {cx} {cy + r}H{cx - r}Z" fill="{RED if i % 2 else dark}" stroke="{K}" stroke-width="7"/>'
    art += person(.66, 398, 40, "#f4574e")
    knife = "M0 0L58 -11L66 -11V-17H74V-8H122Q130 0 122 8H74V17H66V9L58 9Z"
    for i, (wall, a) in enumerate(((0, -14), (2, 13), (1, 3), (3, -21), (0, 17))):
        r, t = 460 - 82 * wall, i * 1.3
        art += (f'<g transform="rotate({a} {cx} {cy}) translate({cx + r - 10} {cy})"><g class="k" style="animation-delay:{t:.1f}s"><path d="{knife}"/>'
                f'<path d="M4 -1L58 -8V-1Z" fill="{YEL}"/></g></g>')
        css += f".r{wall}{{animation-delay:{t:.1f}s}}"
    scene("dida", "A person standing calmly behind five walls while knives stop at each one", RED, art,
          ".k{animation:k 8s cubic-bezier(.5,0,1,1) infinite backwards}.r{animation:r 8s infinite}" + css +
          f"@keyframes k{{0%{{transform:translateX(760px)}}7%,92%{{transform:none;opacity:1}}97%,100%{{transform:none;opacity:0}}}}@keyframes r{{0%,6.5%{{stroke:{K}}}7%,9%{{stroke:{YEL}}}14%{{stroke:{K}}}}}")


def shadow():
    # black text on black: only the light from the glasses makes the endpoints visible
    rows = (("/api/v2/orders", "/internal/flags", "/graphql"), ("wss://live/feed", "/auth/refresh", "/debug"), ("/admin/export", "/users/{id}/notes", "/v1/keys"),
            ("/graphql?query=", "/staging/login", "/cart/undo"), ("/.env.json", "/api/internal/users", "/beta"))
    art = f'<path class="b" d="M330 158L1500 -190V480Z" fill="{YEL}"/>'
    for i, row in enumerate(rows):
        x = 600 - i % 2 * 70
        for t in row:
            f = WALL[(i * 2 + len(t)) % 5]
            art += text(t, x, 66 + i * 60, 40, K, f)
            x += sum(f.getGlyphSet()[f.getBestCmap()[ord(c)]].width for c in t) * 40 / f["head"].unitsPerEm + 46
    scene("shadow-endpoints", "Light from a pair of glasses revealing hidden API paths in the dark", K, art + person(1.3, 0, -22, YEL),
          ".b{transform-origin:330px 158px;animation:b 10s ease-in-out infinite alternate}@keyframes b{from{transform:rotate(-9deg)}to{transform:rotate(9deg)}}")


def vigil():
    # code reflected in the glasses, the bad line gets struck out
    hair = "M0 0H1200V120L1150 210L1120 96L1050 168L1010 84L900 150L850 66L760 128L700 58L640 176L590 70L500 138L455 62L350 158L310 80L200 176L160 92L70 236L0 130Z"
    art, widths = "", (150, 96, 180, 120, 66, 170, 110, 140)
    for n, x in ((0, 400), (1, 800)):
        code = ""
        for k in range(16):
            w, y = widths[(k + n * 3) % 8], 40 + k * 34
            bad = k % 8 == 5 - n * 3
            code += f'<rect x="{x - 104 + k * 5 % 3 * 22}" y="{y}" width="{w}" height="12" fill="{ORANGE if bad else LIT}"/>'
            if bad:
                code += f'<path d="M{x - 116} {y + 6}H{x + 110}" stroke="{W}" stroke-width="4"/>'
        art += (f'<clipPath id="l{n}"><circle cx="{x}" cy="196" r="128"/></clipPath><circle cx="{x}" cy="196" r="128" fill="{BLUE}"/><g clip-path="url(#l{n})">'
                f'<g class="i"><circle cx="{x}" cy="204" r="62"/></g><g class="c">{code}</g><path d="M{x - 130} 150Q{x} 78 {x + 130} 150V60H{x - 130}Z"/></g>'
                f'<circle cx="{x}" cy="196" r="128" fill="none" stroke="{K}" stroke-width="17"/>')
    art += f'<path d="M526 180Q600 138 674 180M272 180L0 128M928 180L1200 128" fill="none" stroke="{K}" stroke-width="17"/><path d="M612 262L628 306L598 312" fill="none" stroke="{K}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>'
    scene("vigil", "Close-up of a pair of glasses with code reflected in them and one line struck out", LIT, art + f'<path d="{hair}"/>',
          ".c{animation:c 14s linear infinite}@keyframes c{to{transform:translateY(-272px)}}.i{animation:i 7s ease-in-out infinite}@keyframes i{0%,40%,to{transform:none}50%,90%{transform:translateX(-18px)}}")


def cicd():
    # a rail yard at night: three lines in, one of them is broken and the signal catches it
    vx, vy, dark, lit = 640, 96, "#5a0d42", "#e667b4"
    rnd, sky, x = random.Random(4), "", 0
    while x < 1200:
        w, h = rnd.randint(34, 90), rnd.randint(14, 66)
        sky += f"M{x} {vy + 2}V{vy - h}H{x + w}V{vy + 2}Z"
        x += w
    art = f'<circle cx="860" cy="70" r="54" fill="{lit}"/><rect y="{vy}" width="1200" height="260" fill="{dark}"/><path d="{sky}"/>'

    def at(c, d):  # c: sideways position, d: 0 at the horizon .. 1 at the bottom edge
        return vx + (c - vx) * d, vy + 244 * d
    for n, c in enumerate((150, 640, 1130)):
        d = .05
        while d < 1.12:
            (ax, y), (bx, _) = at(c - 118, d), at(c + 118, d)
            if not (n == 2 and .52 < d < .74):
                art += f'<path d="M{ax:.0f} {y:.0f}H{bx:.0f}" stroke="{K}" stroke-width="{16 * d:.1f}"/>'
            d *= 1.17
        for side in (-72, 72):
            for a, b in (((0, .52), (.74, 1.1)) if n == 2 else ((0, 1.1),)):
                (x1, y1), (x2, y2) = at(c + side - 7, a), at(c + side - 7, b)
                (x3, y3), (x4, y4) = at(c + side + 7, b), at(c + side + 7, a)
                art += f'<path fill="{lit}" d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}L{x3:.1f} {y3:.1f}L{x4:.1f} {y4:.1f}Z"/>'
    # train front, drawn at full size around the point where it touches the rails
    train = (f'<path d="M-100 0V-196Q-100 -236 -60 -236H60Q100 -236 100 -196V0L76 22H-76Z" stroke="{lit}" stroke-width="5"/><path d="M-78 -196H-8V-122H-78ZM8 -196H78V-122H8Z" fill="{lit}"/>'
             f'<path d="M-46 -222H46V-206H-46Z" fill="{ORANGE}"/><circle cx="-62" cy="-50" r="17" fill="{YEL}"/><circle cx="62" cy="-50" r="17" fill="{YEL}"/>')
    x, y = at(1130, .4)
    art += f'<g transform="translate({x:.0f} {y:.0f}) scale(.4)">{train}</g>'
    x, y = at(150, 1)
    art += f'<g class="t" style="transform-origin:{vx}px {vy}px"><g transform="translate({x:.0f} {y:.0f})">{train}</g></g>'
    art += f'<path d="M1078 340V120M1050 60H1106V136H1050Z" stroke="{K}" stroke-width="10"/><circle class="s" cx="1078" cy="82" r="15" fill="{ORANGE}"/><circle cx="1078" cy="115" r="13" fill="{dark}"/>'
    scene("cicd-analyzer", "A rail yard where a signal has stopped a train before a broken track", PINK, art,
          ".t{animation:t 7s cubic-bezier(.75,0,.9,.6) infinite}@keyframes t{0%{transform:scale(.04)}70%,to{transform:scale(1.9)}}.s{animation:s 1.2s steps(2) infinite}@keyframes s{from{opacity:1}to{opacity:.1}}")


def records():
    # tools as jazz LPs: flat sleeve, one bold shape, the vinyl slides out
    crates = ((RED, W, "burpsuite:Burp Suite owasp:OWASP ZAP metasploit:Metasploit wireshark:Wireshark kalilinux:Kali trivy:Trivy"),
              (YEL, K, "python:Python typescript:TypeScript javascript:JavaScript c:C gnubash:Bash graphql:GraphQL"),
              (BLUE, W, "playwright:Playwright fastapi:FastAPI flask:Flask nextdotjs:Next.js numpy:NumPy pandas:Pandas"),
              (PINK, W, "docker:Docker linux:Linux amazonaws:AWS git:Git postman:Postman visualstudiocode:VS Code"))
    shapes = ("M0 0H96L40 172H0Z", "M0 120H172V60L0 100Z", "M172 0V172H120V0ZM104 0V172H92V0Z", "M172 172A172 172 0 0 0 0 0V172Z", "M0 0H172V34H0ZM0 46H172V54H0Z", "M172 0L0 172H172Z")
    for bg, fg, items in crates:
        shade = {RED: "#8d0d13", YEL: "#dd9a12", BLUE: "#0c3963", PINK: "#74104f"}[bg]
        for i, (n, label) in enumerate(re.findall(r"(\w+):(.+?)(?= \w+:|$)", items)):
            grooves = "".join(f'<circle cx="136" cy="86" r="{r}" fill="none" stroke="#4a505a" stroke-width="1.5"/>' for r in (78, 68, 58, 48, 38))
            disc = f'<g class="v" style="animation-delay:{i * .12:.2f}s"><g class="q"><circle cx="136" cy="86" r="79" fill="#23272e"/>{grooves}<path d="M136 86L196 36A78 78 0 0 1 211 64Z" fill="#7a828e"/><path d="M136 86L76 136A78 78 0 0 1 61 108Z" fill="#7a828e"/><circle cx="136" cy="86" r="26" fill="{bg}"/><circle cx="136" cy="86" r="4"/></g></g>'
            save(f"lp-{n}", 220, 172, label, f'{disc}<rect width="172" height="172" fill="{bg}"/><path d="{shapes[i]}" fill="{shade}"/>{icon(n, 46, 28, 80, fg)}{text(label, 86, 152, 31, fg, anchor="middle")}',
                 ".v{animation:v .7s cubic-bezier(.2,.8,.2,1) backwards}@keyframes v{from{transform:translateX(-46px)}}.q{transform-origin:136px 86px;animation:q 6s linear infinite}@keyframes q{to{transform:rotate(1turn)}}")


def logos():
    for bg, fg, n in ((BLUE, W, "linkedin"), (YEL, K, "gmail")):
        save(f"icon-{n}", 96, 96, n, f'<rect width="96" height="96" fill="{bg}"/>{icon(n, 20, 20, 56, fg)}')


for f in (hero, dida, shadow, vigil, cicd, records, logos):
    f()
