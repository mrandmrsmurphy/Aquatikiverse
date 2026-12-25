#!/usr/bin/env python3
"""
2026-12-25_methuselan_diagram.py

Writes images/Methuselan_system_diagram.svg: architecture diagram of the
Methuselan System (Methuselan System/*.md), standard library only, in the
same style as 2026-12-25_stellula_diagram.py.

Top panel: Methuselah and Melchior on a linear 0-0.42 AU scale, with the
current Blue Dwarf conservative habitable zone (~0.13-0.19 AU), the
optimistic extended HZ (~0.25-0.30 AU), and the BD frost line (~0.38 AU).
Middle panel: Melchior's moon system on a linear scale in Melchior radii,
with Clavelin (~7.6), Magnum (~12.0), Jéréboam (~19.0) and the Hill radius
(~4.9 million km ≈ 68.5 R_Melchior). Periods 2.5 / 5.0 / 10.0 d, near 1:2:4.
Bottom inset: frost-line and conservative-HZ evolution across the RD, GU
and BD epochs, as stated on Methuselah.md.

Planet and moon dots are proportional to radius, not to the distance scale
or the star. Orbits are treated as circular. All numbers come from the
system, star, planet and moon pages.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Methuselan_system_diagram.svg"))

HZ_BD = (0.13, 0.19)
HZ_OPT = (0.25, 0.30)
FROST_BD = 0.38
MELCHIOR_AU = 0.25
HILL_RM = 4.91e6 / 71500.0  # ~68.7

MOONS = [
    # name, a (R_Melchior), a_km_label, period, radius (R⊕), colour, note
    ("Clavelin", 7.6, "~0.54 million km", "~2.5 d", 0.41, "#c4b08a", "rock–ice"),
    ("Magnum", 12.0, "~0.86 million km", "~5.0 d", 1.45, "#3d9a6a", "habitable ocean moon"),
    ("Jéréboam", 19.0, "~1.36 million km", "~10.0 d", 0.52, "#8eb4c8", "ice-dominated"),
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


ARC_H = 145.0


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


def main():
    W, H = 1400, 1400
    s = []
    a = s.append
    a('<?xml version="1.0" encoding="UTF-8" standalone="no"?>')
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">')
    a('<title>Methuselan System: architecture</title>')
    a('<desc>Blue-dwarf Methuselah with Melchior at 0.25 AU, current conservative HZ ~0.13-0.19 AU, '
      'optimistic HZ ~0.25-0.30 AU and frost line ~0.38 AU. Moon panel: Clavelin, Magnum and Jéréboam '
      'in a near 1:2:4 resonance inside Melchior\'s Hill sphere. Epoch inset shows HZ and frost-line '
      'migration. Sizes proportional to radius, not to distance scale.</desc>')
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

    a('<text class="t title" x="40" y="58">Methuselan System</text>')
    a('<text class="t sub" x="40" y="88">Methuselah · 0.15 M☉ · 0.30 R☉ · ~4,000 K · ~0.02 L☉ · ~3 Tyr · '
      'one gas giant and its moons</text>')

    star_col = blackbody_hex(4000)

    # ----- stellar orbit -----
    a('<text class="t node" x="40" y="136">Around Methuselah</text>')
    a('<text class="t sub" x="230" y="136">linear scale, AU · current Blue Dwarf epoch</text>')
    cx, cy = 90, 360
    au_px = 3000.0  # 0.42 AU = 1260 px

    a(f'<path d="{annulus(cx, cy, HZ_BD[0] * au_px, HZ_BD[1] * au_px)}" fill="#2f9e5a" fill-opacity="0.40"/>')
    a(f'<path d="{annulus(cx, cy, HZ_OPT[0] * au_px, HZ_OPT[1] * au_px)}" fill="#2f9e5a" fill-opacity="0.18"/>')
    hz_mid = 0.5 * (HZ_BD[0] + HZ_BD[1]) * au_px
    a(f'<text class="t small" x="{cx + hz_mid:.1f}" y="{cy - ARC_H - 28:.1f}" text-anchor="middle" '
      f'style="fill:#7fd6a0">conservative HZ ~0.13–0.19 AU</text>')
    opt_mid = 0.5 * (HZ_OPT[0] + HZ_OPT[1]) * au_px
    a(f'<text class="t small" x="{cx + opt_mid:.1f}" y="{cy + ARC_H + 28:.1f}" text-anchor="middle" '
      f'style="fill:#9ad4b0">optimistic HZ ~0.25–0.30 AU</text>')

    a(f'<path d="{arc(cx, cy, FROST_BD * au_px)}" fill="none" stroke="#7fb8ff" stroke-width="2" '
      f'stroke-dasharray="8 6"/>')
    xf = _ends(cx, cy, FROST_BD * au_px)[0]
    a(f'<text class="t small" x="{xf:.1f}" y="{cy - ARC_H - 8:.1f}" text-anchor="middle" '
      f'style="fill:#9cc8ff">frost line ≈{FROST_BD} AU</text>')

    a(f'<circle cx="{cx}" cy="{cy}" r="22" fill="{star_col}"/>')
    a(f'<text class="t node" x="{cx}" y="{cy + 52}" text-anchor="middle">Methuselah</text>')
    for k, line in enumerate(["K7 V-like", "0.15 M☉ · 0.02 L☉", "0.30 R☉ · ~4,000 K"]):
        a(f'<text class="t small" x="{cx}" y="{cy + 74 + 20 * k}" text-anchor="middle">{line}</text>')

    r = MELCHIOR_AU * au_px
    a(f'<path class="orbit" d="{arc(cx, cy, r)}"/>')
    px = cx + r
    a(f'<circle cx="{px:.1f}" cy="{cy}" r="16" fill="#6a8ec8"/>')
    a(f'<text class="t node" x="{px:.1f}" y="{cy - 36}" text-anchor="middle">Melchior</text>')
    for j, line in enumerate(["0.25 AU · ~118 d", "0.32 F⊕", "~1.07 M♃ · ~1.02 R♃"]):
        a(f'<text class="t small" x="{px:.1f}" y="{cy - 56 - 18 * j}" text-anchor="middle">{line}</text>')

    ya = cy + 210
    x_end = cx + 0.42 * au_px
    a(f'<line x1="{cx}" y1="{ya}" x2="{x_end:.1f}" y2="{ya}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 8):
        au = t * 0.06
        x = cx + au * au_px
        a(f'<line x1="{x:.1f}" y1="{ya}" x2="{x:.1f}" y2="{ya + 9}" stroke="#888" stroke-width="1.5"/>')
        a(f'<text class="t axis" x="{x:.1f}" y="{ya + 27}" text-anchor="middle">{au:.2f}</text>')

    # ----- moons -----
    y0 = 700
    a(f'<text class="t node" x="40" y="{y0}">Around Melchior</text>')
    a(f'<text class="t sub" x="210" y="{y0}">linear scale, Melchior radii (R_Melchior ≈ 71,500 km) · '
      f'Hill radius ~68.7 R_M (~4.9 million km), off this axis</text>')
    cx2, cy2 = 90, y0 + 200
    rm_px = 48.0  # 24 R_M ≈ 1152 px

    a(f'<circle cx="{cx2}" cy="{cy2}" r="20" fill="#6a8ec8"/>')
    a(f'<text class="t node" x="{cx2}" y="{cy2 + 50}" text-anchor="middle">Melchior</text>')

    r_scale = 6.0
    label_above = {"Clavelin": True, "Magnum": False, "Jéréboam": True}
    for name, arm, km, per, rad, col, note in MOONS:
        rr = arm * rm_px
        a(f'<path class="orbit" d="{arc(cx2, cy2, rr)}"/>')
        px = cx2 + rr
        a(f'<circle cx="{px:.1f}" cy="{cy2}" r="{max(rad * r_scale, 4):.1f}" fill="{col}"/>')
        if label_above[name]:
            a(f'<text class="t node" x="{px:.1f}" y="{cy2 - 28}" text-anchor="middle">{name}</text>')
            for j, line in enumerate([f"{arm:g} R_M · {per}", km, f"{rad:g} R⊕ · {note}"]):
                a(f'<text class="t small" x="{px:.1f}" y="{cy2 - 48 - 18 * j}" text-anchor="middle">{line}</text>')
        else:
            a(f'<text class="t node" x="{px:.1f}" y="{cy2 + 36}" text-anchor="middle">{name}</text>')
            for j, line in enumerate([f"{arm:g} R_M · {per}", km, f"{rad:g} R⊕ · {note}"]):
                a(f'<text class="t small" x="{px:.1f}" y="{cy2 + 58 + 18 * j}" text-anchor="middle">{line}</text>')

    a(f'<text class="t small" x="{cx2 + 21.5 * rm_px:.1f}" y="{cy2 + 8}" text-anchor="middle" '
      f'style="fill:#9aa">near 1 : 2 : 4</text>')

    ya2 = cy2 + 145
    x_end2 = cx2 + 24 * rm_px
    a(f'<line x1="{cx2}" y1="{ya2}" x2="{x_end2:.1f}" y2="{ya2}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 7):
        rm = t * 4
        x = cx2 + rm * rm_px
        a(f'<line x1="{x:.1f}" y1="{ya2}" x2="{x:.1f}" y2="{ya2 + 9}" stroke="#888" stroke-width="1.5"/>')
        a(f'<text class="t axis" x="{x:.1f}" y="{ya2 + 27}" text-anchor="middle">{rm}</text>')

    # ----- epoch inset -----
    yb = 1145
    a(f'<text class="t node" x="40" y="{yb}">HZ and frost line by epoch</text>')
    a(f'<text class="t sub" x="290" y="{yb}">as stated on Methuselah.md · AU</text>')
    x0, x1 = 160, 900
    au_max = 0.42
    pxu = (x1 - x0) / au_max

    def X(au):
        return x0 + au * pxu

    epochs = [
        ("RD  0–1 Tyr", 0.05, 0.08, 0.15),
        ("GU  1–2.5 Tyr", 0.10, 0.14, 0.27),
        ("BD  now", 0.13, 0.19, 0.38),
    ]
    for k, (name, hz0, hz1, frost) in enumerate(epochs):
        yc = yb + 40 + k * 36
        a(f'<text class="t small" x="{x0 - 16}" y="{yc + 5}" text-anchor="end">{name}</text>')
        a(f'<rect x="{X(hz0):.1f}" y="{yc - 10}" width="{X(hz1) - X(hz0):.1f}" height="20" '
          f'fill="#2f9e5a" fill-opacity="0.8"/>')
        a(f'<line x1="{X(frost):.1f}" y1="{yc - 12}" x2="{X(frost):.1f}" y2="{yc + 12}" '
          f'stroke="#7fb8ff" stroke-width="2"/>')
        a(f'<circle cx="{X(MELCHIOR_AU):.1f}" cy="{yc}" r="4" fill="#6a8ec8"/>')

    a(f'<line x1="{x0}" y1="{yb + 140}" x2="{x1}" y2="{yb + 140}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 8):
        au = t * 0.06
        a(f'<line x1="{X(au):.1f}" y1="{yb + 140}" x2="{X(au):.1f}" y2="{yb + 148}" stroke="#888"/>')
        a(f'<text class="t axis" x="{X(au):.1f}" y="{yb + 166}" text-anchor="middle">{au:.2f}</text>')

    a(f'<rect x="960" y="{yb + 28}" width="18" height="14" fill="#2f9e5a"/>')
    a(f'<text class="t small" x="988" y="{yb + 40}">conservative HZ</text>')
    a(f'<line x1="969" y1="{yb + 52}" x2="969" y2="{yb + 70}" stroke="#7fb8ff" stroke-width="2"/>')
    a(f'<text class="t small" x="988" y="{yb + 66}">frost line</text>')
    a(f'<circle cx="969" cy="{yb + 90}" r="4" fill="#6a8ec8"/>')
    a(f'<text class="t small" x="988" y="{yb + 95}">Melchior at 0.25 AU</text>')

    a(f'<text class="t sub" x="40" y="{H - 52}">Dots proportional to radius, not to the distance scale. '
      f'Magnum\'s habitability is greenhouse-enabled; at 0.25 AU it sits outside the conservative HZ.</text>')
    a(f'<text class="t sub" x="40" y="{H - 28}">Piccolo, Magnum\'s young subsatellite, is omitted. '
      f'Melchior\'s Hill radius is ~0.033 AU, well outside the moon orbits shown.</text>')

    a('</svg>')
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")
    print("star colour", star_col, "Hill R_M", round(HILL_RM, 2))


if __name__ == "__main__":
    main()
