#!/usr/bin/env python3
"""
2026-12-26_stability_diagram.py

Writes images/Orbit_stability_diagram.svg for
Encyclopedia/Planets and orbits.md. Standard library only.

Top: stable zones around a planet (Mot) on a log distance strip: Roche limit
for a 1.9 g/cm3 moon, half and 0.7 Hill radius, Hill radius.
Bottom left: S-type zones of Thrírlitir A and the B+C pair, 7 AU apart, to scale.
Bottom right: zoom on B+C with its S-type zones, P-type limit, 4:1 resonance,
Valen and Aphrod, to scale.

Limits are recomputed here from masses, separations and eccentricities on the
Thrírlitir pages (Holman & Wiegert 1999 fits; Hill and fluid Roche formulae)
and printed so they can be compared with those pages.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(
    os.path.join(HERE, "..", "..", "images", "Orbit_stability_diagram.svg")
)

AU = 149597870.7  # km
M_EARTH, M_SUN = 5.9722e24, 1.98841e30
W, H = 1440, 1240
GREEN, RED, AMBER = "#1f5a3a", "#4a1a1e", "#7a5a18"
GTXT, RTXT, ATXT = "#7fdca4", "#ff9a9a", "#f0c050"


def s_type(mu, e):
    return 0.464 - 0.380 * mu - 0.631 * e + 0.586 * mu * e + 0.150 * e * e - 0.198 * mu * e * e


def p_type(mu, e):
    return (1.60 + 5.10 * e - 2.22 * e * e + 4.12 * mu - 4.27 * e * mu
            - 5.09 * mu * mu + 4.61 * e * e * mu * mu)


MA, MB, MC = 1.30, 0.85, 0.40
LIM_B = 0.3 * s_type(MC / (MB + MC), 0.01)
LIM_C = 0.3 * s_type(MB / (MB + MC), 0.01)
LIM_BC_P = 0.3 * p_type(MC / (MB + MC), 0.01)
LIM_A = 7 * s_type((MB + MC) / (MA + MB + MC), 0.02)
LIM_BC_S = 7 * s_type(MA / (MA + MB + MC), 0.02)
LIM_ABC_P = 7 * p_type((MB + MC) / (MA + MB + MC), 0.02)
RES41 = 0.3 * 4 ** (2 / 3)
R_MOT = 34000.0
ROCHE = 2.44 * R_MOT * (1.09 / 1.9) ** (1 / 3)
HILL = 117 * AU * (30 * M_EARTH / (3 * (MA + MB + MC) * M_SUN)) ** (1 / 3)
MOT_I = 580000.0


def main():
    p = []
    a = p.append

    def text(x, y, s, cls="n", anchor="start", fill=None):
        style = f' style="fill:{fill}"' if fill else ""
        a(f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{style}>{s}</text>')

    def circle(x, y, r, fill="none", stroke="none", sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(x1, y1, x2, y2, stroke="#888", sw=1.2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        a(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">')
    a("<title>Where orbits are stable</title>")
    a("<desc>Three panels. Top: zones around the ice giant Mot on a logarithmic distance scale, from the Roche "
      "limit through the stable moon zone to the Hill radius. Bottom left: stable zones around Thrírlitir A and "
      "around the B+C pair, 7 AU apart. Bottom right: the B+C pair enlarged, with small stable zones around each "
      "star, an unstable region, and stable circumbinary orbits holding Valen and Aphrod.</desc>")
    a(f'<rect width="{W}" height="{H}" fill="#000"/>')
    a("<style>text{font-family:Helvetica,Arial,sans-serif;fill:#fff} .s{font-size:16px} "
      ".t{font-size:24px;font-weight:700} .h{font-size:17px;font-weight:700} .n{font-size:14px;fill:#ccc}</style>")
    text(40, 46, "Where orbits are stable", "t")
    text(40, 72, "Worked examples from the Thrírlitir System.")
    for x, col, label in ((400, GREEN, "stable"), (490, RED, "unstable"), (595, AMBER, "stable for retrograde moons only")):
        a(f'<rect x="{x}" y="60" width="14" height="14" fill="{col}"/>')
        text(x + 20, 72, label)

    # Panel 1: around a planet
    text(40, 122, "Around a planet: Mot (log scale)", "h")
    x0, x1, lo, hi = 90, 1350, math.log10(R_MOT), 9.0
    ys, hs = 206, 56

    def lx(km):
        return x0 + (math.log10(km) - lo) / (hi - lo) * (x1 - x0)

    zones = [(R_MOT, ROCHE, RED), (ROCHE, 0.5 * HILL, GREEN), (0.5 * HILL, 0.7 * HILL, AMBER),
             (0.7 * HILL, HILL, RED), (HILL, 1e9, "#222")]
    for z0, z1, col in zones:
        a(f'<rect x="{lx(z0):.1f}" y="{ys}" width="{lx(z1) - lx(z0):.1f}" height="{hs}" fill="{col}"/>')
    a(f'<path d="M {x0} {ys} A 34 {hs / 2} 0 0 0 {x0} {ys + hs} Z" fill="#6f8fa8"/>')
    text(x0 - 6, ys + hs + 20, "Mot", "n", "end")
    text((lx(R_MOT) + lx(ROCHE)) / 2, ys + 33, "rings", "n", "middle", RTXT)
    text(790, ys + 33, "moons survive, in either direction", "s", "middle", GTXT)
    text((lx(HILL) + x1) / 2, ys + 33, "orbits the stars", "n", "middle")
    circle(lx(MOT_I), ys + hs / 2, 6, "#fff")
    for km in (ROCHE, MOT_I, 0.5 * HILL, HILL):
        line(lx(km), ys - 8, lx(km), ys, "#ccc")
    line(lx(0.7 * HILL), ys - 48, lx(0.7 * HILL), ys, "#ccc")
    text(lx(ROCHE), ys - 32, "Roche limit", "s", "middle")
    text(lx(ROCHE), ys - 14, f"{round(ROCHE, -2):,.0f} km (2.0 R)", "n", "middle")
    text(lx(MOT_I), ys - 32, "Mot I", "s", "middle")
    text(lx(MOT_I), ys - 14, "580,000 km (17 R)", "n", "middle")
    text(lx(0.5 * HILL) + 6, ys - 32, "½ Hill radius", "s", "end")
    text(lx(0.5 * HILL) + 6, ys - 14, f"{0.5 * HILL / AU:.2f} AU", "n", "end")
    text(lx(0.7 * HILL), ys - 72, "0.7 Hill radius", "s", "middle")
    text(lx(0.7 * HILL), ys - 54, f"{0.7 * HILL / AU:.2f} AU", "n", "middle")
    text(lx(HILL) - 6, ys - 32, "Hill radius", "s")
    text(lx(HILL) - 6, ys - 14, f"{HILL / AU:.2f} AU", "n")
    for k, lab in ((5, "10⁵"), (6, "10⁶"), (7, "10⁷"), (8, "10⁸"), (9, "10⁹ km")):
        line(lx(10 ** k), ys + hs, lx(10 ** k), ys + hs + 7)
        text(lx(10 ** k), ys + hs + 24, lab, "n", "middle")

    # Panel 2: A and the pair
    text(40, 350, "Around one star of a wide pair (S-type)", "h")
    text(40, 373, "A and the B+C pair, 7 AU apart, to scale")
    s1, cy1 = 56.0, 600
    ax, bx = 165, 165 + 7 * s1
    a(f'<rect x="40" y="440" width="640" height="320" rx="14" fill="{RED}"/>')
    circle(ax, cy1, LIM_A * s1, GREEN)
    circle(bx, cy1, LIM_BC_S * s1, GREEN)
    circle(ax, cy1, 1.58 * s1, stroke="#9fd0ff")
    circle(ax, cy1 - 1.58 * s1, 5, "#9fd0ff")
    circle(ax, cy1, 6, "#fff6f8")
    text(ax, cy1 + 28, "A", "s", "middle")
    text(ax, cy1 - 1.58 * s1 + 42, "Aialon 1.58 AU", "n", "middle", "#9fd0ff")
    text(ax, cy1 + LIM_A * s1 + 22, f"limit {LIM_A:.3f} AU", "n", "middle")
    circle(bx, cy1, 0.3 * 0.32 * s1 + 3, "#ffecdc")
    text(bx, cy1 + 30, "B+C", "s", "middle")
    text(bx, cy1 + LIM_BC_S * s1 + 22, f"limit {LIM_BC_S:.3f} AU", "n", "middle")
    text((ax + bx) / 2, cy1 - 4, "planets here", "n", "middle", RTXT)
    text((ax + bx) / 2, cy1 + 16, "are lost", "n", "middle", RTXT)
    text(40, 784, f"Beyond about {LIM_ABC_P:.0f} AU, orbits circle all three stars. Mot does, at 117 AU.")

    # Panel 3: zoom on B+C
    s2, cx2, cy2, r_out = 300.0, 1090, 760, 336.0
    text(770, 350, "Around both stars of a close pair (P-type)", "h")
    text(770, 373, "The B+C pair enlarged, 0.3 AU apart, to scale")
    zr = r_out / s2 * s1
    circle(bx, cy1, zr, stroke="#ccc", sw=1.2, dash="4 4")
    line(bx + 8, cy1 - zr, cx2 - 100, cy2 - r_out + 15, "#777", 1, "4 4")
    line(bx + 8, cy1 + zr, cx2 - 210, cy2 + r_out - 74, "#777", 1, "4 4")
    circle(cx2, cy2, r_out, GREEN)
    circle(cx2, cy2, LIM_BC_P * s2, RED)
    circle(cx2, cy2, RES41 * s2, stroke=RTXT, sw=1.5, dash="5 5")
    circle(cx2, cy2, 0.80 * s2, stroke="#9fd0ff", sw=2)
    circle(cx2, cy2, 1.00 * s2, stroke="#c8b8ff", sw=2)
    circle(cx2, cy2 - 0.80 * s2, 6, "#9fd0ff")
    circle(cx2, cy2 + 1.00 * s2, 6, "#c8b8ff")
    text(cx2, cy2 - 0.80 * s2 - 18, "Valen 0.80 AU", "s", "middle", "#9fd0ff")
    text(cx2, cy2 + 1.00 * s2 - 18, "Aphrod 1.00 AU", "s", "middle", "#c8b8ff")
    text(cx2, cy2 - 184, f"P-type limit {LIM_BC_P:.3f} AU", "n", "middle")
    text(cx2, cy2 - 162, f"dashed: 4:1 resonance {RES41:.2f} AU", "n", "middle", RTXT)
    text(cx2, cy2 - 92, "unstable", "s", "middle", RTXT)
    xb, xc = cx2 - 0.3 * MC / (MB + MC) * s2, cx2 + 0.3 * MB / (MB + MC) * s2
    for x, lim, col in ((xb, LIM_B, "#ffecdc"), (xc, LIM_C, "#ffcf9c")):
        circle(x, cy2, lim * s2, GREEN)
        circle(x, cy2, 0.05 * s2, stroke="#ddd", sw=1.2)
        circle(x + 0.05 * s2 * 0.7, cy2 - 0.05 * s2 * 0.7, 3, "#fff")
        circle(x, cy2, 5, col)
    for x, name, lim, world in ((xb - 32, "B", LIM_B, "Barzél"), (xc + 24, "C", LIM_C, "Pekhám")):
        text(x, cy2 + 54, f"{name}: limit {lim:.3f} AU", "n", "middle")
        text(x, cy2 + 73, f"{world} at 0.05 AU", "n", "middle")

    # Table
    ty = 850
    text(40, ty, "How close to the edge?", "h")
    cols = (40, 140, 270, 380, 540)
    for x, s in zip(cols, ("World", "Orbits", "Distance", "Must stay", "Margin")):
        text(x, ty + 30, s)
    line(40, ty + 40, 680, ty + 40, "#555")
    rows = [
        ("Barzél", "B", 0.05, "inside", LIM_B), ("Pekhám", "C", 0.05, "inside", LIM_C),
        ("Aialon", "A", 1.58, "inside", LIM_A), ("Valen", "B+C", 0.80, "outside", LIM_BC_P),
        ("Aphrod", "B+C", 1.00, "outside", LIM_BC_P),
    ]
    for i, (w, host, d, side, lim) in enumerate(rows):
        y = ty + 64 + 27 * i
        margin = f"{100 * d / round(lim, 3):.0f}% of the limit" if side == "inside" else f"{d / lim:.2f} times the limit"
        for x, s in zip(cols, (w, host, f"{d:.2f} AU", f"{side} {lim:.3f} AU", margin)):
            text(x, y, s, "s" if x == 40 else "n")
        print(w, d, side, round(lim, 4), margin)
    text(40, ty + 216, "Passing the limit is not enough: the 4:1 resonance lies just")
    text(40, ty + 236, "outside it and still destabilizes planets. Valen orbits beyond both.")

    text(40, 1156, "Binary limits: Holman &amp; Wiegert 1999 fits, for nearly circular orbits in the plane of the pair. "
                   "Hill fractions are rules of thumb. The Roche limit is for a fluid moon of 1.9 g/cm³, like Mot I.")
    text(40, 1178, "Distances in the lower panels are to scale; star and planet dots are not. Green means allowed by these limits, "
                   "not proven stable for billions of years.")
    a("</svg>")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(p) + "\n")
    print(f"Roche {ROCHE:.0f} km, Hill {HILL / AU:.3f} AU, BC S {LIM_BC_S:.3f}, ABC P {LIM_ABC_P:.2f}, 4:1 {RES41:.4f}")
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
