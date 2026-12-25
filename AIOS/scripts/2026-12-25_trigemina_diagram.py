#!/usr/bin/env python3
"""
2026-12-25_trigemina_diagram.py

Writes images/Trigemina_system_diagram.svg: an architecture diagram of the
Trigemina sextuple (Trigeminal System/Trigemina.md), standard library only.

Top: hierarchy ("mobile") diagram, ((A1+A2) + (C1+C2)) + (B1+B2), with the
orbit of each level. Separations are not to scale; star disks are drawn to
relative radius scale and coloured from each star's blackbody Teff
(CIE 1931 fit, no white balance).

Bottom: circumbinary zones for each binary on a linear 0-3 AU axis:
P-type inner limit, conservative habitable zone and S-type outer limit.

All numbers are copied from the Trigemina page tables.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Trigemina_system_diagram.svg"))

STARS = {
    # name: (spectral type, mass, Teff, L, R)
    "A1": ("F5 V", 1.21, 6350, 2.52, 1.35),
    "A2": ("K7 V", 0.59, 4000, 0.07, 0.58),
    "B1": ("F3 V", 1.31, 6600, 3.62, 1.45),
    "B2": ("K5 V", 0.65, 4500, 0.12, 0.60),
    "C1": ("F4 V", 1.19, 6400, 2.31, 1.32),
    "C2": ("K7 V", 0.58, 3900, 0.07, 0.56),
}

ZONES = [
    # binary, P-type limit, HZ inner, HZ centre, HZ outer, S-type limit
    ("A", 0.146, 1.53, 1.61, 2.21, 2.14),
    ("B", 0.175, 1.84, 1.93, 2.66, 31.9),
    ("C", 0.157, 1.47, 1.54, 2.12, 2.11),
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


def main():
    W, H = 1400, 1100
    s = []
    a = s.append
    a('<?xml version="1.0" encoding="UTF-8" standalone="no"?>')
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">')
    a('<title>Trigemina: hierarchical sextuple star system</title>')
    a('<desc>Hierarchy of three close F+K binaries, ((A1+A2)+(C1+C2))+(B1+B2), with orbit parameters, '
      'star disks to relative radius scale, and each binary\'s circumbinary habitable and stable zones '
      'on a linear 0-3 AU axis. Orbital separations in the hierarchy are not to scale.</desc>')
    a('<style>'
      '.t{font-family:Helvetica,Arial,sans-serif;fill:#fff}'
      '.title{font-size:34px;font-weight:bold}'
      '.sub{font-size:18px;fill:#bbb}'
      '.orb{font-size:17px;fill:#ddd}'
      '.node{font-size:20px;font-weight:bold}'
      '.name{font-size:20px;font-weight:bold}'
      '.small{font-size:15px;fill:#ccc}'
      '.axis{font-size:15px;fill:#aaa}'
      '.line{stroke:#888;stroke-width:2;fill:none}'
      '</style>')
    a(f'<rect width="{W}" height="{H}" fill="black"/>')

    a('<text class="t title" x="40" y="58">Trigemina</text>')
    a('<text class="t sub" x="40" y="88">Hierarchical sextuple: three close F+K binaries · 5.53 M☉ · 8.71 L☉ · '
      '~2–3 Gyr · 200 pc</text>')

    # ----- hierarchy -----
    y_top, y_ac, y_bin, y_star = 150, 255, 360, 445
    x_ac, x_b = 420, 1130
    x_a, x_c = 230, 610
    pair_dx = 62
    pos = {"A1": x_a - pair_dx, "A2": x_a + pair_dx,
           "C1": x_c - pair_dx, "C2": x_c + pair_dx,
           "B1": x_b - pair_dx, "B2": x_b + pair_dx}

    # top bar: (A+C) - B
    a(f'<line class="line" x1="{(x_ac + x_b) / 2}" y1="{y_top - 30}" x2="{(x_ac + x_b) / 2}" y2="{y_top}"/>')
    a(f'<line class="line" x1="{x_ac}" y1="{y_top}" x2="{x_b}" y2="{y_top}"/>')
    a(f'<text class="t orb" x="{(x_ac + x_b) / 2 + 12}" y="{y_top - 12}">(A+C)–B: a = 220 AU (154–286), '
      f'e = 0.30, P ≈ 1,388 yr, i ≈ 10°</text>')

    # A+C level
    a(f'<line class="line" x1="{x_ac}" y1="{y_top}" x2="{x_ac}" y2="{y_ac}"/>')
    a(f'<line class="line" x1="{x_a}" y1="{y_ac}" x2="{x_c}" y2="{y_ac}"/>')
    a(f'<text class="t orb" x="{x_ac + 10}" y="{y_ac - 12}">A–C: a = 10.2 AU (8.2–12.2), e = 0.20, P = 17.2 yr</text>')

    # B down to its binary bar
    a(f'<line class="line" x1="{x_b}" y1="{y_top}" x2="{x_b}" y2="{y_bin}"/>')

    binaries = [("A", x_a, "0.060 AU · 4.0 d"), ("C", x_c, "0.065 AU · 4.5 d"), ("B", x_b, "0.072 AU · 5.0 d")]
    for name, x, orb in binaries:
        if name != "B":
            a(f'<line class="line" x1="{x}" y1="{y_ac}" x2="{x}" y2="{y_bin}"/>')
        a(f'<line class="line" x1="{x - pair_dx}" y1="{y_bin}" x2="{x + pair_dx}" y2="{y_bin}"/>')
        a(f'<text class="t node" x="{x + 10}" y="{y_bin - 40}">{name}</text>')
        a(f'<text class="t small" x="{x + 10}" y="{y_bin - 14}">{orb}</text>')

    r_scale = 24.0
    for star, x in pos.items():
        sp, m, T, L, R = STARS[star]
        col = blackbody_hex(T)
        r = R * r_scale
        a(f'<line class="line" x1="{x}" y1="{y_bin}" x2="{x}" y2="{y_star - r}"/>')
        a(f'<circle cx="{x}" cy="{y_star}" r="{r:.1f}" fill="{col}"/>')
        ty = y_star + 48
        a(f'<text class="t name" x="{x}" y="{ty + 8}" text-anchor="middle">{star}</text>')
        a(f'<text class="t small" x="{x}" y="{ty + 30}" text-anchor="middle">{sp}</text>')
        a(f'<text class="t small" x="{x}" y="{ty + 50}" text-anchor="middle">{m:.2f} M☉</text>')
        a(f'<text class="t small" x="{x}" y="{ty + 70}" text-anchor="middle">{T:,} K</text>')
        a(f'<text class="t small" x="{x}" y="{ty + 90}" text-anchor="middle">{L:g} L☉</text>')

    a(f'<text class="t sub" x="40" y="{y_star + 185}">Separations not to scale. Star disks to relative radius '
      f'scale (1 R☉ = {r_scale:.0f} px); colours from each star\'s blackbody temperature.</text>')

    # ----- zones -----
    y0 = 700
    a(f'<text class="t node" x="40" y="{y0}">Circumbinary zones</text>')
    a(f'<text class="t sub" x="270" y="{y0}">linear scale, AU</text>')
    x0, x1, au_max = 160, 1340, 3.0
    px = (x1 - x0) / au_max

    def X(au):
        return x0 + min(au, au_max) * px

    row_h, bar_h = 78, 30
    for k, (name, p_lim, hz_in, hz_c, hz_out, s_lim) in enumerate(ZONES):
        yc = y0 + 70 + k * row_h
        yb = yc - bar_h / 2
        a(f'<text class="t node" x="{x0 - 30}" y="{yc + 7}" text-anchor="end">{name}</text>')
        # unstable inside P-type limit
        a(f'<rect x="{X(0)}" y="{yb}" width="{X(p_lim) - X(0):.1f}" height="{bar_h}" fill="#7a2020"/>')
        # stable region
        a(f'<rect x="{X(p_lim):.1f}" y="{yb}" width="{X(s_lim) - X(p_lim):.1f}" height="{bar_h}" fill="#26314a"/>')
        # habitable zone
        a(f'<rect x="{X(hz_in):.1f}" y="{yb}" width="{X(hz_out) - X(hz_in):.1f}" height="{bar_h}" '
          f'fill="#2f9e5a" fill-opacity="0.85"/>')
        # unstable beyond S-type limit
        if s_lim < au_max:
            a(f'<rect x="{X(s_lim):.1f}" y="{yb}" width="{X(au_max) - X(s_lim):.1f}" height="{bar_h}" '
              f'fill="#7a2020" fill-opacity="0.75"/>')
            a(f'<line x1="{X(s_lim):.1f}" y1="{yb - 6}" x2="{X(s_lim):.1f}" y2="{yb + bar_h + 6}" '
              f'stroke="#ff6b6b" stroke-width="2.5"/>')
            a(f'<text class="t axis" x="{X(s_lim) + 6:.1f}" y="{yb - 8}">stable to {s_lim} AU</text>')
        else:
            a(f'<text class="t axis" x="{X(au_max) - 6:.1f}" y="{yb - 8}" text-anchor="end">'
              f'stable to {s_lim} AU →</text>')
        # HZ centre tick
        a(f'<line x1="{X(hz_c):.1f}" y1="{yb - 6}" x2="{X(hz_c):.1f}" y2="{yb + bar_h + 6}" '
          f'stroke="#fff" stroke-width="2"/>')
        a(f'<text class="t axis" x="{X(hz_in):.1f}" y="{yb + bar_h + 20}">HZ {hz_in}–{hz_out} '
          f'(centre {hz_c})</text>')

    # axis
    ya = y0 + 70 + 3 * row_h - 10
    a(f'<line x1="{x0}" y1="{ya}" x2="{x1}" y2="{ya}" stroke="#888" stroke-width="1.5"/>')
    for t in range(0, 7):
        au = t * 0.5
        a(f'<line x1="{X(au):.1f}" y1="{ya}" x2="{X(au):.1f}" y2="{ya + 8}" stroke="#888" stroke-width="1.5"/>')
        a(f'<text class="t axis" x="{X(au):.1f}" y="{ya + 26}" text-anchor="middle">{au:g}</text>')

    # legend
    yl = ya + 62
    items = [("#7a2020", "unstable (inside P-type limit / beyond S-type limit)"),
             ("#26314a", "dynamically stable"),
             ("#2f9e5a", "conservative habitable zone")]
    xl = 40
    for col, label in items:
        a(f'<rect x="{xl}" y="{yl - 15}" width="26" height="18" fill="{col}"/>')
        a(f'<text class="t small" x="{xl + 36}" y="{yl}">{label}</text>')
        xl += 36 + len(label) * 8.2 + 40
    a(f'<line x1="{xl}" y1="{yl - 17}" x2="{xl}" y2="{yl + 5}" stroke="#fff" stroke-width="2"/>')
    a(f'<text class="t small" x="{xl + 10}" y="{yl}">HZ centre</text>')

    a('</svg>')
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
