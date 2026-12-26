#!/usr/bin/env python3
"""
2026-12-25_sgr_a_diagram.py

Writes images/Sagittarius_A_diagram_draft.svg: a schematic of Sagittarius A*
from Milky Way/Sagittarius A*.md. Standard library only.

The drawing is not the Event Horizon Telescope image and not a visible-light
photograph. It marks a roughly 50-microarcsecond emission ring around a dark
central region, and states that emission-ring size, black-hole shadow, and
event-horizon size are different quantities. Mass and distance are the
GRAVITY 2022 reference values on the page.
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(
    os.path.join(HERE, "..", "..", "images", "Sagittarius_A_diagram_draft.svg")
)

W, H = 1200, 900
CX, CY = 420, 470
R_OUT = 210
R_IN = 128


def main():
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" version="1.1">',
        "<title>Sagittarius A* schematic</title>",
        "<desc>Schematic of Sagittarius A* from the reference page: a roughly "
        "50-microarcsecond radio emission ring around a dark central region. "
        "Not the Event Horizon Telescope image, and not a visible-light photograph. "
        "Emission-ring size, black-hole shadow, and event-horizon size are different quantities.</desc>",
        f'<rect width="{W}" height="{H}" fill="#000"/>',
        "<style>text{font-family:Helvetica,Arial,sans-serif;fill:#fff}"
        " .s{font-size:16px} .t{font-size:24px;font-weight:700}"
        " .h{font-size:17px;font-weight:700} .n{font-size:14px;fill:#ccc}</style>",
        '<text class="t" x="40" y="46">Sagittarius A*</text>',
        '<text class="n" x="40" y="72">Schematic from the reference page. Not the EHT image, and not a visible-light photograph.</text>',
        # Soft outer glow, then the emission ring, then the dark center.
        f'<circle cx="{CX}" cy="{CY}" r="{R_OUT + 36}" fill="#3a1808" opacity="0.55"/>',
        f'<circle cx="{CX}" cy="{CY}" r="{R_OUT}" fill="#c45a18"/>',
        f'<circle cx="{CX}" cy="{CY}" r="{R_OUT - 28}" fill="#e8a040"/>',
        f'<circle cx="{CX}" cy="{CY}" r="{R_IN}" fill="#000"/>',
        # Slightly brighter arc, schematic only.
        f'<path d="M {CX - 40} {CY - R_OUT + 18} A {R_OUT - 18} {R_OUT - 18} 0 0 1 {CX + R_OUT - 30} {CY + 20}" '
        f'fill="none" stroke="#ffe0a0" stroke-width="10" opacity="0.55"/>',
        f'<line x1="{CX - R_OUT}" y1="{CY + R_OUT + 48}" x2="{CX + R_OUT}" y2="{CY + R_OUT + 48}" '
        f'stroke="#888" stroke-width="1.5"/>',
        f'<line x1="{CX - R_OUT}" y1="{CY + R_OUT + 42}" x2="{CX - R_OUT}" y2="{CY + R_OUT + 54}" stroke="#888"/>',
        f'<line x1="{CX + R_OUT}" y1="{CY + R_OUT + 42}" x2="{CX + R_OUT}" y2="{CY + R_OUT + 54}" stroke="#888"/>',
        f'<text class="s" x="{CX}" y="{CY + R_OUT + 78}" text-anchor="middle">schematic diameter ~50 μas</text>',
        '<text class="h" x="760" y="180">Reference values</text>',
        '<text class="s" x="760" y="220">Mass 4.297×10⁶ M☉</text>',
        '<text class="n" x="760" y="244">GRAVITY 2022, page reference</text>',
        '<text class="s" x="760" y="286">Distance 8,277 pc</text>',
        '<text class="n" x="760" y="310">same fit; about 8.3 kpc</text>',
        '<text class="s" x="760" y="352">Sky position</text>',
        '<text class="n" x="760" y="376">17h 45m 40.04s, −29°00′28.1″</text>',
        '<text class="n" x="760" y="396">J2000 / ICRS, Sagittarius</text>',
        '<text class="h" x="760" y="456">What the drawing is not</text>',
        '<text class="n" x="760" y="488">The emission ring is not the shadow,</text>',
        '<text class="n" x="760" y="510">and the shadow is not the event horizon.</text>',
        '<text class="n" x="760" y="542">Those three sizes are different quantities.</text>',
        '<text class="n" x="760" y="574">The ring width and brightness pattern</text>',
        '<text class="n" x="760" y="596">here are schematic, not measured from the image.</text>',
        '<text class="n" x="40" y="860">Sgr A* itself emits no escaping light from inside the event horizon. The observed source is surrounding emission.</text>',
        "</svg>",
    ]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
