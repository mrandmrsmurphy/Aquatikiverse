#!/usr/bin/env python3
"""
2026-12-25_sol_diagram.py

Writes images/Sol_system_diagram.svg: architecture diagram of the Sol System
(Sol System/Sol System.md), standard library only, in the same style as the
other 2026-12-25 system diagrams.

Top panel: inner system on a linear 0-3.4 AU scale, with Mercury, Venus,
    Earth, Mars, Ceres, and the asteroid belt marked at roughly 2.1-3.3 AU.
Middle panel: the eight planets on a linear 0-32 AU scale.
Bottom panel: Neptune and the dwarf planets on a linear 30-70 AU scale, with
    the Kuiper belt marked at roughly 30-50 AU.

Planet and dwarf-planet dots are proportional to radius within each panel,
not to the distance scale or the Sun. Orbits are drawn as circles at the
semimajor axis; eccentricities are omitted from the drawing and listed in
the labels only where they are large. All numbers come from Sol System.md.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Sol_system_diagram.svg"))

# name, a, period label, radius R⊕, colour
INNER = [
    ("Mercury", 0.387, "0.241 yr", 0.383, "#b0a090"),
    ("Venus", 0.723, "0.615 yr", 0.950, "#e0c070"),
    ("Earth", 1.000, "1.000 yr", 1.000, "#4a90c8"),
    ("Mars", 1.524, "1.881 yr", 0.532, "#c06040"),
    ("Ceres", 2.770, "4.610 yr", 0.074, "#9a9080"),
]
PLANETS = [
    ("Mercury", 0.387, 0.383, "#b0a090"),
    ("Venus", 0.723, 0.950, "#e0c070"),
    ("Earth", 1.000, 1.000, "#4a90c8"),
    ("Mars", 1.524, 0.532, "#c06040"),
    ("Jupiter", 5.203, 10.973, "#d8b070"),
    ("Saturn", 9.537, 9.140, "#e0d090"),
    ("Uranus", 19.189, 3.981, "#7ec8c8"),
    ("Neptune", 30.070, 3.865, "#4060c0"),
]
OUTER = [
    ("Neptune", 30.070, "164.9 yr", 3.865, "#4060c0"),
    ("Pluto", 39.5, "248 yr", 0.187, "#c8b090"),
    ("Haumea", 43.1, "283 yr", 0.112, "#d0d0d0"),
    ("Makemake", 45.6, "308 yr", 0.112, "#c07060"),
    ("Eris", 67.9, "560 yr", 0.188, "#e8e0d0"),
]


def g(lam, mu, s1, s2):
    s = s1 if lam < mu else s2
    return math.exp(-0.5 * ((lam - mu) / s) ** 2)


def cmf(lam):
    x = 1.056 * g(lam, 599.8, 37.9, 31.0) + 0.362 * g(lam, 442.0, 16.0, 26.7) - 0.065 * g(lam, 501.1, 20.4, 26.2)
    y = 0.821 * g(lam, 568.8, 46.9, 40.5) + 0.286 * g(lam, 530.9, 16.3, 31.1)
    z = 1.217 * g(lam, 437.0, 11.8, 36.0) + 0.681 * g(lam, 459.0, 26.0, 13.8)
    return x, y, z


def blackbody_hex(T):
    X = Y = Z = 0.0
    for lam in range(360, 831):
        b = lam ** -5 / math.expm1(1.4388e7 / (lam * T))
        x, y, z = cmf(lam)
        X += b * x
        Y += b * y
        Z += b * z
    X, Z = X / Y, Z / Y
    rgb = [3.2406 * X - 1.5372 - 0.4986 * Z,
           -0.9689 * X + 1.8758 + 0.0415 * Z,
           0.0557 * X - 0.2040 + 1.0570 * Z]
    rgb = [max(c, 0.0) for c in rgb]
    m = max(rgb)
    out = []
    for c in rgb:
        c /= m
        s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(int(round(255 * s)))
    return "#%02x%02x%02x" % tuple(out)


W, H = 1400, 1280
SUN = blackbody_hex(5772)


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def main():
    parts = []
    a = parts.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">')
    a("<title>Sol System diagram</title>")
    a("<desc>Reference diagram of the Solar System from the Sol System hub: inner planets and Ceres, the eight planets, and the outer dwarf planets. Distances use the hub semimajor axes. Dot sizes follow radius within each panel. Eccentric orbits are drawn as circles.</desc>")
    a(f'<rect width="{W}" height="{H}" fill="#000"/>')
    a('<style>text{font-family:Helvetica,Arial,sans-serif;fill:#fff} .s{font-size:15px} .t{font-size:22px;font-weight:700} .h{font-size:17px;font-weight:700} .n{font-size:13px;fill:#ccc}</style>')
    a('<text class="t" x="40" y="42">Sol System</text>')
    a('<text class="n" x="40" y="66">Reference diagram from Sol System.md. Orbit marks are semimajor axes; eccentricities are not drawn. Dot sizes follow radius within each panel, not distance.</text>')

    def axis(x0, x1, y, amin, amax, ticks):
        a(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#888" stroke-width="1.5"/>')
        span = x1 - x0
        for t in ticks:
            x = x0 + (t - amin) / (amax - amin) * span
            a(f'<line x1="{x:.1f}" y1="{y-6}" x2="{x:.1f}" y2="{y+6}" stroke="#888"/>')
            a(f'<text class="n" x="{x:.1f}" y="{y+24}" text-anchor="middle">{t:g}</text>')
        a(f'<text class="n" x="{x1}" y="{y+44}" text-anchor="end">AU</text>')
        return lambda au: x0 + (au - amin) / (amax - amin) * span

    def sun(x, y):
        a(f'<circle cx="{x}" cy="{y}" r="11" fill="{SUN}"/>')
        a(f'<text class="s" x="{x}" y="{y-18}" text-anchor="middle">Sun</text>')

    # Inner panel
    a('<text class="h" x="40" y="108">Inner system, linear 0–3.4 AU</text>')
    y1 = 210
    xmap = axis(90, 1320, y1, 0.0, 3.4, [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    # asteroid belt
    bx0, bx1 = xmap(2.1), xmap(3.3)
    a(f'<rect x="{bx0:.1f}" y="{y1-28}" width="{bx1-bx0:.1f}" height="56" fill="#3a3428" opacity="0.9"/>')
    a(f'<text class="n" x="{(bx0+bx1)/2:.1f}" y="{y1-36}" text-anchor="middle">asteroid belt ~2.1–3.3 AU</text>')
    sun(xmap(0.0), y1)
    for i, (name, au, per, rad, col) in enumerate(INNER):
        x = xmap(au)
        r = max(3.5, 7.0 * rad)
        a(f'<circle cx="{x:.1f}" cy="{y1}" r="{r:.1f}" fill="{col}"/>')
        above = name != "Ceres" and i % 2 == 0
        if name == "Ceres":
            ty = y1 + 58 + r
        else:
            ty = y1 - 22 - r if above else y1 + 58 + r
        a(f'<text class="s" x="{x:.1f}" y="{ty:.1f}" text-anchor="middle">{esc(name)}</text>')
        a(f'<text class="n" x="{x:.1f}" y="{ty + 16:.1f}" text-anchor="middle">{au:g} AU · {per}</text>')

    # Planet panel
    a('<text class="h" x="40" y="340">Eight planets, linear 0–32 AU</text>')
    y2 = 470
    xmap = axis(90, 1320, y2, 0.0, 32.0, [0, 5, 10, 15, 20, 25, 30])
    sun(xmap(0.0), y2)
    # inner planets are crowded on this scale; mark them as a group
    a(f'<text class="n" x="{xmap(1.0):.1f}" y="{y2+58}" text-anchor="middle">Mercury–Mars</text>')
    for i, (name, au, rad, col) in enumerate(PLANETS):
        x = xmap(au)
        r = max(3.0, 1.15 * rad)
        a(f'<circle cx="{x:.1f}" cy="{y2}" r="{r:.1f}" fill="{col}"/>')
        if name in ("Mercury", "Venus", "Earth", "Mars"):
            continue
        above = i % 2 == 0
        ty = y2 - 20 - r if above else y2 + 36 + r
        a(f'<text class="s" x="{x:.1f}" y="{ty:.1f}" text-anchor="middle">{esc(name)}</text>')
        a(f'<text class="n" x="{x:.1f}" y="{ty+16:.1f}" text-anchor="middle">{au:g} AU</text>')

    # Outer panel
    a('<text class="h" x="40" y="640">Outer dwarf planets, linear 30–70 AU</text>')
    y3 = 780
    xmap = axis(90, 1320, y3, 30.0, 70.0, [30, 40, 50, 60, 70])
    kx0, kx1 = xmap(30.0), xmap(50.0)
    a(f'<rect x="{kx0:.1f}" y="{y3-28}" width="{kx1-kx0:.1f}" height="56" fill="#243044" opacity="0.95"/>')
    a(f'<text class="n" x="{kx1 + 14:.1f}" y="{y3-34}">Kuiper belt ~30–50 AU</text>')
    outer_labels = {
        "Neptune": (False, 0),
        "Pluto": (True, 36),
        "Haumea": (False, 0),
        "Makemake": (True, 28),
        "Eris": (True, 0),
    }
    for name, au, per, rad, col in OUTER:
        x = xmap(au)
        r = max(4.0, 18.0 * rad) if name != "Neptune" else 10.0
        a(f'<circle cx="{x:.1f}" cy="{y3}" r="{r:.1f}" fill="{col}"/>')
        above, extra = outer_labels[name]
        ty = (y3 - 22 - r - extra) if above else (y3 + 62 + r)
        a(f'<text class="s" x="{x:.1f}" y="{ty:.1f}" text-anchor="middle">{esc(name)}</text>')
        a(f'<text class="n" x="{x:.1f}" y="{ty+16:.1f}" text-anchor="middle">{au:g} AU · {per}</text>')

    # Size inset
    a('<text class="h" x="40" y="920">Relative radii, not to the distance scales</text>')
    # Sun 109 R⊕, Jupiter 10.973, Earth 1. Draw Sun at 70 px radius, others to scale.
    sun_r = 72.0
    a(f'<circle cx="160" cy="1080" r="{sun_r}" fill="{SUN}"/>')
    a('<text class="s" x="160" y="1172" text-anchor="middle">Sun 109 R⊕</text>')
    j_r = sun_r * (10.973 / 109.0)
    a(f'<circle cx="320" cy="1080" r="{j_r:.1f}" fill="#d8b070"/>')
    a('<text class="s" x="320" y="1172" text-anchor="middle">Jupiter 10.97 R⊕</text>')
    e_r = max(2.2, sun_r * (1.0 / 109.0))
    a(f'<circle cx="430" cy="1080" r="{e_r:.1f}" fill="#4a90c8"/>')
    a('<text class="s" x="430" y="1172" text-anchor="middle">Earth 1 R⊕</text>')

    a('<text class="n" x="520" y="1040">Sun: G2 V, 1 M☉, 1 L☉, 5,772 K, about 4.6 Gyr.</text>')
    a('<text class="n" x="520" y="1064">Eight planets; five dwarf planets. Ceres is in the asteroid belt.</text>')
    a('<text class="n" x="520" y="1088">Pluto, Haumea and Makemake are Kuiper-belt bodies; Eris is a scattered-disc body</text>')
    a('<text class="n" x="520" y="1112">with a = 67.9 AU and e = 0.438. Its circle on this diagram is only the semimajor axis.</text>')
    a('<text class="n" x="520" y="1148">Sources and the full tables are on Sol System.md. This drawing is a map of those</text>')
    a('<text class="n" x="520" y="1172">semimajor axes, not an orbital simulation and not a size-and-distance picture.</text>')

    a("</svg>")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
