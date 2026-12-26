#!/usr/bin/env python3
"""
2026-12-26_electron_tower.py

Writes images/Redox_electron_tower.svg: the electron tower for
Encyclopedia/Redox Chemistry.md. Standard library only.

All potentials (E°′, pH 7) come from the table on that page. Rungs are at true
voltage scale; label rows are spread apart and joined to their rungs by leader
lines. Arrow energies are recomputed as ΔG = -nFΔE and printed for comparison
with the page's reaction table. The "used by" column follows the page's forward
and regeneration reaction tables.
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(
    os.path.join(HERE, "..", "..", "images", "Redox_electron_tower.svg")
)

F = 96.485  # kJ per volt per mole of electrons
W, H = 1440, 1240
TOP, BOTTOM = 170, 1080
E_MIN, E_MAX = -0.5, 1.4
AXIS_X, RUNG_END, LABEL_X, VALUE_X, USE_X = 100, 750, 800, 985, 1070
ROW = 34

C, HY, S, FE, N, O = "#9fd08a", "#f0f0f0", "#e8d44d", "#e08a4a", "#6fa8ff", "#ff7a7a"

# key, couple, E, colour, used by
COUPLES = [
    ("CH2O", "CO₂ / CH₂O", -0.425, C, "Aphrod; Earth photosynthesis"),
    ("H2", "H⁺ / H₂", -0.414, HY, "Azotia, Neonova, Ferruva, Oxhydra, Skemer"),
    ("CH4", "CO₂ / CH₄", -0.245, C, "Aphrod, Azotia, Neonova, Nibbles, Ferruva, Oxhydra"),
    ("SO4", "SO₄²⁻ / HS⁻", -0.217, S, "Ferruva, Oxhydra"),
    ("FeOH", "Fe(OH)₃ / Fe(OH)₂", -0.133, FE, "Aphrod"),
    ("NO2", "NO₂⁻ / NH₄⁺", 0.340, N, "Azotia, Ferruva (nitrate to ammonium)"),
    ("NO3", "NO₃⁻ / NO₂⁻", 0.431, N, "Azotia, Ferruva (nitrate to ammonium)"),
    ("N2", "NO₃⁻ / N₂", 0.747, N, "Nibbles"),
    ("Fe3", "Fe³⁺ / Fe²⁺ (acid)", 0.769, FE, "Neonova"),
    ("O2", "O₂ / H₂O", 0.815, O, "Middle Path, Skemer; Earth respiration"),
    ("H2O2", "H₂O₂ / H₂O", 1.348, O, "Oxhydra, Ferruva"),
]
E = {k: e for k, _, e, _, _ in COUPLES}

# x, donor, acceptor, electrons, colour, label lines
ARROWS = [
    (125, "H2", "O2", 4, "#ffffff",
     ["H₂ with O₂", "1.23 V × 4 e⁻", "−474 kJ per O₂", "the big payoff"]),
    (290, "CH4", "N2", 8, "#6fa8ff",
     ["CH₄ with NO₃⁻", "0.99 V × 8 e⁻", "−766 kJ per CH₄", "Nibbles"]),
    (455, "CH4", "FeOH", 8, "#e08a4a",
     ["CH₄ with Fe(OH)₃", "0.11 V × 8 e⁻", "−86 kJ per CH₄", "Aphrod"]),
    (610, "CH4", "SO4", 8, "#e8d44d",
     ["CH₄ with SO₄²⁻", "0.028 V × 8 e⁻", "−22 kJ per CH₄ *", "Ferruva"]),
]


def y_of(e):
    return TOP + (e - E_MIN) / (E_MAX - E_MIN) * (BOTTOM - TOP)


def spread(ys, gap):
    """Move sorted positions apart to at least `gap`, keeping clusters centred."""
    groups = [[y, 1] for y in ys]  # centre, count
    i = 0
    while i < len(groups) - 1:
        (c1, n1), (c2, n2) = groups[i], groups[i + 1]
        if c2 - c1 < gap * (n1 + n2) / 2:
            groups[i] = [(c1 * n1 + c2 * n2) / (n1 + n2), n1 + n2]
            del groups[i + 1]
            i = max(i - 1, 0)
        else:
            i += 1
    out = []
    for c, n in groups:
        out += [c + gap * (k - (n - 1) / 2) for k in range(n)]
    return out


def main():
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" version="1.1">',
        "<title>Electron tower</title>",
        "<desc>Eleven redox couples placed by reduction potential at pH 7, from CO2/CH2O at -0.425 V "
        "at the top to H2O2/H2O at +1.348 V at the bottom. Arrows show electrons falling from hydrogen "
        "to oxygen, and from methane to nitrate, iron hydroxide and sulfate, with the energy released. "
        "A column lists the Aquatikiverse biospheres that use each couple.</desc>",
        f'<rect width="{W}" height="{H}" fill="#000"/>',
        "<style>text{font-family:Helvetica,Arial,sans-serif;fill:#fff} .s{font-size:16px} "
        ".t{font-size:24px;font-weight:700} .h{font-size:15px;font-weight:700} .n{font-size:14px;fill:#ccc}</style>",
        '<text class="t" x="40" y="46">The electron tower</text>',
        '<text class="n" x="40" y="72">Electrons fall from a donor high on the tower to an acceptor lower down. '
        "The longer the drop, the more energy per electron. Rungs are at true voltage scale.</text>",
        f'<text class="h" x="40" y="126">E°′ at pH 7 (V)</text>',
        f'<text class="h" x="{LABEL_X}" y="126">Couple (oxidized / reduced)</text>',
        f'<text class="h" x="{USE_X}" y="126">Used by</text>',
        f'<line x1="{AXIS_X}" y1="{TOP}" x2="{AXIS_X}" y2="{BOTTOM}" stroke="#888" stroke-width="1.5"/>',
    ]

    for i in range(-2, 8):
        e = i * 0.2
        y = y_of(e)
        label = "0" if i == 0 else f"{e:+.1f}".replace("-", "−")
        p.append(f'<line x1="{AXIS_X - 7}" y1="{y:.1f}" x2="{AXIS_X}" y2="{y:.1f}" stroke="#888"/>')
        p.append(f'<text class="n" x="{AXIS_X - 12}" y="{y + 5:.1f}" text-anchor="end">{label}</text>')

    rows = spread([y_of(c[2]) for c in COUPLES], ROW)
    for (key, name, e, col, use), ly in zip(COUPLES, rows):
        y = y_of(e)
        p.append(f'<line x1="{AXIS_X}" y1="{y:.1f}" x2="{RUNG_END}" y2="{y:.1f}" stroke="{col}" stroke-width="1.6" opacity="0.75"/>')
        p.append(f'<line x1="{RUNG_END}" y1="{y:.1f}" x2="{LABEL_X - 10}" y2="{ly:.1f}" stroke="{col}" stroke-width="1.2" opacity="0.75"/>')
        value = f"{e:+.3f}".replace("-", "−")
        p.append(f'<text class="s" x="{LABEL_X}" y="{ly + 5:.1f}" style="fill:{col}">{name}</text>')
        p.append(f'<text class="s" x="{VALUE_X}" y="{ly + 5:.1f}">{value}</text>')
        p.append(f'<text class="n" x="{USE_X}" y="{ly + 5:.1f}">{use}</text>')

    label_top = y_of(-0.133) + 40
    for x, donor, acceptor, n, col, lines in ARROWS:
        y1, y2 = y_of(E[donor]), y_of(E[acceptor])
        head = min(12.0, 0.6 * (y2 - y1))
        half = max(5.0, head * 0.5)
        p.append(f'<circle cx="{x}" cy="{y1:.1f}" r="4" fill="{col}"/>')
        p.append(f'<line x1="{x}" y1="{y1:.1f}" x2="{x}" y2="{y2 - head:.1f}" stroke="{col}" stroke-width="3"/>')
        p.append(f'<polygon points="{x},{y2:.1f} {x - half:.1f},{y2 - head:.1f} {x + half:.1f},{y2 - head:.1f}" fill="{col}"/>')
        for k, line in enumerate(lines):
            cls = "h" if k == 0 else "n"
            p.append(f'<text class="{cls}" x="{x + 14}" y="{label_top + 21 * k:.1f}">{line}</text>')
        dE = E[acceptor] - E[donor]
        print(f"{lines[0]}: dE = {dE:.3f} V, dG = {-n * F * dE:.1f} kJ")

    p += [
        f'<text class="n" x="{LABEL_X}" y="{y_of(0.08):.1f}">Above: reduced forms are good donors.</text>',
        f'<text class="n" x="{LABEL_X}" y="{y_of(0.08) + 22:.1f}">Below: oxidized forms are good acceptors.</text>',
        f'<text class="n" x="40" y="{BOTTOM + 50}">* With CO₂ gas as the product. Written with bicarbonate, as in the reaction tables, the yield is −17 kJ. '
        "Either way it sits at the edge of the 15–20 kJ a cell needs to profit.</text>",
        f'<text class="n" x="40" y="{BOTTOM + 74}">Values are for water at 298 K, with solutes at 1 M, gases at 1 atm and pH 7. '
        "Dissolved Fe³⁺ exists only in acid; its potential is shown for comparison.</text>",
        f'<text class="n" x="40" y="{BOTTOM + 98}">Not on this tower: Stygium (arsenic in liquid SO₂), Dysmorph (uranium and cerium), '
        "Thionis (H₂S and sulfur) and the silane donor of Middle Path.</text>",
        "</svg>",
    ]

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(p) + "\n")
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
