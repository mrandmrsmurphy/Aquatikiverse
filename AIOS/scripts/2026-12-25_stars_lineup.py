#!/usr/bin/env python3
"""
2026-12-25_stars_lineup.py

Writes images/Stars_main_sequence_lineup_draft.svg: the Sun and Thrírlitir
A, B and C as a main-sequence lineup for Encyclopedia/Stars.md.

Disk radii are to scale. Colours are blackbody sRGB from each star's
effective temperature, using the same Planck and CIE fit as
2026-12-25_render_star_disk.py, with no white balance. Luminosity bars
are linear. Lifetimes are the crude M/L estimates on the Stars page.
Separations are not to scale. Standard library only.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(
    os.path.join(HERE, "..", "..", "images", "Stars_main_sequence_lineup_draft.svg")
)

# name, type, radius Rsun, Teff K, luminosity Lsun, lifetime label
STARS = [
    ("Thrírlitir A", "F8 V", 1.35, 6250, 2.505, "~5 Gyr"),
    ("Sun", "G2 V", 1.00, 5772, 1.000, "~10 Gyr"),
    ("Thrírlitir B", "G8 V", 0.88, 5350, 0.566, "~15 Gyr"),
    ("Thrírlitir C", "M1 V", 0.464, 3800, 0.0405, "~100 Gyr"),
]

W, H = 1400, 980
SUN_R = 78.0


def g(lam, mu, s1, s2):
    s = s1 if lam < mu else s2
    return math.exp(-0.5 * ((lam - mu) / s) ** 2)


def cmf(lam):
    x = 1.056 * g(lam, 599.8, 37.9, 31.0) + 0.362 * g(lam, 442.0, 16.0, 26.7) - 0.065 * g(lam, 501.1, 20.4, 26.2)
    y = 0.821 * g(lam, 568.8, 46.9, 40.5) + 0.286 * g(lam, 530.9, 16.3, 31.1)
    z = 1.217 * g(lam, 437.0, 11.8, 36.0) + 0.681 * g(lam, 459.0, 26.0, 13.8)
    return x, y, z


def planck(lam_nm, T):
    c2 = 1.4388e7
    return lam_nm ** -5 / math.expm1(c2 / (lam_nm * T))


def blackbody_hex(T):
    X = Y = Z = 0.0
    for lam in range(360, 831):
        b = planck(lam, T)
        x, y, z = cmf(lam)
        X += b * x
        Y += b * y
        Z += b * z
    X, Z = X / Y, Z / Y
    Y = 1.0
    r = 3.2406 * X - 1.5372 * Y - 0.4986 * Z
    gg = -0.9689 * X + 1.8758 * Y + 0.0415 * Z
    b = 0.0557 * X - 0.2040 * Y + 1.0570 * Z
    rgb = [max(c, 0.0) for c in (r, gg, b)]
    peak = max(rgb)
    rgb = [c / peak for c in rgb]

    def to8(c):
        c = min(max(c, 0.0), 1.0)
        s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        return int(round(255 * s))

    return "#{:02x}{:02x}{:02x}".format(*(to8(c) for c in rgb))


def esc(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def main():
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" version="1.1">',
        "<title>Main-sequence lineup of the Sun and Thrírlitir</title>",
        "<desc>The Sun and Thrírlitir A, B and C drawn to radius scale and "
        "colored from their effective temperatures. Luminosity bars are linear. "
        "Lifetimes are crude mass-over-luminosity estimates. Separations are not to scale.</desc>",
        f'<rect width="{W}" height="{H}" fill="#000"/>',
        "<style>text{font-family:Helvetica,Arial,sans-serif;fill:#fff}"
        " .s{font-size:16px} .t{font-size:24px;font-weight:700}"
        " .h{font-size:17px;font-weight:700} .n{font-size:14px;fill:#ccc}</style>",
        '<text class="t" x="40" y="46">Main-sequence lineup</text>',
        '<text class="n" x="40" y="72">Sun and Thrírlitir A, B and C, from Encyclopedia/Stars.md. Disk radii are to scale. Separations are not.</text>',
        '<text class="h" x="40" y="112">Radius and blackbody colour</text>',
    ]

    cy = 280
    xs = [200, 520, 840, 1160]
    for x, (name, kind, radius, teff, lum, life) in zip(xs, STARS):
        r = SUN_R * radius
        col = blackbody_hex(teff)
        parts.append(f'<circle cx="{x}" cy="{cy}" r="{r:.1f}" fill="{col}"/>')
        label_y = cy + SUN_R * 1.35 + 36
        parts.append(f'<text class="s" x="{x}" y="{label_y:.1f}" text-anchor="middle">{esc(name)}</text>')
        parts.append(f'<text class="n" x="{x}" y="{label_y + 22:.1f}" text-anchor="middle">{esc(kind)} · {radius:g} R☉</text>')
        parts.append(f'<text class="n" x="{x}" y="{label_y + 42:.1f}" text-anchor="middle">{teff:,} K · {life}</text>')

    parts.append('<text class="h" x="40" y="560">Luminosity, linear scale</text>')
    parts.append('<text class="n" x="40" y="584">Bar length follows L/L☉. Thrírlitir C is 0.0405 L☉, about 62 times fainter than A.</text>')

    bar_x = 280
    bar_max = 900
    lum_max = max(star[4] for star in STARS)
    y = 630
    for name, kind, radius, teff, lum, life in STARS:
        width = max(2.0, bar_max * lum / lum_max)
        col = blackbody_hex(teff)
        parts.append(f'<text class="s" x="40" y="{y + 16}">{esc(name)}</text>')
        parts.append(f'<rect x="{bar_x}" y="{y}" width="{width:.1f}" height="22" fill="{col}"/>')
        parts.append(f'<text class="n" x="{bar_x + width + 12:.1f}" y="{y + 16}">{lum:g} L☉</text>')
        y += 52

    parts.append(
        '<text class="n" x="40" y="900">Colours are peak-normalised blackbody sRGB with no white balance, so the hotter stars read nearly white. Lifetimes are the crude estimates on the Stars page.</text>'
    )
    parts.append(
        '<text class="n" x="40" y="924">A is only modestly larger than the Sun. Most of the range is in luminosity, not radius.</text>'
    )
    parts.append("</svg>")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print("Wrote", OUT)
    for name, kind, radius, teff, lum, life in STARS:
        print(name, blackbody_hex(teff))


if __name__ == "__main__":
    main()
