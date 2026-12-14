#!/usr/bin/env python3
"""
Ratna Babu · Engineering Console edition
========================================
A bento-grid GitHub profile README. Every panel is an SVG drawn by this file, in a dark and a light version.

    python3 generator/build.py                   # redraw the static panels (+ live placeholders if missing)
    python3 generator/build.py live              # redraw the live panels from the GitHub API (needs GITHUB_TOKEN)
    python3 generator/build.py live --sample     # live panels with random sample data (local preview only)
    python3 generator/build.py live --placeholder

Standard library only. With `fonttools` + `brotli` installed the embedded fonts are subset per image.
Edit PROFILE below and re-run to change any text.
"""
from __future__ import annotations

import base64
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
LIVE = ASSETS / "live"

# ─────────────────────────────────────────────────────────────────────────────
#  Content
# ─────────────────────────────────────────────────────────────────────────────
PROFILE = {
    "login": "Ratna-Babu",
    "name": "Ratna Babu",
    "role": "Full-Stack Developer & AI Enthusiast",
    "summary": [
        "Building AI-powered web applications with Python, React and Next.js.",
        "Learning machine learning, deep learning and AI agents. Open-source contributor.",
    ],
    "spec": [
        ("FOCUS", "AI-powered web apps"),
        ("LEARNING", "ML · DL · AI agents"),
        ("CORE STACK", "Python · React · Next.js"),
        ("OPEN TO", "Open-source collaboration"),
    ],
    "yaml": [  # (key, value) — value None for list headers; rendered in the profile terminal
        ("name", "Ratna Babu"),
        ("role", "Full-Stack Developer"),
        ("focus", "AI-powered web applications"),
        ("learning", "[ML, deep learning, AI agents]"),
        ("ask_me_about", "[Python, React, Next.js]"),
        ("open_to", "open-source AI + web dev"),
        ("next", "DSA, more open source"),
        ("debugging", "console.log + chai"),
    ],
    "focus": [  # (lane, detail, kind)  kind: active · continuing · ongoing · planned
        ("Build", "AI-powered web applications", "active"),
        ("Learn", "Machine learning, deep learning, AI agents", "continuing"),
        ("Contribute", "Open-source AI + web dev projects", "ongoing"),
        ("Practice", "Data structures & algorithms", "planned"),
    ],
    "languages": ["Python", "JavaScript", "TypeScript", "Java", "C", "C++"],
    "layers": [
        ("01", "CLIENT", "UI & rendering", ["React", "Next.js", "Tailwind CSS", "Vite", "HTML · CSS"]),
        ("02", "SERVICES", "APIs & server logic", ["Node.js", "Express", "FastAPI", "Django", "Flask"]),
        ("03", "DATA", "Storage, auth & realtime", ["MongoDB", "MySQL", "Firebase", "Supabase"]),
    ],
    "ai": ("04", "AI / ML", "Currently learning", ["Machine learning", "Deep learning", "AI agents"]),
    "tooling": ["Git", "GitHub", "VS Code", "Figma", "Photoshop"],
    "links": [  # (icon, label, caption) — the actual links live in README.md
        ("mail", "Email", "Send a message"),
        ("profile", "LinkedIn", "in/ratna-babu"),
        ("globe", "Portfolio", "ratna-babu-portfolio.vercel.app"),
    ],
}

# ─────────────────────────────────────────────────────────────────────────────
#  Themes (series colours: the dataviz reference palette, validated on these card surfaces)
# ─────────────────────────────────────────────────────────────────────────────
THEMES = {
    "dark": {
        "name": "dark", "card": "#11151c", "card2": "#161b24", "border": "#252c38", "grid": "#1a2029",
        "ink": "#e8eaed", "ink2": "#c3c8d0", "muted": "#8b93a1", "faint": "#5b6472",
        "accent": "#ff7a3d", "series": ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b"], "other": "#5b6472",
        "heat0": "#1b212b", "neutral_bar": "#3a4352",
    },
    "light": {
        "name": "light", "card": "#fbfbfc", "card2": "#f2f3f5", "border": "#e2e5e9", "grid": "#eceef1",
        "ink": "#16181d", "ink2": "#3b414b", "muted": "#5f6773", "faint": "#9aa1ab",
        "accent": "#e4551b", "series": ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"], "other": "#a3a9b2",
        "heat0": "#eceef1", "neutral_bar": "#c9ced6",
    },
}
W, HALF, THIRD = 900, 440, 290

# ─────────────────────────────────────────────────────────────────────────────
#  Fonts: IBM Plex Sans + IBM Plex Mono (SIL OFL)
# ─────────────────────────────────────────────────────────────────────────────
FACES = {  # key: (family, file, weight, css class)
    "sans": ("RB Plex", "sans.woff2", 400, "s"),
    "sans-medium": ("RB Plex", "sans-medium.woff2", 500, "sm"),
    "sans-semibold": ("RB Plex", "sans-semibold.woff2", 600, "sb"),
    "mono": ("RB Plex Mono", "mono.woff2", 400, "m"),
    "mono-medium": ("RB Plex Mono", "mono-medium.woff2", 500, "mm"),
}
STACK = {"RB Plex": "'RB Plex',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif",
         "RB Plex Mono": "'RB Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"}
METRICS = json.loads((FONT_DIR / "metrics.json").read_text())
_cache: dict = {}


def _font_bytes(key: str, chars: set) -> bytes:
    text = "".join(sorted(chars | {" "}))
    if (key, text) in _cache:
        return _cache[(key, text)]
    data = (FONT_DIR / FACES[key][1]).read_bytes()
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont

        font = TTFont(io.BytesIO(data))
        opts = subset.Options()
        opts.flavor, opts.name_IDs, opts.notdef_outline = "woff2", ["*"], True
        opts.layout_features = ["kern", "liga", "tnum"]
        sub = subset.Subsetter(opts)
        sub.populate(text=text)
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = "woff2"
        font.save(buf)
        data = buf.getvalue()
    except Exception:
        pass
    _cache[(key, text)] = data
    return data


def tw(font: str, size: float, s: str) -> float:
    m = METRICS[font]
    return sum(m.get(ch, 0.6) for ch in s) * size


def fit(font: str, size: float, s: str, maxw: float) -> str:
    if tw(font, size, s) <= maxw:
        return s
    while s and tw(font, size, s + "…") > maxw:
        s = s[:-1]
    return s.rstrip() + "…"


def wrap(font: str, size: float, s: str, maxw: float, lines: int = 2) -> list:
    """Greedy word wrap into at most `lines` lines; the last line is truncated with an ellipsis."""
    words, out, cur = s.split(), [], ""
    for i, wd in enumerate(words):
        cand = (cur + " " + wd).strip()
        if tw(font, size, cand) <= maxw or not cur:
            cur = cand
            continue
        out.append(cur)
        if len(out) == lines - 1:
            out.append(fit(font, size, " ".join(words[i:]), maxw))
            return out
        cur = wd
    out.append(cur)
    return [fit(font, size, x, maxw) for x in out]


# ─────────────────────────────────────────────────────────────────────────────
#  Toolkit
# ─────────────────────────────────────────────────────────────────────────────
def esc(s: str) -> str:
    s = "".join(ch for ch in s if ch >= " " or ch == "\t")
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def n(v) -> str:
    if isinstance(v, int):
        return str(v)
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def mix(a: str, b: str, t: float) -> str:
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


