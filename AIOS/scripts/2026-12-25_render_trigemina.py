#!/usr/bin/env python3
"""
2026-12-25_render_trigemina.py

Draft render of Trigemina (Trigeminal System/Trigemina.md): all six stars
in their three F+K close binaries, drawn to relative radius scale.
Standard library only.

Page-based choices
- Six stars with adopted radii and effective temperatures:
  - A1: F5 V, 6,350 K, 1.35 R☉  |  A2: K7 V, 4,000 K, 0.58 R☉
  - C1: F4 V, 6,400 K, 1.32 R☉  |  C2: K7 V, 3,900 K, 0.56 R☉
  - B1: F3 V, 6,600 K, 1.45 R☉  |  B2: K5 V, 4,500 K, 0.60 R☉
- Layout echoes the hierarchy: A and C grouped on the left/centre,
  brighter B set slightly apart on the right.
- Colours: Planck spectrum at each Teff folded through CIE 1931 CMFs
  (Wyman, Sloan & Shirley 2013 fit), XYZ -> linear sRGB, peak = 1.
  No white balance, so colours are approximate.

Artistic (not calculated): orbital separations (not to scale — real
separations are 0.06–0.07 AU inside binaries, 10.2 AU A–C, 220 AU B),
limb-darkening coefficients (0.55 for F, 0.70 for K), corona strength,
exposure, starfield.

Output: images/Trigemina_render_draft.png (vault root, two levels up).
"""

import math
import os
import random
import struct
import zlib

W, H = 1280, 600
R_SUN_PX = 62.0

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Trigemina_render_draft.png"))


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
    # (name, x, y, r_sun, teff_k, u_limb, exposure, halo_amp, halo_scale)
    specs = [
        ("A1",  200.0, 305.0, 1.35, 6350.0, 0.55, 0.88, 0.09, 24.0),
        ("A2",  332.0, 245.0, 0.58, 4000.0, 0.70, 0.82, 0.06, 14.0),
        ("C1",  555.0, 305.0, 1.32, 6400.0, 0.55, 0.88, 0.09, 24.0),
        ("C2",  682.0, 362.0, 0.56, 3900.0, 0.70, 0.82, 0.06, 14.0),
        ("B1",  990.0, 300.0, 1.45, 6600.0, 0.55, 0.92, 0.11, 28.0),
        ("B2", 1128.0, 240.0, 0.60, 4500.0, 0.68, 0.84, 0.065, 15.0),
    ]

    stars = []
    for name, cx, cy, r_sun, teff, u, exp, h_amp, h_sc in specs:
        col = blackbody_linear_srgb(teff)
        r_px = r_sun * R_SUN_PX
        print(f"{name}: Teff={teff:.0f} K, R={r_px:.1f} px, sRGB={[to_srgb8(c) for c in col]}")
        stars.append((cx, cy, r_px, col, u, exp, h_amp, h_sc))

    bg = (0.002, 0.003, 0.007)

    rng = random.Random(20261225 + 6)
    field = {}
    for _ in range(320):
        x, y = rng.randrange(W), rng.randrange(H)
        if any(math.hypot(x - s[0], y - s[1]) < s[2] + 35 for s in stars):
            continue
        field[(x, y)] = field.get((x, y), 0.0) + 0.04 + 0.45 * rng.random() ** 3

    buf = bytearray(W * H * 3)
    i = 0
    for y in range(H):
        for x in range(W):
            r_c, g_c, b_c = bg
            sf = field.get((x, y), 0.0)
            r_c += sf * 0.9
            g_c += sf * 0.92
            b_c += sf

            # additive halos from all six stars
            disk_hit = None
            for cx, cy, r_px, col, u, exp, h_amp, h_sc in stars:
                dx = x - cx
                dy = y - cy
                # quick bounding box for halo
                if abs(dx) > r_px + h_sc * 6 and abs(dy) > r_px + h_sc * 6:
                    continue
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < r_px + 0.5:
                    cover = min(max(r_px - dist + 0.5, 0.0), 1.0)
                    mu = math.sqrt(max(0.0, 1.0 - (min(dist, r_px) / r_px) ** 2))
                    shade = exp * (1.0 - u * (1.0 - mu))
                    disk_hit = (cover, col[0] * shade, col[1] * shade, col[2] * shade)
                if dist >= r_px:
                    d = dist - r_px
                    h = h_amp * math.exp(-d / h_sc) + 0.015 * h_amp * math.exp(-d / (h_sc * 4.0))
                    r_c += h * col[0]
                    g_c += h * col[1]
                    b_c += h * col[2]

            if disk_hit is not None:
                cov, dr, dg, db = disk_hit
                r_c = cov * dr + (1.0 - cov) * r_c
                g_c = cov * dg + (1.0 - cov) * g_c
                b_c = cov * db + (1.0 - cov) * b_c

            buf[i] = to_srgb8(r_c)
            buf[i + 1] = to_srgb8(g_c)
            buf[i + 2] = to_srgb8(b_c)
            i += 3

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_png(OUT, W, H, bytes(buf))
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
