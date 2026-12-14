#!/usr/bin/env python3
"""
Ratna Babu · GitHub profile art generator
==========================================

Every image in the README is drawn by this one file. No third-party card services.

    python3 generator/build.py                      # rebuild all static art (dark + light)
    python3 generator/build.py signals              # refresh live GitHub stats (needs GITHUB_TOKEN)
    python3 generator/build.py signals --sample     # stats card with random sample data (local preview only)
    python3 generator/build.py signals --placeholder

Only the Python standard library is required. If `fonttools` + `brotli` are installed,
the embedded fonts are subset per image, which makes the files much smaller.

Edit PROFILE below and re-run to change any of the text.
"""
from __future__ import annotations

import base64
import colorsys
import datetime as dt
import io
import json
import math
import os
import random
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FONT_DIR = HERE / "fonts"
ASSETS = ROOT / "assets"
GENERATED = ASSETS / "generated"

# ─────────────────────────────────────────────────────────────────────────────
#  Content
# ─────────────────────────────────────────────────────────────────────────────
PROFILE = {
    "login": "Ratna-Babu",
    "first": "Ratna",
    "last": "Babu",
    "roles": ["Full-Stack Developer", "AI Enthusiast", "Open-Source Contributor"],
    "typing": [
        "building AI-powered web applications",
        "learning ML, deep learning & AI agents",
        "shipping with Python · React · Next.js",
        "debugging with console.log & chai",
    ],
    # (label, lines of the statement, gem, icon). Lines are wrapped by hand.
    # A part wrapped in `backticks` is set in the mono face.
    "about": [
        ("NOW BUILDING", ["AI-powered web", "applications"], "sapphire", "build"),
        ("NOW LEARNING", ["Machine learning,", "deep learning", "& AI agents"], "amethyst", "neural"),
        ("OPEN TO COLLABORATE", ["Open-source AI", "+ web dev projects"], "emerald", "venn"),
        ("ASK ME ABOUT", ["Python, React", "& Next.js"], "aqua", "chat"),
        ("FUN FACT", ["I debug with", "`console.log` & chai"], "topaz", "chai"),
        ("NEXT QUEST", ["Master DSA &", "contribute more", "to open source"], "ruby", "tree"),
    ],
    # Periodic table, in reading order (left→right, top→bottom).
    "elements": [
        ("Py", "Python", "lang"), ("Re", "React", "front"),
        ("Js", "JavaScript", "lang"), ("Ts", "TypeScript", "lang"),
        ("Nx", "Next.js", "front"), ("Ht", "HTML", "front"), ("Cs", "CSS", "front"),
        ("Tw", "Tailwind", "front"), ("Vi", "Vite", "front"),
        ("Jv", "Java", "lang"), ("C", "C", "lang"),
        ("No", "Node.js", "back"), ("Ex", "Express", "back"), ("Dj", "Django", "back"),
        ("Fl", "Flask", "back"), ("Fa", "FastAPI", "back"),
        ("C++", "C++", "lang"), ("Mg", "MongoDB", "data"), ("My", "MySQL", "data"),
        ("Fb", "Firebase", "data"), ("Sb", "Supabase", "data"),
        ("Gi", "Git", "tools"), ("Gh", "GitHub", "tools"), ("Vs", "VS Code", "tools"),
        ("Fg", "Figma", "tools"), ("Ps", "Photoshop", "tools"),
    ],
    "families": [
        ("lang", "LANGUAGES", "sapphire"),
        ("front", "FRONTEND", "amethyst"),
        ("back", "BACKEND", "emerald"),
        ("data", "DATA & CLOUD", "topaz"),
        ("tools", "TOOLS", "ruby"),
    ],
    # (icon, label, small caption, gem). The actual links live in README.md.
    "links": [
        ("email", "Email", "say hello", "sapphire"),
        ("linkedin", "LinkedIn", "in/ratna-babu", "amethyst"),
        ("portfolio", "Portfolio", "ratna-babu-portfolio.vercel.app", "emerald"),
    ],
}

# ─────────────────────────────────────────────────────────────────────────────
#  Themes
# ─────────────────────────────────────────────────────────────────────────────
THEMES = {
    "dark": {
        "name": "dark",
        "ink": "#F2EFE9", "ink2": "#C9CDD4", "muted": "#8A919B",
        "faint": "#30363F", "hair": "#262C35",
        "panel": "#FFFFFF", "panel_op": 0.028,
        "accent": "#B49BFF",
        "gems": {"sapphire": "#78A3FF", "amethyst": "#B69AFF", "emerald": "#4FD9AA",
                 "topaz": "#FFC56B", "ruby": "#FF7A9C", "aqua": "#66DCEC"},
        "ramp": [("#F2EFE9", 0.07), ("#3A2E7C", 1), ("#6650DE", 1), ("#6FA0FF", 1), ("#86F2DC", 1)],
        "glow": "#6B4CFF", "glow_op": 0.32,
        "gem_l": 0.0, "dot_op": 0.17,
    },
    "light": {
        "name": "light",
        "ink": "#17191E", "ink2": "#3D434C", "muted": "#66707B",
        "faint": "#D2D7DD", "hair": "#E3E7EB",
        "panel": "#0D1117", "panel_op": 0.022,
        "accent": "#6A44DF",
        "gems": {"sapphire": "#2E62E6", "amethyst": "#7446DF", "emerald": "#0C9365",
                 "topaz": "#B57400", "ruby": "#D6365F", "aqua": "#0A8BA0"},
        "ramp": [("#17191E", 0.06), ("#DCD3FF", 1), ("#AE95F6", 1), ("#6D57E5", 1), ("#3A2AA8", 1)],
        "glow": "#8B6CFF", "glow_op": 0.17,
        "gem_l": -0.03, "dot_op": 0.22,
    },
}

W = 900  # every card shares one width so the README reads as one column

# ─────────────────────────────────────────────────────────────────────────────
#  Fonts (Instrument Serif, JetBrains Mono, Noto Serif Devanagari · all SIL OFL)
# ─────────────────────────────────────────────────────────────────────────────
FACES = {
    "serif": ("RB Serif", "serif.woff2", "normal", 400, "fs"),
    "serif-italic": ("RB Serif", "serif-italic.woff2", "italic", 400, "fsi"),
    "mono": ("RB Mono", "mono.woff2", "normal", 400, "fm"),
    "mono-bold": ("RB Mono", "mono-bold.woff2", "normal", 600, "fmb"),
    "deva": ("RB Deva", "devanagari.woff2", "normal", 400, "fd"),
}
STACKS = {
    "RB Serif": "'RB Serif',Georgia,'Times New Roman',serif",
    "RB Mono": "'RB Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace",
    "RB Deva": "'RB Deva','Noto Serif Devanagari',serif",
}
_font_cache: dict = {}


def _font_bytes(key: str, chars: set) -> bytes:
    text = "".join(sorted(chars | {" "}))
    if (key, text) in _font_cache:
        return _font_cache[(key, text)]
    data = (FONT_DIR / FACES[key][1]).read_bytes()
    try:  # optional: subset to just the glyphs this image uses
        from fontTools import subset
        from fontTools.ttLib import TTFont

        font = TTFont(io.BytesIO(data))
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["*"]
        opts.name_IDs = ["*"]
        opts.notdef_outline = True
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = "woff2"
        font.save(buf)
        data = buf.getvalue()
    except Exception:
        pass  # no fonttools/brotli → embed the shipped (already small) subset
    _font_cache[(key, text)] = data
    return data