BASE_CSS = """
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes ring{0%{transform:scale(.6);opacity:.8}100%{transform:scale(2.4);opacity:0}}
@keyframes flow{to{stroke-dashoffset:-24}}
.fx{transform-box:fill-box;transform-origin:center}
.ring{animation:ring 2.2s ease-out infinite}
.pulse{animation:pulse 2.4s ease-in-out infinite}
.flow{stroke-dasharray:4 8;animation:flow 1.2s linear infinite}
text{font-variant-numeric:tabular-nums}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


class Doc:
    def __init__(self, w: int, h: int, t: dict, title: str, desc: str = ""):
        self.w, self.h, self.t, self.title, self.desc = w, h, t, title, desc
        self.defs, self.css, self.body, self.used = [], [], [], {}
        self._n = 0

    def uid(self, p="u") -> str:
        self._n += 1
        return f"{p}{self._n}"

    def add(self, *parts):
        self.body.extend(parts)

    def render(self) -> str:
        css = []
        for key in sorted(self.used):
            fam, _, wt, _ = FACES[key]
            b64 = base64.b64encode(_font_bytes(key, self.used[key])).decode()
            css.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{b64}) format('woff2');font-weight:{wt}}}")
        css += [f".{c}{{font-family:{STACK[f]};font-weight:{w_}}}" for f, _, w_, c in FACES.values()]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'fill="none" role="img" aria-labelledby="title desc"><title id="title">{esc(self.title)}</title>'
                f'<desc id="desc">{esc(self.desc)}</desc><style>{"".join(css)}{BASE_CSS}{"".join(self.css)}</style>'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')


def T(d: Doc, x, y, s, font="sans", size=14, fill=None, anchor=None, ls=None, cls="", attrs="") -> str:
    a = [f'x="{n(x)}" y="{n(y)}"', f'class="{(FACES[font][3] + " " + cls).strip()}"', f'font-size="{n(size)}"']
    if fill:
        a.append(f'fill="{fill}"')
    if anchor:
        a.append(f'text-anchor="{anchor}"')
    if ls is not None:
        a.append(f'letter-spacing="{n(ls)}"')
    if attrs:
        a.append(attrs)
    if isinstance(s, str):
        d.used.setdefault(font, set()).update(s)
        inner = esc(s)
    else:  # list of (text, font, attrs) runs
        parts = []
        for txt, f2, extra in s:
            d.used.setdefault(f2, set()).update(txt)
            parts.append(f'<tspan class="{FACES[f2][3]}" {extra}>{esc(txt)}</tspan>')
        inner = "".join(parts)
    return f"<text {' '.join(a)}>{inner}</text>"


def card(d: Doc, label: str, meta: str = "", dot=True) -> None:
    t = d.t
    d.add(f'<rect x=".5" y=".5" width="{d.w - 1}" height="{d.h - 1}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>')
    if label:
        if dot:
            d.add(f'<rect x="24" y="23" width="7" height="7" rx="1.5" fill="{t["accent"]}"/>')
        d.add(T(d, 40 if dot else 24, 31, label, "mono-medium", 11, t["ink2"], ls=1.3))
    if meta:
        d.add(T(d, d.w - 24, 31, meta, "mono", 11, t["muted"], "end"))


def chip(d: Doc, x, y, text, col, filled=False, anchor="start") -> str:
    w_ = tw("mono-medium", 9.5, text) + 9.5 * .08 * len(text) + 14
    x0 = x - w_ if anchor == "end" else x
    t = d.t
    return (f'<rect x="{n(x0)}" y="{n(y - 12)}" width="{n(w_)}" height="18" rx="9" fill="{col if filled else t["card"]}" '
            f'stroke="{col}" stroke-opacity="{1 if filled else .55}"/>'
            + T(d, x0 + 7, y + 1.3, text, "mono-medium", 9.5, t["card"] if filled else col, ls=.76))


def pill(d: Doc, x, y, text) -> tuple:
    t = d.t
    w_ = tw("sans", 12.5, text) + 20
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w_)}" height="24" rx="12" fill="{t["card2"]}" stroke="{t["border"]}"/>'
            + T(d, x + 10, y + 16.3, text, "sans", 12.5, t["ink2"])), w_


def live_dot(d: Doc, x, y, col) -> str:
    return (f'<circle cx="{n(x)}" cy="{n(y)}" r="3.5" fill="{col}"/>'
            f'<circle class="fx ring" cx="{n(x)}" cy="{n(y)}" r="3.5" fill="{col}"/>')


# ─────────────────────────────────────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────────────────────────────────────
def build_header(t: dict) -> str:
    P = PROFILE
    H = 318
    d = Doc(W, H, t, f"{P['name']} — {P['role']}", " ".join(P["summary"]))
    d.defs.append(
        f'<pattern id="g1" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" stroke="{t["grid"]}" stroke-width="1"/></pattern>'
        f'<pattern id="g2" width="80" height="80" patternUnits="userSpaceOnUse"><path d="M80 0H0V80" stroke="{t["border"]}" stroke-width="1"/></pattern>'
        f'<radialGradient id="gf" cx=".78" cy=".42" r=".55"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
        f'<mask id="gm"><rect width="{W}" height="{H}" fill="url(#gf)"/></mask>'
        f'<clipPath id="cc"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="11.5"/></clipPath>')
    card(d, "", "")
    d.add(f'<g clip-path="url(#cc)" mask="url(#gm)"><rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/></g>')
    # status line
    d.add(live_dot(d, 44, 46, t["accent"]),
          T(d, 58, 50, "github.com/" + P["login"], "mono", 11.5, t["muted"]))
    # name + role + summary
    d.add(T(d, 38, 122, P["name"], "sans-semibold", 58, t["ink"], ls=-1.6),
          T(d, 40, 158, P["role"], "sans-medium", 19, t["ink2"]))
    for i, line in enumerate(P["summary"]):
        d.add(T(d, 40, 190 + i * 22, line, "sans", 14.5, t["muted"]))
    # a small network: input → hidden → hidden → output, with signals moving forward
    layers = [3, 5, 5, 2]
    xs = [636, 708, 780, 852]
    cy = 126
    nodes = [[(xs[li], cy + (i - (k - 1) / 2) * 30) for i in range(k)] for li, k in enumerate(layers)]
    edges = []
    for a_, b_ in zip(nodes, nodes[1:]):
        for p in a_:
            for q in b_:
                edges.append(f"M{n(p[0])} {n(p[1])}L{n(q[0])} {n(q[1])}")
    d.add(f'<path d="{"".join(edges)}" stroke="{t["border"]}" stroke-width="1"/>')
    rnd = random.Random(4)
    for k in range(7):
        route = [rnd.choice(layer) for layer in nodes]
        path = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in route)
        w0 = k / 7
        d.add(f'<circle r="2.6" fill="{t["accent"]}" opacity="0">'
              f'<animateMotion dur="4.2s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1" '
              f'keyTimes="0;{w0 * .55:.3f};{w0 * .55 + .4:.3f};1" calcMode="linear"/>'
              f'<animate attributeName="opacity" dur="4.2s" repeatCount="indefinite" values="0;0;1;1;0;0" '
              f'keyTimes="0;{w0 * .55:.3f};{w0 * .55 + .01:.3f};{w0 * .55 + .39:.3f};{w0 * .55 + .41:.3f};1"/></circle>')
    for li, layer in enumerate(nodes):
        for (x, y) in layer:
            out = li == len(nodes) - 1
            d.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="5.5" fill="{t["card"]}" stroke="{t["accent"] if out else t["faint"]}" stroke-width="1.4"/>')
            if out:
                d.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="2.2" fill="{t["accent"]}" class="pulse"/>')
    # spec strip
    d.add(f'<line x1="24" y1="244" x2="{W - 24}" y2="244" stroke="{t["border"]}"/>')
    colw = (W - 48) / len(P["spec"])
    for i, (k, v) in enumerate(P["spec"]):
        x = 40 + i * colw
        if i:
            d.add(f'<line x1="{n(24 + i * colw)}" y1="258" x2="{n(24 + i * colw)}" y2="298" stroke="{t["border"]}"/>')
        d.add(T(d, x, 270, k, "mono", 10.5, t["muted"], ls=1.2), T(d, x, 293, v, "sans-medium", 15, t["ink"]))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  PROFILE (terminal) · FOCUS (roadmap) — a half-width pair
# ─────────────────────────────────────────────────────────────────────────────
ROW2_H = 350


def build_profile(t: dict) -> str:
    rows = PROFILE["yaml"]
    d = Doc(HALF, ROW2_H, t, "profile.yml", "; ".join(f"{k}: {v}" for k, v in rows))
    card(d, "", "")
    d.add(f'<path d="M1 48H{HALF - 1}" stroke="{t["border"]}"/>')
    for i, c in enumerate([t["faint"], t["faint"], t["faint"]]):
        d.add(f'<circle cx="{24 + i * 16}" cy="25" r="4.5" fill="{c}" fill-opacity=".55"/>')
    d.add(T(d, HALF / 2, 29, "~/ratna-babu — profile.yml", "mono", 11, t["muted"], "middle"))
    cyc, hold_end = 14.0, 13.3
    lines = [[("$ ", "mono", f'fill="{t["accent"]}"'), ("cat profile.yml", "mono", f'fill="{t["ink"]}"')]]
    for k, v in rows:
        lines.append([(k, "mono", f'fill="{t["series"][0]}"'), (": ", "mono", f'fill="{t["faint"]}"'),
                      (v, "mono", f'fill="{t["ink"]}"')])
    lines.append([("$ ", "mono", f'fill="{t["accent"]}"')])
    lh = 24
    for i, runs in enumerate(lines):
        r = .35 + i * .16 + (.5 if i else 0)
        key = d.uid("ln")
        p_on, p_off = 100 * r / cyc, 100 * hold_end / cyc
        d.css.append(f"@keyframes {key}{{0%,{p_on - .01:.3f}%{{opacity:0}}{p_on:.3f}%,{p_off:.3f}%{{opacity:1}}"
                     f"{p_off + .01:.3f}%,100%{{opacity:0}}}}")
        d.add(f'<g style="animation:{key} {cyc}s linear -6s infinite">' + T(d, 24, 80 + i * lh, runs, "mono", 13) + "</g>")
    cx = 24 + tw("mono", 13, "$ ")
    d.add(f'<rect x="{n(cx)}" y="{80 + (len(lines) - 1) * lh - 11}" width="8" height="14" fill="{t["ink2"]}" '
          f'style="animation:blink 1.1s steps(1) infinite"/>')
    return d.render()


def build_focus(t: dict) -> str:
    lanes = PROFILE["focus"]
    d = Doc(HALF, ROW2_H, t, "Focus — now and next",
            "; ".join(f"{a}: {b} ({k})" for a, b, k in lanes))
    card(d, "FOCUS", "now → next")
    x0, x1 = 24, HALF - 24
    now = x0 + (x1 - x0) * .64
    top, pitch = 72, 60
    gid = d.uid("fg")
    d.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
                  f'<stop offset=".75" stop-color="{t["accent"]}" stop-opacity=".85"/><stop offset="1" stop-color="{t["accent"]}"/></linearGradient>'
                  f'<linearGradient id="{gid}n" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["ink2"]}" stop-opacity="0"/>'
                  f'<stop offset="1" stop-color="{t["ink2"]}" stop-opacity=".7"/></linearGradient>')
    labels = {"active": ("ACTIVE", t["accent"], True), "continuing": ("CONTINUING", t["accent"], False),
              "ongoing": ("ONGOING", t["ink2"], False), "planned": ("PLANNED", t["muted"], False)}
    for i, (lane, detail, kind) in enumerate(lanes):
        y = top + i * pitch
        lab, col, filled = labels[kind]
        d.add(T(d, x0, y + 14, lane, "sans-semibold", 14.5, t["ink"]),
              T(d, x0 + tw("sans-semibold", 14.5, lane) + 8, y + 14,
                fit("sans", 12.5, detail, x1 - x0 - tw("sans-semibold", 14.5, lane) - 104), "sans", 12.5, t["muted"]),
              chip(d, x1, y + 10, lab, col, filled, "end"))
        by = y + 26
        d.add(f'<rect x="{x0}" y="{by}" width="{n(x1 - x0)}" height="8" rx="4" fill="{t["card2"]}"/>')
        if kind in ("active", "continuing", "ongoing"):
            fill = f"url(#{gid})" if kind != "ongoing" else f"url(#{gid}n)"
            d.add(f'<rect x="{x0}" y="{by}" width="{n(now - x0)}" height="8" rx="4" fill="{fill}"/>')
        if kind in ("continuing", "ongoing"):
            d.add(f'<line x1="{n(now + 8)}" y1="{by + 4}" x2="{n(x1 - 40)}" y2="{by + 4}" stroke="{col}" stroke-width="2.5" '
                  f'stroke-linecap="round" class="flow" stroke-opacity=".7"/>')
        if kind == "planned":
            d.add(f'<rect x="{n(now + 8)}" y="{by}" width="{n(x1 - now - 8)}" height="8" rx="4" fill="none" stroke="{t["faint"]}" stroke-dasharray="3 3"/>')
        d.add(f'<line x1="{n(now)}" y1="{by - 6}" x2="{n(now)}" y2="{by + 14}" stroke="{t["accent"]}" stroke-dasharray="2 3" stroke-opacity=".7"/>')
        if kind == "active":
            d.add(live_dot(d, now, by + 4, t["accent"]))
    # time axis
    ay = top + len(lanes) * pitch + 10
    d.add(f'<line x1="{x0}" y1="{ay}" x2="{x1}" y2="{ay}" stroke="{t["border"]}"/>')
    for x, lab, anc in [(x0, "EARLIER", "start"), (now, "NOW", "middle"), (x1, "NEXT", "end")]:
        d.add(f'<line x1="{n(x)}" y1="{ay}" x2="{n(x)}" y2="{ay + 5}" stroke="{t["faint"]}"/>',
              T(d, x, ay + 19, lab, "mono-medium" if lab == "NOW" else "mono", 10, t["accent"] if lab == "NOW" else t["muted"], anc, ls=1))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  ARCHITECTURE
# ─────────────────────────────────────────────────────────────────────────────
def build_architecture(t: dict) -> str:
    P = PROFILE
    H = 452
    d = Doc(W, H, t, "Architecture: how the stack fits together",
            "Languages: " + ", ".join(P["languages"]) + ". " + ". ".join(
                f"{name.title()}: " + ", ".join(items) for _, name, _, items in P["layers"])
            + ". AI/ML (learning): " + ", ".join(P["ai"][3]) + ". Tooling: " + ", ".join(P["tooling"]) + ".")
    card(d, "ARCHITECTURE", "client → services → data")
    # languages rail
    d.add(T(d, 24, 72, "LANGUAGES", "mono", 10, t["muted"], ls=1.2))
    x = 112
    for lang in P["languages"]:
        s, w_ = pill(d, x, 56, lang)
        d.add(s)
        x += w_ + 8
    # layers
    gap, by, bh = 56, 100, 196
    bw = (W - 48 - 2 * gap) / 3
    boxes = []
    for i, (num, name, sub, items) in enumerate(P["layers"]):
        bx = 24 + i * (bw + gap)
        boxes.append(bx)
        d.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{t["card2"]}" stroke="{t["border"]}"/>',
              T(d, bx + 18, by + 28, [(num, "mono-medium", f'fill="{t["accent"]}"'), ("  " + name, "mono-medium", f'fill="{t["ink"]}"')],
                "mono-medium", 11, ls=1.2),
              T(d, bx + 18, by + 47, sub, "sans", 12.5, t["muted"]),
              f'<line x1="{bx + 18}" y1="{by + 60}" x2="{bx + bw - 18}" y2="{by + 60}" stroke="{t["border"]}"/>')
        for j, it in enumerate(items):
            iy = by + 86 + j * 23
            d.add(f'<rect x="{bx + 18}" y="{iy - 8}" width="6" height="6" rx="1.5" fill="{t["faint"]}"/>',
                  T(d, bx + 32, iy, it, "sans", 14, t["ink"]))
    # connectors between layers
    for i, lab in enumerate(["requests", "queries"]):
        xa, xb = boxes[i] + bw, boxes[i + 1]
        yc = by + bh / 2 - 14
        d.add(f'<line x1="{xa}" y1="{yc}" x2="{xb - 6}" y2="{yc}" stroke="{t["faint"]}"/>',
              f'<line x1="{xa}" y1="{yc}" x2="{xb - 6}" y2="{yc}" stroke="{t["accent"]}" stroke-width="2" class="flow"/>',
              f'<path d="M{xb - 7} {yc - 4}L{xb - 1} {yc}L{xb - 7} {yc + 4}" stroke="{t["faint"]}" stroke-linejoin="round"/>',
              f'<line x1="{xb}" y1="{yc + 28}" x2="{xa + 6}" y2="{yc + 28}" stroke="{t["faint"]}"/>',
              f'<path d="M{xa + 7} {yc + 24}L{xa + 1} {yc + 28}L{xa + 7} {yc + 32}" stroke="{t["faint"]}" stroke-linejoin="round"/>',
              T(d, (xa + xb) / 2, yc - 9, lab, "mono", 9.5, t["muted"], "middle"))
    # AI box (learning) under services + data, fed from services
    num, name, sub, items = P["ai"]
    ax, ay, aw, ah = boxes[1], by + bh + 40, boxes[2] + bw - boxes[1], 92
    d.add(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="10" fill="{t["card2"]}" stroke="{t["accent"]}" stroke-opacity=".45" stroke-dasharray="4 4"/>',
          T(d, ax + 18, ay + 28, [(num, "mono-medium", f'fill="{t["accent"]}"'), ("  " + name, "mono-medium", f'fill="{t["ink"]}"')],
            "mono-medium", 11, ls=1.2),
          T(d, ax + 18, ay + 60, "  ·  ".join(items), "sans", 14, t["ink"]),
          chip(d, ax + aw - 18, ay + 26, sub.upper(), t["accent"], False, "end"))
    sx = boxes[1] + bw / 2
    d.add(f'<line x1="{sx}" y1="{by + bh}" x2="{sx}" y2="{ay - 6}" stroke="{t["faint"]}"/>',
          f'<line x1="{sx}" y1="{by + bh}" x2="{sx}" y2="{ay - 6}" stroke="{t["accent"]}" stroke-width="2" class="flow" stroke-opacity=".8"/>',
          f'<path d="M{sx - 4} {ay - 7}L{sx} {ay - 1}L{sx + 4} {ay - 7}" stroke="{t["faint"]}" stroke-linejoin="round"/>',
          T(d, sx + 10, by + bh + 24, "inference", "mono", 9.5, t["muted"]))
    # tooling (under client)
    tx, ty = boxes[0], ay
    d.add(f'<rect x="{tx}" y="{ty}" width="{bw}" height="{ah}" rx="10" fill="{t["card2"]}" stroke="{t["border"]}"/>',
          T(d, tx + 18, ty + 28, [("05", "mono-medium", f'fill="{t["accent"]}"'), ("  TOOLING", "mono-medium", f'fill="{t["ink"]}"')],
            "mono-medium", 11, ls=1.2),
          *[T(d, tx + 18, ty + 54 + j * 20, line, "sans", 13, t["ink2"])
            for j, line in enumerate(wrap("sans", 13, " · ".join(P["tooling"]), bw - 36, 2))])
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  LINKS + FOOTER
# ─────────────────────────────────────────────────────────────────────────────
def link_icon(kind, x, y, c) -> str:
    s = f'stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "mail":
        return f'<rect x="{x - 9}" y="{y - 6.5}" width="18" height="13" rx="2.5" {s}/><path d="M{x - 8} {y - 5}L{x} {y + 1}L{x + 8} {y - 5}" {s}/>'
    if kind == "profile":
        return (f'<rect x="{x - 9}" y="{y - 7}" width="18" height="14" rx="2.5" {s}/><circle cx="{x - 3.5}" cy="{y - 1.5}" r="2.2" {s}/>'
                f'<path d="M{x - 7} {y + 4.5}c.8-2.2 2-3 3.5-3s2.7.8 3.5 3M{x + 2} {y - 2.5}H{x + 6}M{x + 2} {y + 1}H{x + 6}" {s}/>')
    return (f'<circle cx="{x}" cy="{y}" r="8.5" {s}/><ellipse cx="{x}" cy="{y}" rx="3.6" ry="8.5" {s}/>'
            f'<path d="M{x - 8.5} {y}H{x + 8.5}" {s}/>')


def build_button(t: dict, kind, label, caption) -> str:
    bw, bh = 290, 66
    d = Doc(bw, bh, t, f"{label} — {caption}", f"Link button: {label}.")
    d.add(f'<rect x=".5" y=".5" width="{bw - 1}" height="{bh - 1}" rx="10" fill="{t["card"]}" stroke="{t["border"]}"/>',
          f'<rect x="14" y="14" width="38" height="38" rx="8" fill="{t["card2"]}" stroke="{t["border"]}"/>',
          link_icon(kind, 33, 33, t["ink2"]),
          T(d, 66, 30, label, "sans-semibold", 15, t["ink"]),
          T(d, 66, 48, fit("mono", 10, caption, bw - 66 - 34) if len(caption) > 26 else caption, "mono", 10 if len(caption) > 26 else 11, t["muted"]))
    ax, ay = bw - 24, bh / 2
    d.add(f'<path d="M{ax - 5} {ay + 5}L{ax + 5} {ay - 5}M{ax - 2} {ay - 5}H{ax + 5}V{ay + 2}" stroke="{t["accent"]}" '
          f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')
    return d.render()


def build_footer(t: dict) -> str:
    H = 64
    d = Doc(W, H, t, "Footer", "Ratna Babu. Activity panels regenerate daily from the GitHub API.")
    d.add(f'<line x1="0" y1=".5" x2="{W}" y2=".5" stroke="{t["border"]}"/>',
          T(d, 0, 38, [(PROFILE["name"], "sans-semibold", f'fill="{t["ink"]}"'),
                       ("   Full-stack · AI · Open source", "sans", f'fill="{t["muted"]}"')], "sans", 14),
          live_dot(d, W - 360, 34, t["accent"]),
          T(d, W, 38, "Activity panels regenerate daily from the GitHub API", "mono", 11, t["muted"], "end"))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  LIVE DATA
# ─────────────────────────────────────────────────────────────────────────────
Q_MAIN = """query($login:String!){user(login:$login){followers{totalCount}
contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
totalPullRequestReviewContributions contributionCalendar{totalContributions
weeks{contributionDays{date contributionCount weekday}}}}}}"""
Q_REPOS = """query($login:String!,$cursor:String){user(login:$login){repositories(first:100,after:$cursor,
ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount pageInfo{hasNextPage endCursor}
nodes{name description stargazerCount forkCount pushedAt isArchived primaryLanguage{name color}
languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
EXCLUDE_LANGUAGES: set = set()  # e.g. {"Jupyter Notebook"} to leave notebooks out of the language split


def _gql(query: str, variables: dict, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "ratna-console"})
    with urllib.request.urlopen(req, timeout=40) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    return payload["data"]


def _derive(days: list, **rest) -> dict:
    best = run = 0
    for x in days:
        run = run + 1 if x["count"] else 0
        best = max(best, run)
    i, cur = len(days) - 1, 0
    if i >= 0 and days[i]["count"] == 0:
        i -= 1
    while i >= 0 and days[i]["count"]:
        cur += 1
        i -= 1
    weekday = [0] * 7
    for x in days:
        weekday[x["weekday"]] += x["count"]
    return {"days": days, "streak": cur, "best": best, "active": sum(1 for x in days if x["count"]),
            "weekday": weekday, **rest}


def fetch_live(login: str, token: str) -> dict:
    u = _gql(Q_MAIN, {"login": login}, token)["user"]
    cc = u["contributionsCollection"]
    days = [{"date": x["date"], "count": x["contributionCount"], "weekday": x["weekday"]}
            for w in cc["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    repos, langs, cursor, total_repos, stars = [], {}, None, 0, 0
    while True:
        r = _gql(Q_REPOS, {"login": login, "cursor": cursor}, token)["user"]["repositories"]
        total_repos = r["totalCount"]
        for node in r["nodes"]:
            stars += node["stargazerCount"]
            for e in node["languages"]["edges"]:
                if e["node"]["name"] not in EXCLUDE_LANGUAGES:
                    langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
            if not node["isArchived"]:
                repos.append({"name": node["name"], "description": node["description"] or "",
                              "stars": node["stargazerCount"], "forks": node["forkCount"], "pushed": node["pushedAt"],
                              "lang": (node["primaryLanguage"] or {}).get("name"),
                              "color": (node["primaryLanguage"] or {}).get("color")})
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]
    repos.sort(key=lambda x: (x["stars"], x["pushed"] or ""), reverse=True)
    return _derive(days, total=cc["contributionCalendar"]["totalContributions"],
                   commits=cc["totalCommitContributions"], prs=cc["totalPullRequestContributions"],
                   issues=cc["totalIssueContributions"], reviews=cc["totalPullRequestReviewContributions"],
                   followers=u["followers"]["totalCount"], stars=stars, repo_count=total_repos,
                   langs=sorted(langs.items(), key=lambda kv: -kv[1]), repos=repos[:4],
                   synced=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"))


def _skeleton() -> list:
    today = dt.date.today()
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)
    return [{"date": (start + dt.timedelta(days=i)).isoformat(), "count": 0,
             "weekday": ((start + dt.timedelta(days=i)).weekday() + 1) % 7} for i in range((today - start).days + 1)]


def sample_live() -> dict:
    rnd = random.Random(21)
    days = _skeleton()
    for x in days:
        o = dt.date.fromisoformat(x["date"]).toordinal()
        busy = .52 + .4 * math.sin(o / 17) * math.sin(o / 61 + 1) - (.25 if x["weekday"] in (0, 6) else 0)
        x["count"] = 0 if rnd.random() > busy else 1 + int(rnd.expovariate(.33))
    now = dt.datetime.now(dt.timezone.utc)
    repos = [
        {"name": "sample-ai-webapp", "description": "Sample repository card — your real repositories replace this after the first sync.",
         "stars": 12, "forks": 3, "pushed": (now - dt.timedelta(days=2)).isoformat(), "lang": "TypeScript", "color": "#3178c6"},
        {"name": "sample-ml-notebooks", "description": "Sample description text that wraps onto a second line to show how longer descriptions are truncated neatly.",
         "stars": 7, "forks": 1, "pushed": (now - dt.timedelta(days=9)).isoformat(), "lang": "Jupyter Notebook", "color": "#DA5B0B"},
        {"name": "sample-fastapi-service", "description": "Sample repository card.",
         "stars": 4, "forks": 0, "pushed": (now - dt.timedelta(days=30)).isoformat(), "lang": "Python", "color": "#3572A5"},
        {"name": "sample-portfolio", "description": "",
         "stars": 2, "forks": 0, "pushed": (now - dt.timedelta(hours=5)).isoformat(), "lang": "JavaScript", "color": "#f1e05a"},
    ]
    total = sum(x["count"] for x in days)
    return _derive(days, total=total, commits=int(total * .78), prs=41, issues=17, reviews=9,
                   followers=64, stars=57, repo_count=31,
                   langs=[("Python", 42), ("TypeScript", 21), ("JavaScript", 17), ("Jupyter Notebook", 9), ("CSS", 6), ("HTML", 3), ("Java", 2)],
                   repos=repos, synced=dt.date.today().isoformat(), sample=True)


def _meta(data, extra="") -> str:
    if data is None:
        return "awaiting first sync"
    if data.get("sample"):
        return "sample data · preview only"
    return (extra + " · " if extra else "") + f"synced {data['synced']}"


def _weeks(days: list) -> list:
    weeks = []
    for x in days:
        if not weeks or x["weekday"] == 0:
            weeks.append([])
        weeks[-1].append(x)
    return weeks


def _nice(v: float) -> int:
    if v <= 5:
        return 5
    mag = 10 ** int(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * mag:
            return int(m * mag)
    return int(10 * mag)


def _empty_note(d: Doc, x, y, anchor="middle") -> str:
    return T(d, x, y, "Appears after the first run of the Console workflow", "sans", 13, d.t["muted"], anchor)


# ─────────────────────────────────────────────────────────────────────────────
#  ACTIVITY (KPIs + weekly bars)
# ─────────────────────────────────────────────────────────────────────────────
def build_activity(t: dict, data: dict | None) -> str:
    H = 392
    days = data["days"] if data else _skeleton()
    weeks = _weeks(days)
    totals = [sum(x["count"] for x in w) for w in weeks]
    desc = ("Weekly contributions over the last twelve months. " +
            (f"{data['total']} contributions, {data['commits']} commits, {data['prs']} pull requests, "
             f"{data['reviews']} reviews, {data['issues']} issues, {data['active']} active days." if data else ""))
    d = Doc(W, H, t, "Activity — last 12 months", desc)
    card(d, "ACTIVITY", _meta(data, "last 12 months"))
    kpis = [("Contributions", "total"), ("Commits", "commits"), ("Pull requests", "prs"),
            ("Reviews", "reviews"), ("Issues", "issues"), ("Active days", "active")]
    cw = (W - 48) / len(kpis)
    for i, (lab, key) in enumerate(kpis):
        x = 24 + i * cw
        if i:
            d.add(f'<line x1="{n(x)}" y1="56" x2="{n(x)}" y2="108" stroke="{t["border"]}"/>')
        d.add(T(d, x + (16 if i else 0), 86, f"{data[key]:,}" if data else "—", "sans-semibold", 28, t["ink"]),
              T(d, x + (16 if i else 0), 106, lab.upper(), "mono", 10, t["muted"], ls=1))
    # chart
    cx0, cx1, cy0, cy1 = 60, W - 24, 152, 334
    top = _nice(max(totals) if data and max(totals) else 5)
    for k in range(3):
        v = top * k / 2
        y = cy1 - (cy1 - cy0) * k / 2
        d.add(f'<line x1="{cx0}" y1="{n(y)}" x2="{cx1}" y2="{n(y)}" stroke="{t["grid"] if k else t["border"]}"/>')
        if data:
            d.add(T(d, cx0 - 10, y + 4, f"{v:g}", "mono", 10, t["muted"], "end"))
    band = (cx1 - cx0) / len(weeks)
    bwid = max(2, band - 3)
    peak = max(range(len(totals)), key=lambda i: totals[i]) if data else None
    bars = []
    for i, v in enumerate(totals):
        if not data or v == 0:
            continue
        h = (cy1 - cy0) * v / top
        x = cx0 + i * band + (band - bwid) / 2
        r = min(2, bwid / 2, h / 2)
        bars.append(f"M{n(x)} {cy1}V{n(cy1 - h + r)}Q{n(x)} {n(cy1 - h)} {n(x + r)} {n(cy1 - h)}H{n(x + bwid - r)}"
                    f"Q{n(x + bwid)} {n(cy1 - h)} {n(x + bwid)} {n(cy1 - h + r)}V{cy1}Z")
    if bars:
        d.add(f'<path d="{"".join(bars)}" fill="{t["accent"]}"/>')
    if data:
        avg = sum(totals) / len(totals)
        ya = cy1 - (cy1 - cy0) * avg / top
        d.add(f'<line x1="{cx0}" y1="{n(ya)}" x2="{cx1}" y2="{n(ya)}" stroke="{t["ink2"]}" stroke-dasharray="3 4" stroke-opacity=".7"/>')
        lab = f"average {avg:.1f}"
        kx = cx1 - tw("mono", 10, lab)
        cl = tw("mono", 10, "contributions per week")
        d.add(f'<line x1="{n(kx - 34)}" y1="132" x2="{n(kx - 10)}" y2="132" stroke="{t["ink2"]}" stroke-dasharray="3 4"/>',
              T(d, cx1, 135.5, lab, "mono", 10, t["ink2"], "end"),
              f'<rect x="{n(kx - 56 - cl - 16)}" y="127" width="10" height="10" rx="2.5" fill="{t["accent"]}"/>',
              T(d, kx - 56 - cl, 135.5, "contributions per week", "mono", 10, t["ink2"]))
        if totals[peak]:
            px = cx0 + peak * band + band / 2
            py = cy1 - (cy1 - cy0) * totals[peak] / top
            wd = dt.date.fromisoformat(weeks[peak][0]["date"])
            lab = f"peak {totals[peak]} · week of {wd:%b} {wd.day}"
            anc = "end" if px > W * .7 else "start"
            d.add(f'<line x1="{n(px)}" y1="{n(py - 4)}" x2="{n(px)}" y2="{n(py - 14)}" stroke="{t["ink2"]}"/>',
                  T(d, px, py - 18, lab, "mono", 10, t["ink2"], anc))
        lx = cx0 + (len(weeks) - 1) * band + (band - bwid) / 2
        d.add(f'<rect x="{n(lx - 2)}" y="{cy0 - 4}" width="{n(bwid + 4)}" height="{cy1 - cy0 + 4}" rx="3" fill="none" '
              f'stroke="{t["accent"]}" stroke-opacity=".5" stroke-dasharray="2 3" class="pulse"/>')
    else:
        d.add(_empty_note(d, (cx0 + cx1) / 2, (cy0 + cy1) / 2))
    for i, w_ in enumerate(weeks):
        for x in w_:
            if x["date"].endswith("-01"):
                d.add(T(d, cx0 + i * band + band / 2, cy1 + 20, dt.date.fromisoformat(x["date"]).strftime("%b"),
                        "mono", 10, t["muted"], "middle"))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  CALENDAR heatmap
# ─────────────────────────────────────────────────────────────────────────────
def heat_ramp(t: dict) -> list:
    return [t["heat0"]] + [mix(t["heat0"], t["accent"], k) for k in (.32, .55, .78, 1.0)]


def build_calendar(t: dict, data: dict | None) -> str:
    H = 262
    days = data["days"] if data else _skeleton()
    weeks = _weeks(days)
    d = Doc(W, H, t, "Contribution calendar",
            f"{data['total']} contributions on {data['active']} active days in the last year." if data else "Contribution calendar.")
    card(d, "CONTRIBUTION CALENDAR", _meta(data, f"{data['total']:,} contributions" if data else ""))
    cell, gap = 12, 3
    pitch = cell + gap
    gx = W - 24 - len(weeks) * pitch + gap
    gy = 86
    ramp = heat_ramp(t)
    nz = sorted(x["count"] for x in days if x["count"])
    q = [nz[min(len(nz) - 1, len(nz) * k // 4)] for k in (1, 2, 3)] if nz else [1, 2, 3]

    def lvl(c):
        return 0 if c == 0 else 1 if c <= q[0] else 2 if c <= q[1] else 3 if c <= q[2] else 4

    paths = {k: [] for k in range(5)}
    for i, w_ in enumerate(weeks):
        for x in w_:
            cx, cy = gx + i * pitch, gy + x["weekday"] * pitch
            paths[lvl(x["count"])].append(f"M{cx + 2.5} {cy}h{cell - 5}q2.5 0 2.5 2.5v{cell - 5}q0 2.5-2.5 2.5h{-(cell - 5)}q-2.5 0-2.5-2.5v{-(cell - 5)}q0-2.5 2.5-2.5z")
    for k, p in paths.items():
        if p:
            d.add(f'<path d="{"".join(p)}" fill="{ramp[k]}"/>')
    if data:
        last = days[-1]
        lx, ly = gx + (len(weeks) - 1) * pitch, gy + last["weekday"] * pitch
        d.add(f'<rect x="{lx - 1.5}" y="{ly - 1.5}" width="{cell + 3}" height="{cell + 3}" rx="3.5" stroke="{t["ink"]}" stroke-width="1.2" class="pulse"/>')
    for i, w_ in enumerate(weeks):
        for x in w_:
            if x["date"].endswith("-01") or (i == 0 and x is w_[0] and int(x["date"][8:]) <= 7):
                if i < len(weeks) - 2:
                    d.add(T(d, gx + i * pitch, gy - 10, dt.date.fromisoformat(x["date"]).strftime("%b"), "mono", 10, t["muted"]))
    for wd, lab in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        d.add(T(d, gx - 10, gy + wd * pitch + 10, lab, "mono", 10, t["muted"], "end"))
    ly = gy + 7 * pitch + 30
    if data:
        dayname = ["Sundays", "Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays"]
        busiest = max(range(7), key=lambda i: data["weekday"][i])
        d.add(T(d, 24, ly, [("Most active on ", "sans", f'fill="{t["muted"]}"'), (dayname[busiest], "sans-medium", f'fill="{t["ink"]}"'),
                            ("   ·   longest streak ", "sans", f'fill="{t["muted"]}"'), (f"{data['best']} days", "sans-medium", f'fill="{t["ink"]}"'),
                            ("   ·   ", "sans", f'fill="{t["muted"]}"'), (f"{data['active']} active days", "sans-medium", f'fill="{t["ink"]}"')],
                "sans", 13))
    else:
        d.add(_empty_note(d, 24, ly, "start"))
    x = W - 24
    d.add(T(d, x, ly, "More", "mono", 10, t["muted"], "end"))
    x -= tw("mono", 10, "More") + 8
    for k in range(4, -1, -1):
        x -= cell
        d.add(f'<rect x="{x}" y="{ly - 10}" width="{cell}" height="{cell}" rx="2.5" fill="{ramp[k]}"/>')
        x -= 3
    d.add(T(d, x - 5, ly, "Less", "mono", 10, t["muted"], "end"))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  THIRDS: languages · weekly rhythm · streaks
# ─────────────────────────────────────────────────────────────────────────────
THIRD_H = 300


def build_languages(t: dict, data: dict | None) -> str:
    langs = data["langs"] if data else []
    tot = sum(v for _, v in langs) or 1
    top = langs[:5]
    other = tot - sum(v for _, v in top)
    rows = [(k, v, t["series"][i]) for i, (k, v) in enumerate(top)] + ([("Other", other, t["other"])] if other > 0 else [])
    d = Doc(THIRD, THIRD_H, t, "Languages by code size",
            "; ".join(f"{k} {100 * v / tot:.1f}%" for k, v, _ in rows) if data else "Language split.")
    card(d, "LANGUAGES", "by code size")
    x0, x1, y = 24, THIRD - 24, 62
    if rows:
        x = float(x0)
        span = x1 - x0 - 2 * (len(rows) - 1)
        segs = []
        for k, v, col in rows:
            w_ = max(2.0, span * v / tot)
            segs.append((x, w_, col))
            x += w_ + 2
        clip = d.uid("lc")
        d.defs.append(f'<clipPath id="{clip}"><rect x="{x0}" y="{y}" width="{x1 - x0}" height="10" rx="5"/></clipPath>')
        d.add(f'<g clip-path="url(#{clip})">' + "".join(f'<rect x="{n(a)}" y="{y}" width="{n(b)}" height="10" fill="{c}"/>' for a, b, c in segs) + "</g>")
        for i, (k, v, col) in enumerate(rows):
            ry = 108 + i * 28
            d.add(f'<rect x="{x0}" y="{ry - 9}" width="10" height="10" rx="2.5" fill="{col}"/>',
                  T(d, x0 + 18, ry, fit("sans", 13.5, k, 150), "sans", 13.5, t["ink"]),
                  T(d, x1, ry, f"{100 * v / tot:.1f}%", "mono", 12, t["muted"], "end"))
    else:
        d.add(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="10" rx="5" fill="{t["card2"]}"/>')
        for i in range(5):
            d.add(f'<rect x="{x0}" y="{100 + i * 28}" width="{n(60 + (i * 37) % 70)}" height="10" rx="3" fill="{t["card2"]}"/>')
    foot = f"across {data['repo_count']} public repos" if data else "awaiting first sync"
    d.add(T(d, x0, THIRD_H - 22, foot, "mono", 10, t["muted"]))
    return d.render()


def build_rhythm(t: dict, data: dict | None) -> str:
    vals = data["weekday"] if data else [0] * 7
    # Monday-first
    order = [1, 2, 3, 4, 5, 6, 0]
    labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    v = [vals[i] for i in order]
    full = ["Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays", "Sundays"]
    best = max(range(7), key=lambda i: v[i]) if data and max(v) else None
    d = Doc(THIRD, THIRD_H, t, "Weekly rhythm",
            ("Contributions by weekday: " + ", ".join(f"{l} {x}" for l, x in zip(labels, v))) if data else "Contributions by weekday.")
    card(d, "WEEKLY RHYTHM", "by weekday")
    x0, x1, y0, y1 = 24, THIRD - 24, 74, 226
    band = (x1 - x0) / 7
    bw = band - 10
    mx = max(v) or 1
    d.add(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{t["border"]}"/>')
    for i, val in enumerate(v):
        x = x0 + i * band + 5
        h = (y1 - y0) * val / mx if data else 18 + (i * 23) % 50
        col = t["accent"] if i == best else (t["neutral_bar"] if data else t["card2"])
        r = min(4, bw / 2, h / 2) if h else 0
        if h:
            d.add(f'<path d="M{n(x)} {y1}V{n(y1 - h + r)}Q{n(x)} {n(y1 - h)} {n(x + r)} {n(y1 - h)}H{n(x + bw - r)}'
                  f'Q{n(x + bw)} {n(y1 - h)} {n(x + bw)} {n(y1 - h + r)}V{y1}Z" fill="{col}"/>')
        d.add(T(d, x + bw / 2, y1 + 18, labels[i][0], "mono-medium" if i == best else "mono", 10.5,
                t["ink"] if i == best else t["muted"], "middle"))
        if i == best:
            d.add(T(d, x + bw / 2, y1 - h - 8, f"{val:,}", "mono-medium", 10.5, t["ink"], "middle"))
    if best is not None:
        d.add(T(d, x0, THIRD_H - 22, [("Most active on ", "sans", f'fill="{t["muted"]}"'), (full[best], "sans-medium", f'fill="{t["ink"]}"')], "sans", 13))
    else:
        d.add(T(d, x0, THIRD_H - 22, "awaiting first sync", "mono", 10, t["muted"]))
    return d.render()


def build_streaks(t: dict, data: dict | None) -> str:
    d = Doc(THIRD, THIRD_H, t, "Streaks",
            f"Current streak {data['streak']} days, longest {data['best']} days, {data['active']} active days in the last year." if data else "Streaks.")
    card(d, "STREAKS", "consecutive days")
    for i, (lab, key) in enumerate([("CURRENT", "streak"), ("LONGEST", "best")]):
        x = 24 + i * 128
        val = data[key] if data else None
        unit = "" if val is None else (" day" if val == 1 else " days")
        d.add(T(d, x, 104, [("—" if val is None else str(val), "sans-semibold", f'fill="{t["ink"]}"'),
                            (unit, "sans", f'font-size="15" fill="{t["muted"]}"')], "sans-semibold", 44),
              T(d, x, 126, lab, "mono", 10, t["muted"], ls=1.2))
        if i == 0 and data and val:
            d.add(live_dot(d, x + tw("sans-semibold", 44, str(val)) + tw("sans", 15, unit) + 12, 92, t["accent"]))
    # last 28 days
    d.add(T(d, 24, 166, "LAST 4 WEEKS", "mono", 10, t["muted"], ls=1.2))
    last = (data["days"] if data else _skeleton())[-28:]
    cw = (THIRD - 48 - 6 * 4) / 7
    for i, x in enumerate(last):
        r, c = divmod(i, 7)
        cx, cy = 24 + c * (cw + 4), 178 + r * 18
        on = data and x["count"] > 0
        d.add(f'<rect x="{n(cx)}" y="{cy}" width="{n(cw)}" height="14" rx="3" fill="{t["accent"] if on else t["card2"]}"'
              + (f' fill-opacity="{.45 + .55 * min(1, x["count"] / 6):.2f}"' if on else "") + "/>")
    foot = f"{data['active']} active days in the last year" if data else "awaiting first sync"
    d.add(T(d, 24, THIRD_H - 22, foot, "mono", 10, t["muted"]))
    return d.render()


# ─────────────────────────────────────────────────────────────────────────────
#  REPOSITORIES
# ─────────────────────────────────────────────────────────────────────────────
def _ago(iso: str | None) -> str:
    if not iso:
        return ""
    then = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    s = (dt.datetime.now(dt.timezone.utc) - then).total_seconds()
    for unit, sec in (("y", 31536000), ("mo", 2592000), ("d", 86400), ("h", 3600)):
        if s >= sec:
            return f"updated {int(s // sec)}{unit} ago"
    return "updated just now"


def build_repos(t: dict, data: dict | None) -> str:
    H = 360
    repos = data["repos"] if data else []
    d = Doc(W, H, t, "Repositories",
            "; ".join(f"{r['name']}: {r['description']} ({r['stars']} stars)" for r in repos) if repos else "Top public repositories.")
    card(d, "REPOSITORIES", "sample data · preview only" if data and data.get("sample") else
         ("top public repos · by stars, then recent activity" if data else "awaiting first sync"))
    cw, ch = (W - 48 - 16) / 2, 128
    for i in range(4):
        x = 24 + (i % 2) * (cw + 16)
        y = 56 + (i // 2) * (ch + 16)
        d.add(f'<rect x="{n(x)}" y="{y}" width="{n(cw)}" height="{ch}" rx="10" fill="{t["card2"]}" stroke="{t["border"]}"/>')
        if i >= len(repos):
            d.add(f'<rect x="{n(x + 18)}" y="{y + 22}" width="140" height="12" rx="3" fill="{t["border"]}"/>'
                  f'<rect x="{n(x + 18)}" y="{y + 50}" width="{n(cw - 80)}" height="9" rx="3" fill="{t["border"]}" fill-opacity=".6"/>'
                  f'<rect x="{n(x + 18)}" y="{y + 68}" width="{n(cw - 160)}" height="9" rx="3" fill="{t["border"]}" fill-opacity=".6"/>')
            if not data and i == 0:
                d.add(T(d, x + 18, y + ch - 20, "Appears after the first run of the Console workflow", "sans", 12.5, t["muted"]))
            continue
        r = repos[i]
        # repo glyph
        gx, gy = x + 18, y + 18
        s = f'stroke="{t["muted"]}" stroke-width="1.4" stroke-linejoin="round" fill="none"'
        d.add(f'<path d="M{gx + 1} {gy + 1}h9a3 3 0 0 1 3 3v11h-9a3 3 0 0 0-3 0z" {s}/>'
              f'<path d="M{gx + 1} {gy + 1}v14" {s}/>')
        d.add(T(d, gx + 22, gy + 13, fit("sans-semibold", 15.5, r["name"], cw - 60), "sans-semibold", 15.5, t["ink"]))
        desc = r["description"].strip() or "No description provided."
        for j, line in enumerate(wrap("sans", 13, desc, cw - 36, 2)):
            d.add(T(d, x + 18, y + 62 + j * 19, line, "sans", 13, t["muted"] if r["description"] else t["faint"]))
        fy = y + ch - 20
        fx = x + 18
        if r.get("lang"):
            col = r.get("color") or t["other"]
            d.add(f'<circle cx="{n(fx + 5)}" cy="{fy - 4}" r="5" fill="{col}"/>',
                  T(d, fx + 15, fy, r["lang"], "mono", 11, t["ink2"]))
            fx += 15 + tw("mono", 11, r["lang"]) + 18
        # star + fork counts
        st = f'stroke="{t["muted"]}" stroke-width="1.3" stroke-linejoin="round" fill="none"'
        sx, sy = fx + 6, fy - 4
        pts = " ".join(f"{n(sx + (6 if k % 2 == 0 else 2.6) * math.sin(math.pi * k / 5))},{n(sy - (6 if k % 2 == 0 else 2.6) * math.cos(math.pi * k / 5))}" for k in range(10))
        d.add(f'<polygon points="{pts}" {st}/>', T(d, fx + 16, fy, f"{r['stars']:,}", "mono", 11, t["ink2"]))
        fx += 16 + tw("mono", 11, f"{r['stars']:,}") + 16
        d.add(f'<path d="M{fx + 2} {fy - 9}v3a3 3 0 0 0 3 3h4a3 3 0 0 0 3-3v-3M{fx + 7} {fy - 3}v4" {st}/>'
              f'<circle cx="{fx + 2}" cy="{fy - 10}" r="1.6" {st}/><circle cx="{fx + 12}" cy="{fy - 10}" r="1.6" {st}/><circle cx="{fx + 7}" cy="{fy + 2}" r="1.6" {st}/>',
              T(d, fx + 20, fy, f"{r['forks']:,}", "mono", 11, t["ink2"]))
        d.add(T(d, x + cw - 18, fy, _ago(r.get("pushed")), "mono", 11, t["muted"], "end"))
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
        write(ASSETS / f"header-{name}.svg", build_header(t))
        write(ASSETS / f"profile-{name}.svg", build_profile(t))
        write(ASSETS / f"focus-{name}.svg", build_focus(t))
        write(ASSETS / f"architecture-{name}.svg", build_architecture(t))
        for kind, label, cap in PROFILE["links"]:
            write(ASSETS / f"link-{label.lower()}-{name}.svg", build_button(t, kind, label, cap))
        write(ASSETS / f"footer-{name}.svg", build_footer(t))


def build_live(args: list):
    if "--sample" in args:
        data = sample_live()
    elif "--placeholder" in args:
        data = None
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("Set GITHUB_TOKEN (the workflow does this for you), or use --sample / --placeholder.")
        data = fetch_live(os.environ.get("GH_LOGIN") or PROFILE["login"], token)
    out = Path(os.environ.get("LIVE_OUT", LIVE))
    for name, t in THEMES.items():
        write(out / f"activity-{name}.svg", build_activity(t, data))
        write(out / f"calendar-{name}.svg", build_calendar(t, data))
        write(out / f"languages-{name}.svg", build_languages(t, data))
        write(out / f"rhythm-{name}.svg", build_rhythm(t, data))
        write(out / f"streaks-{name}.svg", build_streaks(t, data))
        write(out / f"repos-{name}.svg", build_repos(t, data))


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv and argv[0] == "live":
        build_live(argv[1:])
    else:
        build_static()
        if not (LIVE / "activity-dark.svg").exists():
            build_live(["--placeholder"])
