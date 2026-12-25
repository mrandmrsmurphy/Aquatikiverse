#!/usr/bin/env python3
"""
2026-12-25_render_bd08_2823_star.py

Draft render of BD−08°2823 (K4:V; Teff 4,746 K, R = 0.71 R☉; see
BD−08°2823 System/BD−08°2823.md body tables) as a limb-darkened disk with a
faint corona. Standard library only.

Values are taken from the page's body (catalog reference) tables. The page's
YAML frontmatter has different numbers (mass 0.02, Teff 63 K, etc.); those are
not used here.

Method
- Colour: Planck spectrum at Teff integrated against the CIE 1931 colour
  matching functions (Wyman, Sloan & Shirley 2013 fit), XYZ -> linear sRGB,
  peak channel normalised to 1, then sRGB gamma. No white balance.
- Disk: linear limb darkening I(mu) = 1 - u(1 - mu), u = 0.70 (assumed; a
  typical value for a ~4,700 K star in visible light, not taken from a source).
- Edge: one-pixel anti-aliased boundary.
- Corona, starfield, exposure: cosmetic only, not calculated.

Output: images/BD−08°2823_star_render.png (vault root, two levels up).
"""

import math
import os
import random
import struct
import zlib

W = H = 800
CX = CY = (W - 1) / 2.0
R_PX = 250.0
TEFF = 4746.0
U_LIMB = 0.70
EXPOSURE = 0.85

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "BD−08°2823_star_render.png"))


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


def main():
    col = blackbody_linear_srgb(TEFF)
    print("BD−08°2823 colour (linear, peak=1):", [round(c, 3) for c in col])
    print("  sRGB 8-bit:", [to_srgb8(c) for c in col])

    bg = (0.003, 0.004, 0.008)

    rng = random.Random(20261225 + 8)
    field = {}
    for _ in range(220):
        x, y = rng.randrange(W), rng.randrange(H)
        if math.hypot(x - CX, y - CY) < R_PX + 60:
            continue
        field[(x, y)] = field.get((x, y), 0.0) + 0.05 + 0.35 * rng.random() ** 3

    buf = bytearray(W * H * 3)
    i = 0
    for y in range(H):
        dy = y - CY
        for x in range(W):
            dx = x - CX
            r = math.sqrt(dx * dx + dy * dy)
            cover = min(max(R_PX - r + 0.5, 0.0), 1.0)
            if r < R_PX:
                mu = math.sqrt(max(0.0, 1.0 - (r / R_PX) ** 2))
                shade = 1.0 - U_LIMB * (1.0 - mu)
            else:
                shade = 0.0
            halo = 0.0
            if r >= R_PX:
                d = r - R_PX
                halo = 0.08 * math.exp(-d / 25.0) + 0.015 * math.exp(-d / 110.0)
            sf = field.get((x, y), 0.0)
            for k in range(3):
                disk_c = EXPOSURE * col[k] * shade
                outside_c = bg[k] + halo * col[k] + sf * 0.9
                v = cover * disk_c + (1.0 - cover) * outside_c
                buf[i] = to_srgb8(v)
                i += 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_png(OUT, W, H, bytes(buf))
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
