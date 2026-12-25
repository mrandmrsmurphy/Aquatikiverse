#!/usr/bin/env python3
"""
2026-12-25_altmania_diagram.py

Writes images/Altmania_system_diagram.svg: architecture diagram of the
Altmania System (Altmania System/*.md), standard library only, in the same
style as 2026-12-25_methuselan_diagram.py.

Top: binary on a linear 0-16 AU scale, with barycentric axes 8.077 / 6.923 AU,
apsides 14.4 / 15.6 AU, and the circumstellar stability screens 3.70 / 4.11 AU.
Middle: Altmania A's three planets on a linear 0-0.90 AU scale, with the
conservative water-zone comparison 0.324-0.610 AU.
Bottom: Altmania B's three planets on the same 0-0.90 AU scale, with the
water-zone comparison 0.453-0.839 AU.

Planet dots are proportional to radius, not to the distance scale or the
stars. Circumstellar orbits are treated as circular. All numbers come from
the system, star and planet pages.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Altmania_system_diagram.svg"))

A_PLANETS = [
    # name, a, period, flux, radius, mass, colour, note
    ("Iodulon", 0.25, "58.9 d", 1.60, 0.95, 0.856, "#d4b45a", "halogen terrestrial"),
    ("Nasia", 0.32, "85.4 d", 0.977, 1.02, 1.04, "#3d9a6a", "ocean world, colony"),
    ("Thionis", 0.40, "119.3 d", 0.625, 1.1, 1.3, "#c4a46a", "SO₂ seas"),
]
B_PLANETS = [
    ("Neonova", 0.20, "39.1 d", 5.0, 1.5, 4.0, "#e08a4a", "neon-rich super-Earth"),
    ("Dunamas", 0.45, "132 d", 0.99, 1.054, 1.05, "#3d9a6a", "ringed ocean world, colony"),
    ("Azotia", 0.72, "267 d", 0.388, 1.30, 2.0, "#7aa0c8", "ammonia–water seas"),
]
HZ_A = (0.324, 0.610)
HZ_B = (0.453, 0.839)
STAB_A, STAB_B = 3.70, 4.11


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


ARC_H = 130.0


def _ends(cx, cy, r):
    s = min(ARC_H / max(r, 1e-6), 1.0)
    c = math.sqrt(max(0.0, 1.0 - s * s))
    return cx + r * c, cy - r * s, cy + r * s


def annulus(cx, cy, r0, r1):
    x1, y1a, y1b = _ends(cx, cy, r1)
    x0, y0a, y0b = _ends(cx, cy, r0)
    return (f'M {x1:.1f} {y1a:.1f} A {r1:.1f} {r1:.1f} 0 0 1 {x1:.1f} {y1b:.1f} '
            f'L {x0:.1f} {y0b:.1f} A {r0:.1f} {r0:.1f} 0 0 0 {x0:.1f} {y0a:.1f} Z')


def arc(cx, cy, r):
    x, ya, yb = _ends(cx, cy, r)
    return f'M {x:.1f} {ya:.1f} A {r:.1f} {r:.1f} 0 0 1 {x:.1f} {yb:.1f}'


def planet_panel(a, title, star_name, star_line, star_col, planets, hz, y_title):
    a(f'<text class="t node" x="40" y="{y_title}">{title}</text>')
    a(f'<text class="t sub" x="280" y="{y_title}">linear scale, AU from the star</text>')
    cx, cy = 90, y_title + 210
    au_px = 1400.0  # 0.90 AU = 1260 px

    a(f'<path d="{annulus(cx, cy, hz[0] * au_px, hz[1] * au_px)}" fill="#2f9e5a" fill-opacity="0.35"/>')
    hz_mid = 0.5 * (hz[0] + hz[1]) * au_px
    a(f'<text class="t small" x="{cx + hz_mid:.1f}" y="{cy - ARC_H - 14:.1f}" text-anchor="middle" '
      f'style="fill:#7fd6a0">water-zone comparison {hz[0]}–{hz[1]} AU</text>')

    a(f'<circle cx="{cx}" cy="{cy}" r="18" fill="{star_col}"/>')
    a(f'<text class="t node" x="{cx}" y="{cy + 46}" text-anchor="middle">{star_name}</text>')
    a(f'<text class="t small" x="{cx}" y="{cy + 66}" text-anchor="middle">{star_line}</text>')

    r_scale = 7.0
    # alternate label side to keep neighbours apart
    for k, (name, au, per, flux, rad, mass, col, note) in enumerate(planets):
        r = au * au_px
        a(f'<path class="orbit" d="{arc(cx, cy, r)}"/>')
        px = cx + r
        a(f'<circle cx="{px:.1f}" cy="{cy}" r="{max(rad * r_scale, 5):.1f}" fill="{col}"/>')
        # inner two planets: labels above / below; outer planet: labels above
        above = k != 1
        lx = px
        if k == 0:
            lx = px - 10
        elif k == 1:
            lx = px + 8
        if above:
            a(f'<text class="t node" x="{lx:.1f}" y="{cy - 26}" text-anchor="middle">{name}</text>')
            for j, line in enumerate([f"{au} AU · {per}", f"{flux:g} S⊕",
                                      f"{mass:g} M⊕ · {rad:g} R⊕", note]):
                a(f'<text class="t small" x="{lx:.1f}" y="{cy - 46 - 18 * j}" text-anchor="middle">{line}</text>')
        else:
            a(f'<text class="t node" x="{lx:.1f}" y="{cy + 36}" text-anchor="middle">{name}</text>')
            for j, line in enumerate([f"{au} AU · {per}", f"{flux:g} S⊕",
                                      f"{mass:g} M⊕ · {rad:g} R⊕", note]):
                a(f'<text class="t small" x="{lx:.1f}" y="{cy + 56 + 18 * j}" text-anchor="middle">{line}</text>')

    ya = cy + 175
    x_end = cx + 0.90 * au_px
    a(f'<line x1="{cx}" y1="{ya}" x2="{x_end:.1f}" y2="{ya}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 10):
        au = t * 0.10
        x = cx + au * au_px
        a(f'<line x1="{x:.1f}" y1="{ya}" x2="{x:.1f}" y2="{ya + 9}" stroke="#888" stroke-width="1.5"/>')
        a(f'<text class="t axis" x="{x:.1f}" y="{ya + 27}" text-anchor="middle">{au:.1f}</text>')
    return ya + 50


def main():
    W, H = 1400, 1620
    s = []
    a = s.append
    a('<?xml version="1.0" encoding="UTF-8" standalone="no"?>')
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">')
    a('<title>Altmania System: architecture</title>')
    a('<desc>Wide K-dwarf binary Altmania A (K6 V) and B (K4 V) at 15 AU, with three circumstellar '
      'planets around each star. Water-zone comparisons 0.324-0.610 AU around A and 0.453-0.839 AU '
      'around B. Stability screens 3.70 and 4.11 AU. Planet sizes proportional to radius, not to '
      'distance scale.</desc>')
    a('<style>'
      '.t{font-family:Helvetica,Arial,sans-serif;fill:#fff}'
      '.title{font-size:34px;font-weight:bold}'
      '.sub{font-size:18px;fill:#bbb}'
      '.node{font-size:20px;font-weight:bold}'
      '.small{font-size:15px;fill:#ccc}'
      '.axis{font-size:15px;fill:#aaa}'
      '.orbit{fill:none;stroke:#777;stroke-width:1.5}'
      '</style>')
    a(f'<rect width="{W}" height="{H}" fill="black"/>')

    a('<text class="t title" x="40" y="58">Altmania System</text>')
    a('<text class="t sub" x="40" y="88">Wide binary · 1.30 M☉ · 15 AU · e = 0.04 · ~51 yr · six planets, '
      'three around each star</text>')

    col_a = blackbody_hex(4120)
    col_b = blackbody_hex(4490)

    # ----- binary -----
    a('<text class="t node" x="40" y="136">Binary orbit</text>')
    a('<text class="t sub" x="180" y="136">linear scale, AU from the barycentre · relative separation 15 AU</text>')
    # place barycentre so A at -8.077 and B at +6.923 fit
    bx, by = 720, 250
    au_b = 70.0
    xa = bx - 8.077 * au_b
    xb = bx + 6.923 * au_b
    # relative orbit ellipse around A? Show stars on a line through barycentre, with apsides ticks
    a(f'<line x1="{xa - 40:.1f}" y1="{by}" x2="{xb + 40:.1f}" y2="{by}" stroke="#444" stroke-width="1"/>')
    a(f'<circle cx="{bx}" cy="{by}" r="3" fill="#888"/>')
    a(f'<text class="t axis" x="{bx}" y="{by + 22}" text-anchor="middle">barycentre</text>')
    a(f'<circle cx="{xa:.1f}" cy="{by}" r="16" fill="{col_a}"/>')
    a(f'<circle cx="{xb:.1f}" cy="{by}" r="18" fill="{col_b}"/>')
    a(f'<text class="t node" x="{xa:.1f}" y="{by - 28}" text-anchor="middle">Altmania A</text>')
    a(f'<text class="t small" x="{xa:.1f}" y="{by - 48}" text-anchor="middle">K6 V · 0.60 M☉ · 0.10 L☉ · 4,120 K</text>')
    a(f'<text class="t node" x="{xb:.1f}" y="{by - 28}" text-anchor="middle">Altmania B</text>')
    a(f'<text class="t small" x="{xb:.1f}" y="{by - 48}" text-anchor="middle">K4 V · 0.70 M☉ · 0.20 L☉ · 4,490 K</text>')
    a(f'<text class="t small" x="{(xa + bx) / 2:.1f}" y="{by + 48}" text-anchor="middle">8.077 AU</text>')
    a(f'<text class="t small" x="{(xb + bx) / 2:.1f}" y="{by + 48}" text-anchor="middle">6.923 AU</text>')
    a(f'<text class="t small" x="{bx}" y="{by + 78}" text-anchor="middle">'
      f'a = 15 AU · e = 0.04 · 14.4–15.6 AU · ~51 yr · stability screens ≈{STAB_A} AU (A) and ≈{STAB_B} AU (B)</text>')

    y = planet_panel(a, "Around Altmania A", "A", "K6 V · 0.62 R☉", col_a, A_PLANETS, HZ_A, 400)
    planet_panel(a, "Around Altmania B", "B", "K4 V · 0.74 R☉", col_b, B_PLANETS, HZ_B, y + 40)

    a(f'<text class="t sub" x="40" y="{H - 52}">Planet dots proportional to radius, not to the distance scale. '
      f'Water-zone edges are modeled comparisons, not climate predictions.</text>')
    a(f'<text class="t sub" x="40" y="{H - 28}">Nasia and Dunamas sit near the inner comparison edges. '
      f'Thionis and Azotia lie inside the broad water-zone comparison but keep sulfur and ammonia climates.</text>')

    a('</svg>')
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")
    print("A", col_a, "B", col_b)


if __name__ == "__main__":
    main()