# ─────────────────────────────────────────────────────────────────────────────
#  Tiny SVG toolkit
# ─────────────────────────────────────────────────────────────────────────────
def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def n(v) -> str:
    if isinstance(v, int):
        return str(v)
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(p) -> str:
    return f"{n(p[0])},{n(p[1])}"


def hsl(h: float, s: float, l: float) -> str:
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, max(0, min(1, l)), max(0, min(1, s)))
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


BASE_CSS = """
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes glint{0%{opacity:0}5%{opacity:.62}13%{opacity:0}100%{opacity:0}}
@keyframes sparkle{0%,100%{transform:scale(0) rotate(0deg);opacity:0}7%{transform:scale(1) rotate(45deg);opacity:1}15%{transform:scale(0) rotate(90deg);opacity:0}}
@keyframes trace{from{stroke-dashoffset:140}to{stroke-dashoffset:-900}}
@keyframes breathe{0%,100%{opacity:.55}50%{opacity:1}}
.sp{transform-box:fill-box;transform-origin:center;animation:sparkle 6s ease-in-out infinite;opacity:0}
.gl{opacity:0;animation:glint 6.5s ease-in-out infinite}
.trace{stroke-dasharray:110 2000;animation:trace 7s cubic-bezier(.6,0,.4,1) infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


class Doc:
    def __init__(self, w: int, h: int, theme: dict, title: str, desc: str = ""):
        self.w, self.h, self.t = w, h, theme
        self.title, self.desc = title, desc
        self.defs: list = []
        self.css: list = []
        self.body: list = []
        self.used: dict = {}
        self._n = 0

    def uid(self, p="u") -> str:
        self._n += 1
        return f"{p}{self._n}"

    def use(self, font: str, s: str):
        self.used.setdefault(font, set()).update(s)

    def add(self, *parts: str):
        self.body.extend(parts)

    def render(self) -> str:
        faces, classes = [], []
        for key in sorted(self.used):
            fam, _, style, weight, _cls = FACES[key]
            b64 = base64.b64encode(_font_bytes(key, self.used[key])).decode()
            faces.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{b64}) format('woff2');"
                         f"font-style:{style};font-weight:{weight}}}")
        for key, (fam, _, style, weight, cls) in FACES.items():
            classes.append(f".{cls}{{font-family:{STACKS[fam]};font-style:{style};font-weight:{weight}}}")
        css = "".join(faces) + "".join(classes) + BASE_CSS + "".join(self.css)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" fill="none" role="img" aria-labelledby="title desc">'
                f'<title id="title">{esc(self.title)}</title><desc id="desc">{esc(self.desc)}</desc>'
                f"<style>{css}</style><defs>{''.join(self.defs)}</defs>{''.join(self.body)}</svg>")


def T(d: Doc, x, y, s, font="mono", size=12, fill=None, anchor=None, ls=None, op=None, cls="", attrs="") -> str:
    """A <text>. `s` is a str, or a list of (text, font, extra-attrs) runs that become <tspan>s."""
    a = [f'x="{n(x)}" y="{n(y)}"', f'class="{(FACES[font][4] + " " + cls).strip()}"', f'font-size="{n(size)}"']
    if fill:
        a.append(f'fill="{fill}"')
    if anchor:
        a.append(f'text-anchor="{anchor}"')
    if ls is not None:
        a.append(f'letter-spacing="{n(ls)}"')
    if op is not None:
        a.append(f'opacity="{n(op)}"')
    if attrs:
        a.append(attrs)
    if isinstance(s, str):
        d.use(font, s)
        inner = esc(s)
    else:
        parts = []
        for txt, f2, extra in s:
            d.use(f2, txt)
            parts.append(f'<tspan class="{FACES[f2][4]}" {extra}>{esc(txt)}</tspan>')
        inner = "".join(parts)
    return f"<text {' '.join(a)}>{inner}</text>"


def diamond(x, y, r, fill, extra="") -> str:
    return f'<path d="M{n(x)} {n(y - r)}L{n(x + r)} {n(y)}L{n(x)} {n(y + r)}L{n(x - r)} {n(y)}Z" fill="{fill}" {extra}/>'


def star4(x, y, s, fill, delay=0.0) -> str:
    k = 0.2 * s
    p = f"M0 {n(-s)}L{n(k)} {n(-k)}L{n(s)} 0L{n(k)} {n(k)}L0 {n(s)}L{n(-k)} {n(k)}L{n(-s)} 0L{n(-k)} {n(-k)}Z"
    return (f'<g transform="translate({n(x)} {n(y)})"><path class="sp" d="{p}" fill="{fill}" '
            f'style="animation-delay:{delay:.2f}s"/></g>')


def arrow_ne(x, y, s, color, sw=1.6) -> str:
    return (f'<path d="M{n(x - s)} {n(y + s)}L{n(x + s)} {n(y - s)}M{n(x - s * .3)} {n(y - s)}H{n(x + s)}V{n(y + s * .3)}" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


# ─────────────────────────────────────────────────────────────────────────────
#  Shared pieces
# ─────────────────────────────────────────────────────────────────────────────
def section_header(d: Doc, num: str, title: str, caption: str, y0: float = 0) -> None:
    t = d.t
    d.add(
        T(d, 36, y0 + 58, num, "mono-bold", 13, t["accent"], ls=1),
        T(d, 66, y0 + 63, title, "serif", 52, t["ink"]),
        T(d, 864, y0 + 58, caption, "mono", 10.5, t["muted"], anchor="end", ls=2.2),
        f'<line x1="36" y1="{y0 + 84}" x2="864" y2="{y0 + 84}" stroke="{t["faint"]}"/>',
        f'<line class="trace" x1="36" y1="{y0 + 84}" x2="864" y2="{y0 + 84}" stroke="{t["accent"]}" '
        f'stroke-width="1.6" stroke-linecap="round"/>',
    )


def gem(d: Doc, cx, cy, R, *, glints=True, sparkles=True, period=6.5, glow=True) -> str:
    """Crown view of a round brilliant: table + 8 star + 8 kite + 16 upper-girdle facets (33)."""
    t = d.t
    rt, rs = 0.53 * R, 0.80 * R
    LA = 225  # light from the upper left

    def P(r, a):
        a = math.radians(a)
        return (cx + r * math.cos(a), cy + r * math.sin(a))

    def poly(pts):
        return "M" + "L".join(pt(p) for p in pts) + "Z"

    facets = []
    for k in range(8):
        a = 45 * k
        facets.append(("star", poly([P(rt, a - 22.5), P(rt, a + 22.5), P(rs, a)]), a, k))
    for k in range(8):
        b = 22.5 + 45 * k
        facets.append(("kite", poly([P(rt, b), P(rs, b - 22.5), P(R, b), P(rs, b + 22.5)]), b, k))
    for k in range(8):
        a = 45 * k
        S, G, Gl, Gr = P(rs, a), P(R, a), P(R, a - 22.5), P(R, a + 22.5)
        facets.append(("ugl", f"M{pt(S)}L{pt(Gl)}A{n(R)} {n(R)} 0 0 1 {pt(G)}Z", a - 11.25, 2 * k))
        facets.append(("ugr", f"M{pt(S)}L{pt(G)}A{n(R)} {n(R)} 0 0 1 {pt(Gr)}Z", a + 11.25, 2 * k + 1))

    fire = {3: (188, .82, .62), 6: (334, .80, .64), 10: (44, .90, .62), 13: (158, .72, .56)}

    def shade(kind, ang, idx):
        base = {"star": .57, "kite": .43, "ugl": .49, "ugr": .33}[kind]
        L = base + .21 * math.cos(math.radians(ang - LA)) + t["gem_l"]
        if kind == "star":
            L += .05 if idx % 2 else -.03
        h, s = 248 + 20 * math.sin(math.radians(ang * 2 + 30)), .68
        if kind in ("ugl", "ugr") and idx in fire:
            h, s, L = fire[idx]
            L += t["gem_l"]
        return hsl(h, s, max(.14, min(.86, L)))

    gid = d.uid("gem")
    table = poly([P(rt, 22.5 + 45 * k) for k in range(8)])
    d.defs.append(
        f'<linearGradient id="{gid}t" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{hsl(236, .62, .80 + t["gem_l"])}"/>'
        f'<stop offset=".55" stop-color="{hsl(250, .60, .55 + t["gem_l"])}"/>'
        f'<stop offset="1" stop-color="{hsl(262, .62, .34 + t["gem_l"])}"/></linearGradient>'
        f'<radialGradient id="{gid}g"><stop offset="0" stop-color="{t["glow"]}" stop-opacity="{t["glow_op"]}"/>'
        f'<stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="{gid}c"><path d="{table}"/></clipPath>'
        f'<linearGradient id="{gid}b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    )
    d.css.append(
        f"@keyframes {gid}sw{{0%,55%{{transform:translateX({n(-1.6 * R)}px) rotate(-32deg)}}"
        f"85%,100%{{transform:translateX({n(1.6 * R)}px) rotate(-32deg)}}}}"
        f".{gid}sw{{transform-box:fill-box;transform-origin:center;animation:{gid}sw {period:.1f}s ease-in-out infinite}}"
    )
    out = []
    if glow:
        out.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(R * 1.75)}" fill="url(#{gid}g)"/>')
    stroke = 'stroke="#FFFFFF" stroke-opacity=".34" stroke-width=".8" stroke-linejoin="round"'
    for kind, dd, ang, idx in facets:
        out.append(f'<path d="{dd}" fill="{shade(kind, ang, idx)}" {stroke}/>')
    out.append(f'<path d="{table}" fill="url(#{gid}t)" {stroke}/>')
    out.append(f'<g clip-path="url(#{gid}c)"><rect class="{gid}sw" x="{n(cx - .22 * R)}" y="{n(cy - 1.2 * R)}" '
               f'width="{n(.44 * R)}" height="{n(2.4 * R)}" fill="url(#{gid}b)" opacity=".7"/></g>')
    out.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(R)}" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="1.3"/>')
    if glints:
        for kind, dd, ang, idx in facets:
            off = {"star": 0, "kite": .18, "ugl": .34, "ugr": .34}[kind]
            delay = ((ang - 180) % 360) / 360 * period * .8 + off
            out.append(f'<path class="gl" d="{dd}" fill="#FFFFFF" '
                       f'style="animation-delay:{delay:.2f}s;animation-duration:{period:.1f}s"/>')
    if sparkles:
        for (r, a, s, dl) in [(rt, 202.5, R * .13, .2), (R, 300, R * .10, 1.9), (rs, 90, R * .085, 3.4),
                              (R * .18, 230, R * .07, 4.6), (R * .98, 160, R * .08, 2.8)]:
            x, y = P(r, a)
            out.append(star4(x, y, s, "#FFFFFF", dl))
    return "".join(out)


# ─────────────────────────────────────────────────────────────────────────────
#  HERO
# ─────────────────────────────────────────────────────────────────────────────
def typing(d: Doc, x, y, phrases, size, color, cursor) -> str:
    """Typewriter that types, holds and back-spaces each phrase (SMIL, works inside <img>)."""
    cw = 0.6 * size  # JetBrains Mono advance = 600/1000 em
    t_type, t_del, hold, gap = 0.055, 0.022, 2.4, 0.5
    ev, t = [], 0.0
    for i, p in enumerate(phrases):
        for k in range(len(p) + 1):
            ev.append((t, i, k))
            t += t_type if k < len(p) else hold
        for k in range(len(p) - 1, -1, -1):
            ev.append((t, i, k))
            t += t_del
        t += gap
    total = t
    # rotate the loop so t=0 lands on the first phrase fully typed (still renders show text)
    t0 = next(e[0] for e in ev if e[1] == 0 and e[2] == len(phrases[0]))
    ev = sorted(((e[0] - t0) % total, e[1], e[2]) for e in ev)
    kt = ";".join(f"{e[0] / total:.5f}" for e in ev)
    out = []
    for i, p in enumerate(phrases):
        cid = d.uid("ty")
        vals = ";".join(n(round(e[2] * cw, 1)) if e[1] == i else "0" for e in ev)
        d.defs.append(
            f'<clipPath id="{cid}"><rect x="{n(x - 1)}" y="{n(y - size * 1.1)}" width="0" height="{n(size * 1.6)}">'
            f'<animate attributeName="width" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="{kt}" values="{vals}"/></rect></clipPath>')
        out.append(f'<g clip-path="url(#{cid})">{T(d, x, y, p, "mono", size, color)}</g>')
    xs = ";".join(n(round(x + e[2] * cw + 1, 1)) for e in ev)
    out.append(
        f'<rect x="{n(x)}" y="{n(y - size * .86)}" width="{n(size * .56)}" height="{n(size * 1.08)}" rx="1" fill="{cursor}" '
        f'style="animation:blink 1.05s steps(1) infinite">'
        f'<animate attributeName="x" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" '
        f'keyTimes="{kt}" values="{xs}"/></rect>')
    return "".join(out)


def build_hero(t: dict) -> str:
    P_ = PROFILE
    H = 520
    d = Doc(W, H, t, f"{P_['first']} {P_['last']} — " + " · ".join(P_["roles"]),
            "Animated hero: the name Ratna Babu in large serif type beside a slowly sparkling cut gem. "
            "Ratna is Sanskrit for jewel.")
    g = t["gems"]
    cx, cy, R = 700, 252, 138

    d.defs.append(
        f'<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="1" fill="{t["ink"]}" fill-opacity="{t["dot_op"]}"/></pattern>'
        f'<radialGradient id="fadeg" cx="{cx / W:.3f}" cy="{cy / H:.3f}" r=".62">'
        f'<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
        f'<mask id="fadem"><rect width="{W}" height="{H}" fill="url(#fadeg)"/></mask>'
        f'<clipPath id="frame"><rect x="14" y="14" width="{W - 28}" height="{H - 28}" rx="26"/></clipPath>'
        f'<linearGradient id="sheen" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">'
        f'<stop offset="0" stop-color="{t["ink"]}"/><stop offset=".40" stop-color="{t["ink"]}"/>'
        f'<stop offset=".45" stop-color="{g["amethyst"]}"/><stop offset=".5" stop-color="{g["aqua"]}"/>'
        f'<stop offset=".55" stop-color="{g["topaz"]}"/><stop offset=".6" stop-color="{t["ink"]}"/>'
        f'<stop offset="1" stop-color="{t["ink"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="-760 0;520 0;520 0" '
        f'keyTimes="0;.55;1" dur="8s" repeatCount="indefinite"/></linearGradient>'
    )
    d.css.append(
        f".orbit{{transform-origin:{cx}px {cy}px;animation:spin 90s linear infinite}}"
        f".orbit2{{transform-origin:{cx}px {cy}px;animation:spin 26s linear infinite reverse}}"
    )

    # paper: frame + dot grid that fades out from the gem
    d.add(f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#fadem)"/></g>',
          f'<rect x="14.5" y="14.5" width="{W - 29}" height="{H - 29}" rx="26" stroke="{t["faint"]}"/>')
    for (x, y) in [(36, 36), (W - 36, 36), (36, H - 36), (W - 36, H - 36)]:  # registration marks
        d.add(f'<g stroke="{t["muted"]}" stroke-opacity=".7"><path d="M{x - 6} {y}H{x + 6}M{x} {y - 6}V{y + 6}"/>'
              f'<circle cx="{x}" cy="{y}" r="3.2"/></g>')

    d.add(T(d, 56, 61, "THE RATNA COLLECTION — VOL. I", "mono", 10.5, t["muted"], ls=2.4),
          T(d, W - 56, 61, "GITHUB.COM/" + P_["login"].upper(), "mono", 10.5, t["muted"], anchor="end", ls=2.4))

    # the gem, its orbits and a gemmologist's annotations
    d.add(f'<g class="orbit"><circle cx="{cx}" cy="{cy}" r="{R + 26}" stroke="{t["muted"]}" stroke-opacity=".55" '
          f'stroke-dasharray="1.5 7" stroke-linecap="round"/></g>',
          f'<circle cx="{cx}" cy="{cy}" r="{R + 40}" stroke="{t["faint"]}"/>',
          f'<g class="orbit2">{diamond(cx, cy - R - 40, 4.5, g["aqua"])}'
          f'<circle cx="{cx}" cy="{cy - R - 40}" r="10" fill="{g["aqua"]}" fill-opacity=".18"/></g>')
    d.add(gem(d, cx, cy, R))

    def note(px, py, lx, ly, label):
        return (f'<g><circle cx="{n(px)}" cy="{n(py)}" r="2.6" fill="{t["ink"]}"/>'
                f'<path d="M{n(px)} {n(py)}L{n(lx)} {n(ly)}" stroke="{t["muted"]}"/>'
                + T(d, lx - 8, ly + 3.5, label, "mono", 9.5, t["muted"], anchor="end", ls=1.6) + "</g>")

    def polar(r, a):
        return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))

    d.add(note(*polar(.53 * R, -67.5), 836, 116, "TABLE"),
          note(*polar(R, 45), 840, 404, "GIRDLE"),
          note(*polar(.8 * R, 180), 548, 156, "STAR FACET"))
    d.add(T(d, cx + 14, H - 54, "FIG. 01 — ROUND BRILLIANT · 33 FACETS", "mono", 9, t["muted"],
            anchor="middle", ls=1.3))

    # the name
    d.add(T(d, 50, 214, P_["first"], "serif", 158, "url(#sheen)", ls=-2),
          T(d, 148, 326, P_["last"], "serif-italic", 158, "url(#sheen)", ls=-2))
    d.add(f'<g>{diamond(470, 314, 9, g["aqua"])}'
          f'<circle cx="470" cy="314" r="18" fill="{g["aqua"]}" fill-opacity=".14" style="animation:breathe 3s ease-in-out infinite"/></g>')

    # dictionary entry
    d.add(T(d, 54, 372, [
        ("ratna", "serif-italic", f'font-size="22" fill="{t["ink"]}"'),
        ("  ", "mono", ""),
        ("रत्न", "deva", f'font-size="17" fill="{t["muted"]}"'),
        ("  (Sanskrit) n.  ", "mono", f'font-size="11" fill="{t["muted"]}" letter-spacing="0.5"'),
        ("a jewel; the finest of its kind.", "serif-italic", f'font-size="20" fill="{t["ink2"]}"'),
    ], "serif", 20))

    # typing line
    d.add('<g>' + T(d, 54, 418, "$", "mono-bold", 16, t["accent"])
          + typing(d, 74, 418, P_["typing"], 16, t["ink"], t["accent"]) + "</g>")

    # roles
    d.add(f'<line x1="56" y1="{H - 78}" x2="540" y2="{H - 78}" stroke="{t["faint"]}"/>')
    x = 56
    for role, gm in zip(P_["roles"], ["sapphire", "amethyst", "emerald"]):
        d.add('<g>' + diamond(x + 4, H - 57.5, 3.5, g[gm])
              + T(d, x + 14, H - 54, role.upper(), "mono", 9, t["ink2"], ls=1.2) + "</g>")
        x += 14 + len(role) * (0.6 * 9 + 1.2) + 22
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  ABOUT · six cards with hand-drawn animated icons
# ─────────────────────────────────────────────────────────────────────────────
def icon(d: Doc, kind: str, x, y, c) -> str:
    """A 56×56 icon whose top-left corner is (x, y)."""
    s = f'stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'

    def X(v):
        return n(x + v)

    def Y(v):
        return n(y + v)

    if kind == "build":
        k = d.uid("k")
        d.css.append(f"@keyframes {k}{{0%,100%{{transform:scale(.55) rotate(0deg);opacity:.6}}"
                     f"50%{{transform:scale(1.1) rotate(90deg);opacity:1}}}}")
        return (f'<rect x="{X(4)}" y="{Y(9)}" width="48" height="38" rx="7" {s}/><path d="M{X(4)} {Y(19)}H{X(52)}" {s}/>'
                + "".join(f'<circle cx="{X(11 + 5 * i)}" cy="{Y(14)}" r="1.4" fill="{c}"/>' for i in range(3))
                + f'<path d="M{X(12)} {Y(28)}H{X(22)}M{X(12)} {Y(34)}H{X(19)}M{X(12)} {Y(40)}H{X(24)}" {s} opacity=".55"/>'
                + f'<g transform="translate({X(38)} {Y(33)})"><path d="M0 -9L2 -2L9 0L2 2L0 9L-2 2L-9 0L-2 -2Z" fill="{c}" '
                  f'style="transform-box:fill-box;transform-origin:center;animation:{k} 3s ease-in-out infinite"/></g>')
    if kind == "neural":
        L1, L2, L3 = [(8, 14), (8, 28), (8, 42)], [(28, 8), (28, 21), (28, 35), (28, 48)], [(48, 20), (48, 36)]
        out = []
        for A, B in ((L1, L2), (L2, L3)):
            for a_ in A:
                for b_ in B:
                    out.append(f'<path d="M{X(a_[0])} {Y(a_[1])}L{X(b_[0])} {Y(b_[1])}" stroke="{c}" stroke-opacity=".28"/>')
        routes = [(L1[0], L2[1], L3[0]), (L1[2], L2[2], L3[1]), (L1[1], L2[0], L3[0]), (L1[1], L2[3], L3[1])]
        for i, (p1, p2, p3) in enumerate(routes):
            path = f"M{X(p1[0])} {Y(p1[1])}L{X(p2[0])} {Y(p2[1])}L{X(p3[0])} {Y(p3[1])}"
            w0 = i * .22
            out.append(
                f'<circle r="2.4" fill="{c}" opacity="0"><animateMotion dur="2.6s" repeatCount="indefinite" path="{path}" '
                f'keyPoints="0;0;1;1" keyTimes="0;{w0:.2f};{w0 + .45:.2f};1" calcMode="linear"/>'
                f'<animate attributeName="opacity" dur="2.6s" repeatCount="indefinite" values="0;0;1;1;0;0" '
                f'keyTimes="0;{w0:.2f};{w0 + .02:.2f};{w0 + .43:.2f};{w0 + .46:.2f};1"/></circle>')
        for (px, py) in L1 + L2 + L3:
            out.append(f'<circle cx="{X(px)}" cy="{Y(py)}" r="3.3" fill="{c}" fill-opacity=".22" {s}/>')
        return "".join(out)
    if kind == "venn":
        k = d.uid("v")
        d.css.append(f"@keyframes {k}a{{0%,100%{{transform:translateX(-3px)}}50%{{transform:translateX(2px)}}}}"
                     f"@keyframes {k}b{{0%,100%{{transform:translateX(3px)}}50%{{transform:translateX(-2px)}}}}")
        return (f'<circle cx="{X(21)}" cy="{Y(28)}" r="14" fill="{c}" fill-opacity=".16" {s} style="animation:{k}a 3.2s ease-in-out infinite"/>'
                f'<circle cx="{X(35)}" cy="{Y(28)}" r="14" fill="{c}" fill-opacity=".16" {s} style="animation:{k}b 3.2s ease-in-out infinite"/>'
                f'<path d="M{X(28)} {Y(24)}V{Y(32)}M{X(24)} {Y(28)}H{X(32)}" {s}/>')
    if kind == "chat":
        k = d.uid("c")
        d.css.append(f"@keyframes {k}{{0%,60%,100%{{transform:translateY(0);opacity:.45}}30%{{transform:translateY(-4px);opacity:1}}}}")
        return (f'<path d="M{X(10)} {Y(10)}H{X(46)}A6 6 0 0 1 {X(52)} {Y(16)}V{Y(36)}A6 6 0 0 1 {X(46)} {Y(42)}H{X(24)}'
                f'L{X(14)} {Y(50)}V{Y(42)}H{X(10)}A6 6 0 0 1 {X(4)} {Y(36)}V{Y(16)}A6 6 0 0 1 {X(10)} {Y(10)}Z" {s}/>'
                + "".join(f'<circle cx="{X(19 + 9 * i)}" cy="{Y(26)}" r="2.6" fill="{c}" '
                          f'style="animation:{k} 1.3s ease-in-out {i * .16:.2f}s infinite"/>' for i in range(3)))
    if kind == "chai":
        k = d.uid("st")
        d.css.append(f"@keyframes {k}{{0%{{transform:translateY(4px);opacity:0}}35%{{opacity:.9}}100%{{transform:translateY(-7px);opacity:0}}}}")
        steam = "".join(f'<path d="M{X(sx)} {Y(21)}c-3 -3 3 -5 0 -8s3 -5 0 -8" {s.replace("1.6", "1.4")} '
                        f'style="animation:{k} 2.4s ease-out {dl:.2f}s infinite"/>' for sx, dl in [(18, 0), (26, .7), (34, 1.4)])
        return (steam
                + f'<path d="M{X(9)} {Y(26)}H{X(41)}V{Y(33)}A13 13 0 0 1 {X(28)} {Y(46)}H{X(22)}A13 13 0 0 1 {X(9)} {Y(33)}Z" '
                  f'fill="{c}" fill-opacity=".18" {s}/>'
                + f'<path d="M{X(41)} {Y(29)}H{X(45)}A5 5 0 0 1 {X(45)} {Y(39)}H{X(39.5)}" {s}/>'
                + f'<path d="M{X(5)} {Y(50)}H{X(46)}" {s}/>'
                + f'<path d="M{X(12)} {Y(30.5)}H{X(38)}" stroke="{c}" stroke-opacity=".5"/>')
    if kind == "tree":
        nodes = [(28, 9), (16, 27), (40, 27), (9, 46), (22, 46), (34, 46), (47, 46)]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
        order = [0, 1, 3, 4, 2, 5, 6]  # pre-order traversal
        k = d.uid("tr")
        d.css.append(f"@keyframes {k}{{0%{{fill-opacity:.15}}4%{{fill-opacity:1}}40%{{fill-opacity:1}}48%,100%{{fill-opacity:.15}}}}")
        out = [f'<path d="M{X(nodes[a_][0])} {Y(nodes[a_][1])}L{X(nodes[b_][0])} {Y(nodes[b_][1])}" stroke="{c}" '
               f'stroke-opacity=".5" stroke-width="1.3"/>' for a_, b_ in edges]
        for step, i in enumerate(order):
            px, py = nodes[i]
            out.append(f'<circle cx="{X(px)}" cy="{Y(py)}" r="4.6" fill="{c}" fill-opacity=".15" {s} '
                       f'style="animation:{k} 4.2s linear {step * .3:.2f}s infinite"/>')
        return "".join(out)
    return ""


def build_about(t: dict) -> str:
    cw, ch, gap, top = 264, 212, 18, 108
    H = top + 2 * ch + gap + 18
    d = Doc(W, H, t, "01 — About Ratna Babu",
            "Now building AI-powered web applications. Now learning machine learning, deep learning and AI agents. "
            "Open to collaborate on open-source AI and web dev projects. Ask me about Python, React and Next.js. "
            "Fun fact: I debug with console.log and chai. Next quest: master DSA and contribute more to open source.")
    section_header(d, "01", "About", "WHO · WHAT · WHY")
    for i, (label, lines, gemname, kind) in enumerate(PROFILE["about"]):
        x, y = 36 + (i % 3) * (cw + gap), top + (i // 3) * (ch + gap)
        c = t["gems"][gemname]
        parts = [f'<g>',
                 f'<rect x="{x + .5}" y="{y + .5}" width="{cw - 1}" height="{ch - 1}" rx="18" fill="{t["panel"]}" '
                 f'fill-opacity="{t["panel_op"]}" stroke="{t["faint"]}"/>',
                 f'<circle cx="{x + 48}" cy="{y + 48}" r="34" fill="{c}" fill-opacity=".07"/>',
                 icon(d, kind, x + 20, y + 20, c),
                 T(d, x + cw - 20, y + 34, f"{i + 1:02d}/06", "mono", 9.5, t["muted"], anchor="end", ls=1),
                 diamond(x + 23, y + 100, 3, c),
                 T(d, x + 32, y + 103.5, label, "mono-bold", 9.5, c, ls=1.8)]
        for j, line in enumerate(lines):
            yy = y + 136 + j * 28
            if "`" in line:
                runs = []
                for si, seg in enumerate(line.split("`")):
                    if seg:
                        runs.append((seg, "mono", f'font-size="17" fill="{c}"') if si % 2
                                    else (seg, "serif", f'fill="{t["ink"]}"'))
                parts.append(T(d, x + 20, yy, runs, "serif", 25, t["ink"]))
            else:
                parts.append(T(d, x + 20, yy, line, "serif", 25, t["ink"]))
        parts.append("</g>")
        d.add(*parts)
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  ELEMENTS · the periodic table of the stack
# ─────────────────────────────────────────────────────────────────────────────
SLOTS = ([(0, 0), (0, 9)] + [(1, c) for c in (0, 1, 5, 6, 7, 8, 9)]
         + [(2, c) for c in (0, 1, 5, 6, 7, 8, 9)] + [(3, c) for c in range(10)])


def build_elements(t: dict) -> str:
    fam = {k: gemname for k, _, gemname in PROFILE["families"]}
    gap, top, left, th = 6, 110, 36, 88
    tw = (828 - 9 * gap) / 10
    H = top + 4 * th + 3 * gap + 58
    d = Doc(W, H, t, "02 — Elements: the periodic table of Ratna Babu's stack",
            "Languages: Python, JavaScript, TypeScript, Java, C, C++. Frontend: React, Next.js, HTML, CSS, Tailwind, Vite. "
            "Backend: Node.js, Express, Django, Flask, FastAPI. Data & cloud: MongoDB, MySQL, Firebase, Supabase. "
            "Tools: Git, GitHub, VS Code, Figma, Photoshop.")
    section_header(d, "02", "Elements", "THE PERIODIC TABLE OF MY STACK")
    d.css.append("@keyframes wave{0%,100%{opacity:0}9%{opacity:1}24%{opacity:0}}.wv{opacity:0;animation:wave 7s ease-in-out infinite}")

    def cell(r, c):
        return left + c * (tw + gap), top + r * (th + gap)

    for i, ((sym, name, fk), (r, c)) in enumerate(zip(PROFILE["elements"], SLOTS)):
        x, y = cell(r, c)
        col = t["gems"][fam[fk]]
        d.add("<g>",
              f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(tw - 1)}" height="{th - 1}" rx="10" fill="{col}" '
              f'fill-opacity=".075" stroke="{col}" stroke-opacity=".42"/>',
              f'<rect class="wv" x="{n(x + .5)}" y="{n(y + .5)}" width="{n(tw - 1)}" height="{th - 1}" rx="10" fill="{col}" '
              f'fill-opacity=".2" stroke="{col}" stroke-width="1.5" style="animation-delay:{c * .11 + r * .16:.2f}s"/>',
              T(d, x + 8, y + 17, str(i + 1), "mono", 10, col),
              T(d, x + tw / 2, y + 56, sym, "serif", 34 if len(sym) <= 2 else 26, t["ink"], anchor="middle"),
              T(d, x + tw / 2, y + 76, name, "mono", 9.5, t["muted"], anchor="middle"),
              "</g>")

    # legend across the empty top row
    lx0, ly0 = cell(0, 1)
    d.add(T(d, lx0 + 14, ly0 + 20, "FAMILIES", "mono", 9.5, t["muted"], ls=2))
    span = 8 * tw + 7 * gap - 28
    for j, (fk, label, gemname) in enumerate(PROFILE["families"]):
        x = lx0 + 14 + j * span / 5
        col = t["gems"][gemname]
        d.add(f'<g>' + diamond(x + 5, ly0 + 47, 5, col)
              + T(d, x + 17, ly0 + 51, label, "mono-bold", 9.5, t["ink2"], ls=1.4)
              + T(d, x + 17, ly0 + 72, gemname, "serif-italic", 17, col) + "</g>")

    # key: one enlarged, annotated tile
    kx, ky = cell(1, 2)
    kw = 3 * tw + 2 * gap
    sx, sy, sw, sh = kx + 14, ky + 26, 92, 128
    col = t["gems"]["sapphire"]
    d.add('<g>',
          T(d, kx + 14, ky + 15, "KEY", "mono", 9.5, t["muted"], ls=2),
          f'<rect x="{n(sx)}" y="{n(sy)}" width="{sw}" height="{sh}" rx="12" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-width="1.3"/>',
          T(d, sx + 10, sy + 22, "1", "mono", 12, col),
          T(d, sx + sw / 2, sy + 82, "Py", "serif", 50, t["ink"], anchor="middle"),
          T(d, sx + sw / 2, sy + 110, "Python", "mono", 11, t["muted"], anchor="middle"))
    ax = kx + kw - 10
    for (py_, label) in [(sy + 18, "ATOMIC NO."), (sy + 66, "SYMBOL"), (sy + 106, "ELEMENT")]:
        d.add(f'<path d="M{n(sx + sw + 4)} {n(py_)}H{n(ax - 78)}" stroke="{t["muted"]}" stroke-dasharray="2 3"/>',
              f'<circle cx="{n(sx + sw + 4)}" cy="{n(py_)}" r="2" fill="{t["muted"]}"/>',
              T(d, ax, py_ + 3.5, label, "mono", 9, t["muted"], anchor="end", ls=1.2))
    d.add("</g>")

    d.add(T(d, 36, H - 24, "26 ELEMENTS · 5 FAMILIES · NEW ONES DISCOVERED REGULARLY", "mono", 9.5, t["muted"], ls=1.8))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  CONNECT header + buttons, FOOTER
# ─────────────────────────────────────────────────────────────────────────────
def build_connect_header(t: dict) -> str:
    d = Doc(W, 104, t, "04 — Connect", "Ways to reach Ratna Babu: email, LinkedIn and portfolio.")
    section_header(d, "04", "Connect", "LET'S BUILD SOMETHING TOGETHER")
    return d.render()


def link_icon(kind, cx, cy, c) -> str:
    s = f'stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "email":
        return (f'<rect x="{cx - 11}" y="{cy - 8}" width="22" height="16" rx="3" {s}/>'
                f'<path d="M{cx - 10} {cy - 6}L{cx} {cy + 1}L{cx + 10} {cy - 6}" {s}/>')
    if kind == "linkedin":  # a tiny network of three nodes
        return (f'<path d="M{cx - 7} {cy + 6}L{cx} {cy - 6}L{cx + 7} {cy + 6}Z" {s} stroke-opacity=".6"/>'
                f'<circle cx="{cx}" cy="{cy - 6}" r="3.2" fill="{c}"/><circle cx="{cx - 7}" cy="{cy + 6}" r="3.2" fill="{c}"/>'
                f'<circle cx="{cx + 7}" cy="{cy + 6}" r="3.2" fill="{c}"/>')
    return (f'<circle cx="{cx}" cy="{cy}" r="10" {s}/><ellipse cx="{cx}" cy="{cy}" rx="4.5" ry="10" {s}/>'
            f'<path d="M{cx - 10} {cy}H{cx + 10}" {s}/>')


def build_button(t: dict, kind, label, handle, gemname) -> str:
    bw, bh = 300, 76
    c, g = t["gems"][gemname], t["gems"]
    d = Doc(bw, bh, t, f"{label} — {handle}", f"Button: Ratna Babu's {label}.")
    gid = d.uid("bd")
    d.defs.append(
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{bw}" y2="{bh}">'
        f'<stop offset="0" stop-color="{c}"/><stop offset=".5" stop-color="{t["faint"]}"/><stop offset="1" stop-color="{g["aqua"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="rotate" values="0 {bw / 2} {bh / 2};360 {bw / 2} {bh / 2}" '
        f'dur="9s" repeatCount="indefinite"/></linearGradient>')
    d.css.append("@keyframes nudge{0%,70%,100%{transform:translate(0,0)}80%{transform:translate(2.5px,-2.5px)}}"
                 ".nudge{animation:nudge 3.2s ease-in-out infinite}")
    d.add(f'<rect x="1" y="1" width="{bw - 2}" height="{bh - 2}" rx="{(bh - 2) / 2}" fill="{t["panel"]}" '
          f'fill-opacity="{t["panel_op"] * 1.6:.3f}" stroke="url(#{gid})" stroke-width="1.5"/>',
          f'<circle cx="40" cy="{bh / 2}" r="23" fill="{c}" fill-opacity=".13"/>',
          link_icon(kind, 40, bh / 2, c),
          T(d, 76, 36, label, "serif", 25, t["ink"]),
          T(d, 77, 55, handle, "mono", 10 if len(handle) < 26 else 9, t["muted"]),
          f'<g class="nudge">{arrow_ne(bw - 25, bh / 2, 5.5, c)}</g>')
    return d.render()


def build_footer(t: dict) -> str:
    H = 250
    d = Doc(W, H, t, "Thanks for stopping by.", "Closing card with a small sparkling gem.")
    g = t["gems"]
    d.defs.append(
        f'<linearGradient id="spec" gradientUnits="userSpaceOnUse" x1="250" y1="0" x2="650" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{g["sapphire"]}"/><stop offset=".25" stop-color="{g["amethyst"]}"/>'
        f'<stop offset=".5" stop-color="{g["ruby"]}"/><stop offset=".75" stop-color="{g["topaz"]}"/>'
        f'<stop offset="1" stop-color="{g["emerald"]}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;400 0" dur="6s" repeatCount="indefinite"/>'
        f'</linearGradient>'
        f'<linearGradient id="specfade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="sm"><rect x="250" y="200" width="400" height="20" fill="url(#specfade)"/></mask>')
    d.add(f'<line x1="36" y1="1" x2="864" y2="1" stroke="{t["faint"]}"/>',
          gem(d, 450, 68, 30, period=5.0),
          T(d, 450, 152, "Thanks for stopping by.", "serif-italic", 46, t["ink"], anchor="middle"),
          T(d, 450, 184, "CRAFTED WITH CODE, CHAI & CURIOSITY", "mono", 10.5, t["muted"], anchor="middle", ls=2.4),
          f'<rect x="250" y="206" width="400" height="2" rx="1" fill="url(#spec)" mask="url(#sm)"/>',
          T(d, 450, 236, "IF SOMETHING HERE SPARKED AN IDEA, STAR A REPO", "mono", 9.5, t["muted"], anchor="middle", ls=1.8, op=.8))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  SIGNALS · live stats from the GitHub GraphQL API
# ─────────────────────────────────────────────────────────────────────────────
Q_MAIN = """query($login:String!){user(login:$login){followers{totalCount}
contributionsCollection{totalCommitContributions totalPullRequestContributions
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""
Q_REPOS = """query($login:String!,$cursor:String){user(login:$login){repositories(first:100,after:$cursor,
ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount pageInfo{hasNextPage endCursor}
nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
EXCLUDE_LANGUAGES: set = set()  # e.g. {"Jupyter Notebook", "HTML"} to leave them out of the spectrum


def _gql(query: str, variables: dict, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "ratna-profile-signals"})
    with urllib.request.urlopen(req, timeout=40) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    return payload["data"]


def _streaks(days: list) -> tuple:
    best = run = 0
    for day in days:
        run = run + 1 if day["count"] > 0 else 0
        best = max(best, run)
    i, cur = len(days) - 1, 0
    if i >= 0 and days[i]["count"] == 0:
        i -= 1  # today isn't over yet
    while i >= 0 and days[i]["count"] > 0:
        cur += 1
        i -= 1
    return cur, best


def fetch_signals(login: str, token: str) -> dict:
    user = _gql(Q_MAIN, {"login": login}, token)["user"]
    cc = user["contributionsCollection"]
    weeks = [[{"date": x["date"], "count": x["contributionCount"], "level": LEVELS.get(x["contributionLevel"], 0),
               "weekday": x["weekday"]} for x in w["contributionDays"]] for w in cc["contributionCalendar"]["weeks"]]
    stars, langs, repos, cursor = 0, {}, 0, None
    while True:
        r = _gql(Q_REPOS, {"login": login, "cursor": cursor}, token)["user"]["repositories"]
        repos = r["totalCount"]
        for node in r["nodes"]:
            stars += node["stargazerCount"]
            for e in node["languages"]["edges"]:
                name = e["node"]["name"]
                if name not in EXCLUDE_LANGUAGES:
                    langs[name] = langs.get(name, 0) + e["size"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]
    cur, best = _streaks([x for w in weeks for x in w])
    return {"weeks": weeks, "total": cc["contributionCalendar"]["totalContributions"],
            "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
            "stars": stars, "followers": user["followers"]["totalCount"], "repos": repos,
            "langs": sorted(langs.items(), key=lambda kv: -kv[1]), "streak": cur, "best": best,
            "synced": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")}


def _year_skeleton() -> list:
    """53 weeks of empty days ending today, Sunday-first like GitHub's calendar."""
    today = dt.date.today()
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)
    weeks = []
    for i in range((today - start).days + 1):
        day = start + dt.timedelta(days=i)
        wd = (day.weekday() + 1) % 7
        if not weeks or wd == 0:
            weeks.append([])
        weeks[-1].append({"date": day.isoformat(), "count": 0, "level": 0, "weekday": wd})
    return weeks


def sample_signals(seed=7) -> dict:
    rnd = random.Random(seed)
    weeks = _year_skeleton()
    days = [x for w in weeks for x in w]
    for x in days:
        busy = .55 + .4 * math.sin(dt.date.fromisoformat(x["date"]).toordinal() / 23)
        x["count"] = 0 if rnd.random() > busy else 1 + int(rnd.expovariate(.28))
    nz = sorted(x["count"] for x in days if x["count"])
    q = [nz[len(nz) * i // 4] for i in (1, 2, 3)]
    for x in days:
        c = x["count"]
        x["level"] = 0 if c == 0 else 1 if c <= q[0] else 2 if c <= q[1] else 3 if c <= q[2] else 4
    cur, best = _streaks(days)
    return {"weeks": weeks, "total": sum(x["count"] for x in days), "commits": 812, "prs": 46, "stars": 128,
            "followers": 97, "repos": 38, "streak": cur, "best": best,
            "langs": [("Python", 41), ("JavaScript", 27), ("TypeScript", 14), ("Jupyter Notebook", 8), ("CSS", 6), ("HTML", 4)],
            "synced": dt.date.today().isoformat(), "sample": True}


def _fmt(v) -> str:
    return "—" if v is None else f"{v:,}"


def build_signals(t: dict, data: dict | None) -> str:
    H = 580
    if data:
        desc = (f"{data['total']} contributions in the last year. Current streak {data['streak']} days, "
                f"longest {data['best']} days. {data['commits']} commits, {data['prs']} pull requests, "
                f"{data['stars']} stars, {data['followers']} followers.")
    else:
        desc = "Live GitHub stats appear here after the first run of the Signals workflow."
    d = Doc(W, H, t, "03 — Signals: live GitHub activity for " + PROFILE["login"], desc)
    section_header(d, "03", "Signals", "LIVE FROM THE GITHUB API · REFRESHED DAILY")
    g = t["gems"]
    cx, cy, Ro, Ri = 238, 332, 186, 72
    weeks = data["weeks"] if data else _year_skeleton()
    gapdeg = 14
    span = (360 - gapdeg) / len(weeks)
    ringw = (Ro - Ri) / 7

    def P(r, a):
        a = math.radians(a)
        return cx + r * math.cos(a), cy + r * math.sin(a)

    d.css.append(f".sweep{{transform-origin:{cx}px {cy}px;animation:spin 14s linear infinite}}"
                 f"@keyframes pulse{{0%,100%{{stroke-opacity:.15}}50%{{stroke-opacity:1}}}}"
                 f".now{{animation:pulse 1.8s ease-in-out infinite}}")
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{Ro + 8}" stroke="{t["faint"]}"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{Ri - 8}" stroke="{t["faint"]}"/>')
    last_cell, months = None, []
    for wi, week in enumerate(weeks):
        a0 = -90 + gapdeg / 2 + wi * span
        a1 = a0 + span
        cells = []
        for day in week:
            r0 = Ri + day["weekday"] * ringw + 1.1
            r1 = r0 + ringw - 2.2
            p1, p2, p3, p4 = P(r1, a0 + .45), P(r1, a1 - .45), P(r0, a1 - .45), P(r0, a0 + .45)
            col, op = t["ramp"][day["level"]]
            path = f"M{pt(p1)}A{n(r1)} {n(r1)} 0 0 1 {pt(p2)}L{pt(p3)}A{n(r0)} {n(r0)} 0 0 0 {pt(p4)}Z"
            cells.append(f'<path d="{path}" fill="{col}"' + (f' fill-opacity="{op}"' if op != 1 else "") + "/>")
            last_cell = path
            if day["date"][8:10] == "01":
                months.append(((a0 + a1) / 2, dt.date.fromisoformat(day["date"]).strftime("%b").upper()))
        d.add(f'<g class="wk" style="animation-delay:{wi * .024:.3f}s">{"".join(cells)}</g>')
    for ang, mon in months:
        x, y = P(Ro + 19, ang)
        d.add(T(d, x, y + 3, mon, "mono", 8.5, t["muted"], anchor="middle", ls=1))
    if last_cell and data:
        d.add(f'<path class="now" d="{last_cell}" stroke="{t["ink"]}" stroke-width="1.4"/>')
    sid = d.uid("sw")
    d.defs.append(f'<linearGradient id="{sid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
                  f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity=".22"/></linearGradient>')
    q1, q2, q3, q4 = P(Ri - 6, -116), P(Ro + 6, -116), P(Ro + 6, -90), P(Ri - 6, -90)
    d.add(f'<path class="sweep" d="M{pt(q4)}L{pt(q3)}A{Ro + 6} {Ro + 6} 0 0 0 {pt(q2)}L{pt(q1)}A{Ri - 6} {Ri - 6} 0 0 1 {pt(q4)}Z" '
          f'fill="url(#{sid})"/>')
    tx, ty = P(Ro + 32, -90)
    d.add(f'<path d="M{n(cx)} {n(cy - Ri + 4)}V{n(cy - Ro - 14)}" stroke="{t["accent"]}" stroke-width="1.2" stroke-dasharray="2 3"/>',
          T(d, tx, ty + 3, "NOW", "mono-bold", 9, t["accent"], anchor="middle", ls=1.6))
    total = data["total"] if data else None
    d.add(T(d, cx, cy + 10, _fmt(total), "serif", 48 if total is None or total < 10000 else 40, t["ink"], anchor="middle"),
          T(d, cx, cy + 30, "CONTRIBUTIONS", "mono", 8.5, t["muted"], anchor="middle", ls=1.4),
          T(d, cx, cy + 43, "LAST 12 MONTHS", "mono", 8.5, t["muted"], anchor="middle", ls=1.4))

    stats = [("CURRENT STREAK", "streak", "days", "aqua"), ("LONGEST STREAK", "best", "days", "amethyst"),
             ("COMMITS · 1Y", "commits", "", "sapphire"), ("PULL REQUESTS · 1Y", "prs", "", "emerald"),
             ("STARS EARNED", "stars", "", "topaz"), ("FOLLOWERS", "followers", "", "ruby")]
    for i, (label, key, unit, gm) in enumerate(stats):
        x, y = 476 + (i % 2) * 200, 124 + (i // 2) * 86
        runs = [(_fmt(data[key] if data else None), "serif", "")]
        if unit and data:
            runs.append((" " + (unit if data[key] != 1 else "day"), "serif-italic", f'font-size="22" fill="{t["muted"]}"'))
        d.add(f'<g>'
              f'<line x1="{x}" y1="{y}" x2="{x + 180}" y2="{y}" stroke="{t["faint"]}"/>'
              + T(d, x, y + 50, runs, "serif", 46, t["ink"]) + diamond(x + 3, y + 67, 3, g[gm])
              + T(d, x + 12, y + 70.5, label, "mono", 9, t["muted"], ls=1.5) + "</g>")

    by = 410
    repos = data["repos"] if data else None
    d.add(T(d, 476, by - 12, "LANGUAGE SPECTRUM" + (f" · {repos} PUBLIC REPOS" if repos is not None else ""),
            "mono", 9, t["muted"], ls=1.5))
    lid = d.uid("lb")
    d.defs.append(f'<clipPath id="{lid}"><rect x="476" y="{by}" width="388" height="12" rx="6"/></clipPath>')
    d.add(f'<rect x="476" y="{by}" width="388" height="12" rx="6" fill="{t["ink"]}" fill-opacity=".07"/>')
    if data and data["langs"]:
        tot = sum(v for _, v in data["langs"]) or 1
        top = data["langs"][:5]
        other = tot - sum(v for _, v in top)
        entries = top + ([("Other", other)] if other > 0 else [])
        palette = [g["sapphire"], g["amethyst"], g["emerald"], g["topaz"], g["ruby"], t["muted"]]
        x, segs = 476.0, []
        for (k, v), col in zip(entries, palette):
            segs.append(f'<rect x="{n(x)}" y="{by}" width="{n(388 * v / tot + .4)}" height="12" fill="{col}"/>')
            x += 388 * v / tot
        d.add(f'<g clip-path="url(#{lid})">{"".join(segs)}</g>')
        for i, ((k, v), col) in enumerate(zip(entries, palette)):
            lx, ly = 476 + (i % 2) * 200, by + 40 + (i // 2) * 22
            d.add(diamond(lx + 3, ly - 3.5, 3.2, col),
                  T(d, lx + 12, ly, k if len(k) <= 17 else k[:16] + "…", "mono", 10.5, t["ink2"]),
                  T(d, lx + 180, ly, f"{100 * v / tot:.1f}%", "mono", 10.5, t["muted"], anchor="end"))
    else:
        d.add(T(d, 476, by + 46, "Waiting for the first sync…", "serif-italic", 21, t["muted"]))

    if data and data.get("sample"):
        foot = "SAMPLE DATA · PREVIEW ONLY"
    elif data:
        foot = f"SYNCED {data['synced']} UTC · @{PROFILE['login'].upper()}"
    else:
        foot = "AWAITING FIRST SYNC · RUN THE SIGNALS WORKFLOW"
    d.add(T(d, 864, H - 22, foot, "mono", 9, t["muted"], anchor="end", ls=1.6))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  CLI
# ─────────────────────────────────────────────────────────────────────────────
def write(path: Path, svg: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    try:
        shown = path.relative_to(ROOT)
    except ValueError:
        shown = path
    print(f"  {shown}  {len(svg.encode()) / 1024:.1f} KB")


def build_static():
    for name, t in THEMES.items():
        write(ASSETS / f"hero-{name}.svg", build_hero(t))
        write(ASSETS / f"about-{name}.svg", build_about(t))
        write(ASSETS / f"elements-{name}.svg", build_elements(t))
        write(ASSETS / f"connect-{name}.svg", build_connect_header(t))
        for kind, label, handle, gm in PROFILE["links"]:
            write(ASSETS / f"btn-{kind}-{name}.svg", build_button(t, kind, label, handle, gm))
        write(ASSETS / f"footer-{name}.svg", build_footer(t))


def build_signals_cli(args: list):
    if "--sample" in args:
        data = sample_signals()
    elif "--placeholder" in args:
        data = None
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("Set GITHUB_TOKEN (the workflow does this for you), or use --sample / --placeholder.")
        data = fetch_signals(os.environ.get("GH_LOGIN") or PROFILE["login"], token)
    out = Path(os.environ.get("SIGNALS_OUT", GENERATED))
    for name, t in THEMES.items():
        write(out / f"signals-{name}.svg", build_signals(t, data))


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv and argv[0] == "signals":
        build_signals_cli(argv[1:])
    else:
        build_static()
        if not (GENERATED / "signals-dark.svg").exists():
            build_signals_cli(["--placeholder"])
