#!/usr/bin/env python3
"""
2026-12-25_stellula_diagram.py

Writes images/Stellula_system_diagram.svg: architecture diagram of the
Stellula System (Stellula System/*.md), standard library only, in the same
style as 2026-12-25_orpheus_eurydice_diagram.py.

Top panel: Tito, Harth and Virans on a linear 0-0.044 AU scale, with the
~0.0325 AU frost line, the ~0.041 AU circumstellar stability screen, and
Harth marked as the habitable-zone centre (the pages give no HZ edges).
Bottom panel: the whole system on a linear 0-0.11 AU scale, adding Gigafusc
at 0.1000 AU. Inset: Stellula and Gigafusc drawn to true relative radius.

Planet and dwarf dots are proportional to radius, not to the distance scale
or the star. Orbits are circular and coplanar as adopted. All numbers come
from the system, star and body pages.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Stellula_system_diagram.svg"))

BODIES = [
    ("Tito", 0.009184, "1.1366 d", 1.719, 2.8, 10.2, "#4a9fd4", "water-rich super-Earth"),
    ("Harth", 0.012034, "1.7048 d", 1.0013, 1.0, 1.0, "#3d9a6a", "habitable, tidally locked"),
    ("Virans", 0.0330, "7.7414 d", 0.1331, 3.84, 13.0, "#6fbf4a", "methane mini-Neptune"),
    ("Gigafusc", 0.1000, "37.80 d", 0.0145, 12.34, 4450, "#5a4030", "14 M♃ brown dwarf, ~700 K"),
]
FROST = 0.0325
STAB = 0.041
STAR_R_RE = 0.1000 * 109.076
GIGA_R_RE = 12.34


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


ARC_H = 155.0


def _ends(cx, cy, r):
    s = min(ARC_H / max(r, 1e-6), 1.0)
    c = math.sqrt(max(0.0, 1.0 - s * s))
    return cx + r * c, cy - r * s, cy + r * s


def arc(cx, cy, r):
    x, ya, yb = _ends(cx, cy, r)
    return f'M {x:.1f} {ya:.1f} A {r:.1f} {r:.1f} 0 0 1 {x:.1f} {yb:.1f}'


def main():
    W, H = 1400, 1280
    s = []
    a = s.append
    a('<?xml version="1.0" encoding="UTF-8" standalone="no"?>')
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">')
    a('<title>Stellula System: architecture</title>')
    a('<desc>M9.5 dwarf Stellula with Tito (0.009184 AU), Harth (0.012034 AU, habitable-zone centre), '
      'Virans (0.0330 AU) and the brown dwarf Gigafusc (0.1000 AU). Frost line ~0.0325 AU and '
      'circumstellar stability screen ~0.041 AU. Inner panel linear 0-0.044 AU; whole system linear '
      '0-0.11 AU. Planet sizes proportional to radius, not to distance scale. Orbits circular.</desc>')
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

    a('<text class="t title" x="40" y="58">Stellula System</text>')
    a('<text class="t sub" x="40" y="88">M9.5 dwarf · 0.0800 M☉ · 0.1000 R☉ · ~2,000 K · ~0.000145 L☉ · ~2 Gyr · '
      'three planets and a brown dwarf</text>')

    star_col = blackbody_hex(2000)

    # ----- inner system -----
    a('<text class="t node" x="40" y="136">Inner system</text>')
    a('<text class="t sub" x="190" y="136">linear scale, AU from Stellula</text>')
    cx, cy = 90, 400
    au_px = 28000.0

    a(f'<path d="{arc(cx, cy, FROST * au_px)}" fill="none" stroke="#7fb8ff" stroke-width="2" '
      f'stroke-dasharray="8 6"/>')
    a(f'<path d="{arc(cx, cy, STAB * au_px)}" fill="none" stroke="#ff8a6a" stroke-width="2" '
      f'stroke-dasharray="4 5"/>')
    xf = _ends(cx, cy, FROST * au_px)[0]
    xs = _ends(cx, cy, STAB * au_px)[0]
    a(f'<text class="t small" x="{xf:.1f}" y="{cy - ARC_H - 36:.1f}" text-anchor="middle" '
      f'style="fill:#9cc8ff">frost line ≈{FROST} AU</text>')
    a(f'<text class="t small" x="{xs:.1f}" y="{cy - ARC_H - 14:.1f}" text-anchor="middle" '
      f'style="fill:#ffb199">stability ≈{STAB} AU</text>')

    hx = cx + 0.012034 * au_px
    a(f'<circle cx="{hx:.1f}" cy="{cy}" r="16" fill="none" stroke="#7fd6a0" stroke-width="1.5" '
      f'stroke-dasharray="3 3"/>')

    a(f'<circle cx="{cx}" cy="{cy}" r="22" fill="{star_col}"/>')
    a(f'<text class="t node" x="{cx}" y="{cy + 52}" text-anchor="middle">Stellula</text>')
    for k, line in enumerate(["M9.5 V", "0.0800 M☉", "0.1000 R☉"]):
        a(f'<text class="t small" x="{cx}" y="{cy + 74 + 20 * k}" text-anchor="middle">{line}</text>')

    r_scale = 4.0

    # Tito labels above
    tito = BODIES[0]
    r = tito[1] * au_px
    a(f'<path class="orbit" d="{arc(cx, cy, r)}"/>')
    px = cx + r
    a(f'<circle cx="{px:.1f}" cy="{cy}" r="{tito[4] * r_scale:.1f}" fill="{tito[6]}"/>')
    a(f'<text class="t node" x="{px:.1f}" y="{cy - 28}" text-anchor="middle">{tito[0]}</text>')
    for j, line in enumerate([f"{tito[1]} AU · {tito[2]}", f"{tito[3]:g} F⊕",
                              f"{tito[5]:g} M⊕ · {tito[4]:g} R⊕", tito[7]]):
        a(f'<text class="t small" x="{px:.1f}" y="{cy - 50 - 18 * j}" text-anchor="middle">{line}</text>')

    # Harth labels below, offset right so they clear Tito
    harth = BODIES[1]
    r = harth[1] * au_px
    a(f'<path class="orbit" d="{arc(cx, cy, r)}"/>')
    px = cx + r
    a(f'<circle cx="{px:.1f}" cy="{cy}" r="{max(harth[4] * r_scale, 5):.1f}" fill="{harth[6]}"/>')
    lx = px + 70
    a(f'<line x1="{px + 8:.1f}" y1="{cy + 8}" x2="{lx - 8:.1f}" y2="{cy + 36}" stroke="#555" stroke-width="1"/>')
    a(f'<text class="t node" x="{lx:.1f}" y="{cy + 52}" text-anchor="middle">{harth[0]}</text>')
    for j, line in enumerate([f"{harth[1]} AU · {harth[2]} · HZ centre", f"{harth[3]:g} F⊕",
                              f"{harth[5]:g} M⊕ · {harth[4]:g} R⊕", harth[7]]):
        a(f'<text class="t small" x="{lx:.1f}" y="{cy + 74 + 18 * j}" text-anchor="middle">{line}</text>')

    # Virans labels below
    vir = BODIES[2]
    r = vir[1] * au_px
    a(f'<path class="orbit" d="{arc(cx, cy, r)}"/>')
    px = cx + r
    a(f'<circle cx="{px:.1f}" cy="{cy}" r="{vir[4] * r_scale:.1f}" fill="{vir[6]}"/>')
    a(f'<text class="t node" x="{px:.1f}" y="{cy + 52}" text-anchor="middle">{vir[0]}</text>')
    for j, line in enumerate([f"{vir[1]} AU · {vir[2]}", f"{vir[3]:g} F⊕",
                              f"{vir[5]:g} M⊕ · {vir[4]:g} R⊕", vir[7]]):
        a(f'<text class="t small" x="{px:.1f}" y="{cy + 74 + 18 * j}" text-anchor="middle">{line}</text>')

    ya = cy + 175
    x_end = cx + 0.044 * au_px
    a(f'<line x1="{cx}" y1="{ya}" x2="{x_end:.1f}" y2="{ya}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 12):
        au = t * 0.004
        x = cx + au * au_px
        big = t % 2 == 0
        a(f'<line x1="{x:.1f}" y1="{ya}" x2="{x:.1f}" y2="{ya + (9 if big else 5)}" stroke="#888" stroke-width="1.5"/>')
        if big:
            a(f'<text class="t axis" x="{x:.1f}" y="{ya + 27}" text-anchor="middle">{au:.3f}</text>')

    # ----- whole system -----
    y0 = 700
    a(f'<text class="t node" x="40" y="{y0}">Whole system</text>')
    a(f'<text class="t sub" x="200" y="{y0}">linear scale, AU from Stellula</text>')
    cx2, cy2 = 90, y0 + 170
    au2 = 11800.0

    a(f'<rect x="{cx2}" y="{cy2 - 22}" width="{0.041 * au2:.1f}" height="44" fill="#26314a" fill-opacity="0.7"/>')
    a(f'<line x1="{cx2 + FROST * au2:.1f}" y1="{cy2 - 28}" x2="{cx2 + FROST * au2:.1f}" y2="{cy2 + 28}" '
      f'stroke="#7fb8ff" stroke-width="2" stroke-dasharray="6 5"/>')
    a(f'<line x1="{cx2 + STAB * au2:.1f}" y1="{cy2 - 28}" x2="{cx2 + STAB * au2:.1f}" y2="{cy2 + 28}" '
      f'stroke="#ff8a6a" stroke-width="2" stroke-dasharray="4 5"/>')
    a(f'<text class="t small" x="{cx2 + 0.0205 * au2:.1f}" y="{cy2 - 78}" text-anchor="middle" '
      f'style="fill:#9aa">planets inside ≈0.041 AU</text>')

    a(f'<circle cx="{cx2}" cy="{cy2}" r="14" fill="{star_col}"/>')
    a(f'<text class="t small" x="{cx2}" y="{cy2 + 52}" text-anchor="middle">Stellula</text>')

    # Tito+Harth as a cluster label
    mid = cx2 + 0.5 * (0.009184 + 0.012034) * au2
    a(f'<circle cx="{cx2 + 0.009184 * au2:.1f}" cy="{cy2}" r="5" fill="#4a9fd4"/>')
    a(f'<circle cx="{cx2 + 0.012034 * au2:.1f}" cy="{cy2}" r="5" fill="#3d9a6a"/>')
    a(f'<text class="t small" x="{mid:.1f}" y="{cy2 - 36}" text-anchor="middle">Tito · Harth</text>')
    a(f'<text class="t axis" x="{mid:.1f}" y="{cy2 + 52}" text-anchor="middle">0.009–0.012 AU</text>')

    px = cx2 + 0.0330 * au2
    a(f'<circle cx="{px:.1f}" cy="{cy2}" r="6" fill="#6fbf4a"/>')
    a(f'<text class="t small" x="{px:.1f}" y="{cy2 - 36}" text-anchor="middle">Virans</text>')
    a(f'<text class="t axis" x="{px:.1f}" y="{cy2 + 52}" text-anchor="middle">0.033 AU</text>')

    px = cx2 + 0.1000 * au2
    a(f'<circle cx="{px:.1f}" cy="{cy2}" r="9" fill="#5a4030" stroke="#8a7060"/>')
    a(f'<text class="t small" x="{px:.1f}" y="{cy2 - 36}" text-anchor="middle">Gigafusc</text>')
    a(f'<text class="t axis" x="{px:.1f}" y="{cy2 + 52}" text-anchor="middle">0.100 AU</text>')

    ya2 = cy2 + 78
    x_end2 = cx2 + 0.11 * au2
    a(f'<line x1="{cx2}" y1="{ya2}" x2="{x_end2:.1f}" y2="{ya2}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 12):
        au = t * 0.01
        x = cx2 + au * au2
        a(f'<line x1="{x:.1f}" y1="{ya2}" x2="{x:.1f}" y2="{ya2 + 9}" stroke="#888" stroke-width="1.5"/>')
        a(f'<text class="t axis" x="{x:.1f}" y="{ya2 + 27}" text-anchor="middle">{au:.2f}</text>')

    # size inset
    ix, iy = 40, 1120
    a(f'<text class="t node" x="{ix}" y="{iy - 50}">Relative size</text>')
    a(f'<text class="t small" x="{ix + 160}" y="{iy - 50}">to true radius scale; Gigafusc is slightly larger than Stellula</text>')
    star_px = 26.0
    giga_px = star_px * (GIGA_R_RE / STAR_R_RE)
    a(f'<circle cx="{ix + 60}" cy="{iy + 8}" r="{star_px:.1f}" fill="{star_col}"/>')
    a(f'<text class="t small" x="{ix + 60}" y="{iy + 52}" text-anchor="middle">Stellula · 0.100 R☉</text>')
    a(f'<circle cx="{ix + 240}" cy="{iy + 8}" r="{giga_px:.1f}" fill="#5a4030" stroke="#8a7060" stroke-width="1"/>')
    a(f'<text class="t small" x="{ix + 240}" y="{iy + 52}" text-anchor="middle">Gigafusc · 1.1 R♃</text>')

    a(f'<text class="t sub" x="40" y="{H - 52}">Planet and dwarf dots are proportional to radius, not to the '
      f'distance scale or the star. Orbits circular and coplanar as adopted.</text>')
    a(f'<text class="t sub" x="40" y="{H - 28}">The pages give no habitable-zone edges; Harth is the stated '
      f'centre (~1 F⊕). Tito and Harth sit near a 3:2 mean-motion ratio.</text>')

    a('</svg>')
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
