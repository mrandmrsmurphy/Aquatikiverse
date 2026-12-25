#!/usr/bin/env python3
"""
2026-12-25_render_sun_transit.py

Render of a Venus transit of the Sun, as seen from Earth.
Standard library only.

Geometry (circular-orbit schematic, not a named historical transit):
- Sun radius 695,700 km (Sol System/Sun.md), Earth at 1 AU, Venus at 0.723 AU
  (Sol System/Venus.md). At inferior conjunction the Earth-Venus distance is
  0.277 AU, so Venus subtends about 3.14% of the solar diameter.
- Placement of the disk on the Sun is chosen for the picture.

Colour method matches the other 2026-12-25 star renders: Planck spectrum at
5,772 K folded through the CIE 1931 fit, no white balance. Limb darkening
u = 0.60. Corona, starfield and exposure are cosmetic. Venus is drawn as a
black silhouette; its atmosphere is not shown.

Output: images/Sun_transit_render.png
"""

import math
import os
import random
import struct
import zlib

W = H = 1400
CX = CY = (W - 1) / 2.0
R_SUN_PX = 580.0
TEFF = 5772.0
U_LIMB = 0.60
EXPOSURE = 0.85

R_SUN_KM = 695700.0
R_VENUS_KM = 6051.8
A_EARTH_AU = 1.0
A_VENUS_AU = 0.723

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(
    os.path.join(HERE, "..", "..", "images", "Sun_transit_render.png")
)


def g(lam, mu, s1, s2):
    s = s1 if lam < mu else s2
    return math.exp(-0.5 * ((lam - mu) / s) ** 2)


def cmf(lam):
    x = 1.056 * g(lam, 599.8, 37.9, 31.0) + 0.362 * g(lam, 442.0, 16.0, 26.7) - 0.065 * g(lam, 501.1, 20.4, 26.2)
    y = 0.821 * g(lam, 568.8, 46.9, 40.5) + 0.286 * g(lam, 530.9, 16.3, 31.1)
    z = 1.217 * g(lam, 437.0, 11.8, 36.0) + 0.681 * g(lam, 459.0, 26.0, 13.8)
    return x, y, z


def blackbody_linear_srgb(T):
    X = Y = Z = 0.0
    for lam in range(360, 831):
        b = lam ** -5 / math.expm1(1.4388e7 / (lam * T))
        x, y, z = cmf(lam)
        X += b * x
        Y += b * y
        Z += b * z
    X, Z = X / Y, Z / Y
    r = 3.2406 * X - 1.5372 - 0.4986 * Z
    gg = -0.9689 * X + 1.8758 + 0.0415 * Z
    b = 0.0557 * X - 0.2040 + 1.0570 * Z
    rgb = [max(c, 0.0) for c in (r, gg, b)]
    m = max(rgb)
    return [c / m for c in rgb]


def to_srgb8(c):
    c = min(max(c, 0.0), 1.0)
    s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return int(round(255 * s))


def write_png(path, w, h, rgb_bytes):
    stride = w * 3
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def angular_ratio():
    d_ev = A_EARTH_AU - A_VENUS_AU
    return (R_VENUS_KM / d_ev) / (R_SUN_KM / A_EARTH_AU)


def main():
    ratio = angular_ratio()
    r_venus = R_SUN_PX * ratio
    # Offset chosen so the silhouette sits on the brighter disk, not dead centre.
    vx = CX + 0.28 * R_SUN_PX
    vy = CY - 0.18 * R_SUN_PX

    print("Venus/Sun angular-radius ratio:", round(ratio, 5))
    print("Venus radius (px):", round(r_venus, 2))
    print("Sun colour (linear, peak=1):", [round(c, 3) for c in blackbody_linear_srgb(TEFF)])

    col = blackbody_linear_srgb(TEFF)
    bg = (0.003, 0.004, 0.008)
    rng = random.Random(20261225 + 72)
    field = {}
    for _ in range(420):
        x, y = rng.randrange(W), rng.randrange(H)
        if math.hypot(x - CX, y - CY) < R_SUN_PX + 70:
            continue
        field[(x, y)] = field.get((x, y), 0.0) + 0.05 + 0.35 * rng.random() ** 3

    buf = bytearray(W * H * 3)
    i = 0
    for y in range(H):
        dy = y - CY
        dvy = y - vy
        for x in range(W):
            dx = x - CX
            r = math.sqrt(dx * dx + dy * dy)
            cover = min(max(R_SUN_PX - r + 0.5, 0.0), 1.0)
            if r < R_SUN_PX:
                mu = math.sqrt(max(0.0, 1.0 - (r / R_SUN_PX) ** 2))
                shade = 1.0 - U_LIMB * (1.0 - mu)
            else:
                shade = 0.0
            halo = 0.0
            if r >= R_SUN_PX:
                d = r - R_SUN_PX
                halo = 0.08 * math.exp(-d / 28.0) + 0.015 * math.exp(-d / 140.0)
            sf = field.get((x, y), 0.0)

            dv = math.sqrt((x - vx) ** 2 + dvy ** 2)
            venus = min(max(r_venus - dv + 0.5, 0.0), 1.0)

            for k in range(3):
                disk_c = EXPOSURE * col[k] * shade
                outside_c = bg[k] + halo * col[k] + sf * 0.9
                v = cover * disk_c + (1.0 - cover) * outside_c
                v = (1.0 - venus) * v
                buf[i] = to_srgb8(v)
                i += 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_png(OUT, W, H, bytes(buf))
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
