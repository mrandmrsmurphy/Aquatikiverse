#!/usr/bin/env python3
"""
2026-12-25_orpheus_eurydice_diagram.py

Writes images/Orpheus_and_Eurydice_system_diagram.svg: architecture diagram of
the Orpheus and Eurydice System (Orpheus and Eurydice System/*.md), standard
library only, in the same style as 2026-12-25_trigemina_diagram.py.

Top panel: inner system around Orpheus on a linear 0-1.9 AU scale, orbit arcs
for Alchemis, Laputa and Dysmorph, the 0.62-1.07 AU habitable zone and the
~1.7 AU frost line.
Bottom panel: whole system on a log 0.1-100 AU axis, including Eurydice's
estimated 20-40 AU separation.

Planet dot sizes are proportional to planetary radius (not to the same scale
as the star or distances). Eccentricities (<= 0.05) are omitted. All numbers
come from the system, star and planet pages; periods are rounded from Kepler's
law for 0.79 M☉ (104 d, 205 d, ~832 d).
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Orpheus_and_Eurydice_system_diagram.svg"))

PLANETS = [
    # name, a (AU), period label, flux (F⊕), radius (R⊕), mass (M⊕), colour, note
    ("Alchemis", 0.40, "104 d", 2.5, 1.30, 3.5, "#d2b46e", "catalytic PGM world"),
    ("Laputa", 0.63, "205 d", 1.01, 1.30, 1.8, "#5fb0d0", "magnetic, colonized"),
    ("Dysmorph", 1.60, "~2.3 yr", 0.15, 0.95, 1.4, "#9b8ec8", "radiogenic, dense"),
]
HZ = (0.62, 1.07)
FROST = 1.7
EURYDICE = (20.0, 40.0)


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


ARC_H = 150.0  # every arc spans the same vertical half-height in pixels


def _ends(cx, cy, r):
    s = min(ARC_H / r, 1.0)
    c = math.sqrt(1.0 - s * s)
    return cx + r * c, cy - r * s, cy + r * s


def annulus(cx, cy, r0, r1):
    x1, y1a, y1b = _ends(cx, cy, r1)
    x0, y0a, y0b = _ends(cx, cy, r0)
    return (f'M {x1:.1f} {y1a:.1f} A {r1:.1f} {r1:.1f} 0 0 1 {x1:.1f} {y1b:.1f} '
            f'L {x0:.1f} {y0b:.1f} A {r0:.1f} {r0:.1f} 0 0 0 {x0:.1f} {y0a:.1f} Z')


def arc(cx, cy, r):
    x, ya, yb = _ends(cx, cy, r)
    return f'M {x:.1f} {ya:.1f} A {r:.1f} {r:.1f} 0 0 1 {x:.1f} {yb:.1f}'


def main():
    W, H = 1400, 980
    s = []
    a = s.append
    a('<?xml version="1.0" encoding="UTF-8" standalone="no"?>')
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">')
    a('<title>Orpheus and Eurydice System: architecture</title>')
    a('<desc>K0 V star Orpheus with planets Alchemis (0.40 AU), Laputa (0.63 AU) and Dysmorph (1.6 AU), '
      'habitable zone 0.62-1.07 AU and frost line ~1.7 AU on a linear scale; whole system on a log scale '
      'including the neutron star Eurydice at an estimated 20-40 AU. Planet sizes not to distance scale; '
      'eccentricities omitted.</desc>')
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

    a('<text class="t title" x="40" y="58">Orpheus and Eurydice System</text>')
    a('<text class="t sub" x="40" y="88">K0 V star + neutron star · 2.79 M☉ · three planets around Orpheus</text>')

    # ----- inner system -----
    a('<text class="t node" x="40" y="140">Inner system</text>')
    a('<text class="t sub" x="190" y="140">linear scale, AU from Orpheus</text>')
    cx, cy = 110, 360
    au_px = 640.0

    # habitable zone
    a(f'<path d="{annulus(cx, cy, HZ[0] * au_px, HZ[1] * au_px)}" fill="#2f9e5a" fill-opacity="0.35"/>')
    hz_mid = (HZ[0] + HZ[1]) / 2 * au_px
    a(f'<text class="t small" x="{cx + hz_mid:.1f}" y="{cy - ARC_H - 12:.1f}" '
      f'text-anchor="middle" style="fill:#7fd6a0">habitable zone {HZ[0]}–{HZ[1]} AU</text>')

    # frost line
    a(f'<path d="{arc(cx, cy, FROST * au_px)}" fill="none" stroke="#7fb8ff" stroke-width="2" '
      f'stroke-dasharray="8 6"/>')
    xf = _ends(cx, cy, FROST * au_px)[0]
    a(f'<text class="t small" x="{xf:.1f}" y="{cy - ARC_H - 12:.1f}" text-anchor="middle" '
      f'style="fill:#9cc8ff">frost line ≈{FROST} AU</text>')

    # star
    star_col = blackbody_hex(5250)
    a(f'<circle cx="{cx}" cy="{cy}" r="26" fill="{star_col}"/>')
    a(f'<text class="t node" x="{cx}" y="{cy + 58}" text-anchor="middle">Orpheus</text>')
    for k, line in enumerate(["K0 V", "0.79 M☉ · 0.40 L☉", "5,250 K · 0.765 R☉"]):
        a(f'<text class="t small" x="{cx}" y="{cy + 80 + 20 * k}" text-anchor="middle">{line}</text>')

    # planets
    r_scale = 9.0
    for k, (name, au, per, flux, rad, mass, col, note) in enumerate(PLANETS):
        r = au * au_px
        a(f'<path class="orbit" d="{arc(cx, cy, r)}"/>')
        px = cx + r
        a(f'<circle cx="{px:.1f}" cy="{cy}" r="{rad * r_scale:.1f}" fill="{col}"/>')
        ty = cy + 40
        a(f'<text class="t node" x="{px:.1f}" y="{ty}" text-anchor="middle">{name}</text>')
        lines = [f"{au} AU · {per}", f"{flux:g} F⊕", f"{mass:g} M⊕ · {rad:.2f} R⊕", note]
        for j, line in enumerate(lines):
            a(f'<text class="t small" x="{px:.1f}" y="{ty + 22 + 20 * j}" text-anchor="middle">{line}</text>')

    # inner axis
    ya = cy + 175
    x_end = cx + 1.9 * au_px
    a(f'<line x1="{cx}" y1="{ya}" x2="{x_end:.1f}" y2="{ya}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 20, 1):
        au = t * 0.1
        big = t % 5 == 0
        x = cx + au * au_px
        a(f'<line x1="{x:.1f}" y1="{ya}" x2="{x:.1f}" y2="{ya + (9 if big else 5)}" stroke="#888" stroke-width="1.5"/>')
        if big:
            a(f'<text class="t axis" x="{x:.1f}" y="{ya + 27}" text-anchor="middle">{au:g}</text>')

    # ----- whole system, log scale -----
    y0 = 650
    a(f'<text class="t node" x="40" y="{y0}">Whole system</text>')
    a(f'<text class="t sub" x="200" y="{y0}">logarithmic scale, AU from Orpheus</text>')
    lx0, lx1 = 120, 1340
    lo, hi = math.log10(0.1), math.log10(100.0)

    def LX(au):
        return lx0 + (math.log10(au) - lo) / (hi - lo) * (lx1 - lx0)

    yb = y0 + 95
    a(f'<rect x="{LX(HZ[0]):.1f}" y="{yb - 18}" width="{LX(HZ[1]) - LX(HZ[0]):.1f}" height="36" '
      f'fill="#2f9e5a" fill-opacity="0.45"/>')
    a(f'<line x1="{LX(FROST):.1f}" y1="{yb - 26}" x2="{LX(FROST):.1f}" y2="{yb + 26}" stroke="#7fb8ff" '
      f'stroke-width="2" stroke-dasharray="6 5"/>')
    a(f'<rect x="{LX(EURYDICE[0]):.1f}" y="{yb - 18}" width="{LX(EURYDICE[1]) - LX(EURYDICE[0]):.1f}" '
      f'height="36" fill="#6a5acd" fill-opacity="0.35" stroke="#a99cff" stroke-dasharray="5 4"/>')
    a(f'<line x1="{lx0}" y1="{yb}" x2="{lx1}" y2="{yb}" stroke="#555" stroke-width="1"/>')
    for name, au, per, flux, rad, mass, col, note in PLANETS:
        a(f'<circle cx="{LX(au):.1f}" cy="{yb}" r="7" fill="{col}"/>')
        a(f'<text class="t small" x="{LX(au):.1f}" y="{yb - 28}" text-anchor="middle">{name}</text>')
    xe = LX(math.sqrt(EURYDICE[0] * EURYDICE[1]))
    a(f'<circle cx="{xe:.1f}" cy="{yb}" r="5" fill="#cfe3ff" stroke="#fff" stroke-width="1"/>')
    a(f'<text class="t node" x="{xe:.1f}" y="{yb - 30}" text-anchor="middle">Eurydice</text>')
    for k, line in enumerate(["neutron star · 2.0 M☉ · 11 km",
                              "estimated separation ~20–40 AU",
                              "no detected pulsations · ~10⁸ G"]):
        a(f'<text class="t small" x="{xe:.1f}" y="{yb + 40 + 20 * k}" text-anchor="middle">{line}</text>')
    a(f'<text class="t small" x="{LX(FROST):.1f}" y="{yb + 44}" text-anchor="middle" style="fill:#9cc8ff">'
      f'frost line</text>')
    a(f'<text class="t small" x="{LX(0.81):.1f}" y="{yb + 44}" text-anchor="middle" style="fill:#7fd6a0">HZ</text>')

    ya2 = yb + 115
    a(f'<line x1="{lx0}" y1="{ya2}" x2="{lx1}" y2="{ya2}" stroke="#888" stroke-width="1.5"/>')
    for au in (0.1, 0.3, 1, 3, 10, 30, 100):
        a(f'<line x1="{LX(au):.1f}" y1="{ya2}" x2="{LX(au):.1f}" y2="{ya2 + 9}" stroke="#888" stroke-width="1.5"/>')
        a(f'<text class="t axis" x="{LX(au):.1f}" y="{ya2 + 27}" text-anchor="middle">{au:g}</text>')

    a(f'<text class="t sub" x="40" y="{H - 28}">Planet sizes proportional to radius, not to the distance scale; '
      f'eccentricities (≤ 0.05) omitted. Eurydice\'s orbit (periastron, apastron) is not specified.</text>')

    a('</svg>')
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
