#!/usr/bin/env python3
"""
2026-12-25_render_star_disk.py

Test render of Thrírlitir A (F8 V; Teff 6250 K, R = 1.35 R☉; see
Thrírlitir System/Thrírlitir.md) as a limb-darkened disk with a faint corona.
Standard library only (numpy, PIL and matplotlib are not installed here).

Method
- Colour: Planck spectrum at Teff integrated against the CIE 1931 colour
  matching functions (Wyman, Sloan & Shirley 2013 multi-lobe Gaussian fit),
  XYZ -> linear sRGB, peak channel normalised to 1, then sRGB gamma.
  The sRGB matrix assumes a D65 white point, so the colour is approximate.
- Disk: linear limb darkening I(mu) = 1 - u(1 - mu), u = 0.6 (assumed,
  typical of a ~6000 K star in visible light; not taken from a source).
- Edge: one-pixel anti-aliased boundary.
- Corona, starfield: cosmetic only, not calculated.

Output: images/Thrírlitir_A_render_test.png (vault root, two levels up).
"""

import math
import os
import random
import struct
import zlib

W = H = 800
CX = CY = (W - 1) / 2.0
R_PX = 250.0          # disk radius in pixels (scale is cosmetic)
TEFF = 6250.0         # K, Thrírlitir A
U_LIMB = 0.6          # linear limb-darkening coefficient (assumed)
EXPOSURE = 0.85       # display scale so the disk centre does not clip to white

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Thrírlitir_A_render_test.png"))


def g(lam, mu, s1, s2):
    s = s1 if lam < mu else s2
    return math.exp(-0.5 * ((lam - mu) / s) ** 2)


def cmf(lam):
    x = 1.056 * g(lam, 599.8, 37.9, 31.0) + 0.362 * g(lam, 442.0, 16.0, 26.7) - 0.065 * g(lam, 501.1, 20.4, 26.2)
    y = 0.821 * g(lam, 568.8, 46.9, 40.5) + 0.286 * g(lam, 530.9, 16.3, 31.1)
    z = 1.217 * g(lam, 437.0, 11.8, 36.0) + 0.681 * g(lam, 459.0, 26.0, 13.8)
    return x, y, z


def planck(lam_nm, T):
    c2 = 1.4388e7  # nm·K
    return lam_nm ** -5 / math.expm1(c2 / (lam_nm * T))


def blackbody_linear_srgb(T):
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
        raw.append(0)  # filter type: none
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)  # 8-bit RGB
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    col = blackbody_linear_srgb(TEFF)
    sun = blackbody_linear_srgb(5772.0)
    print("Thrírlitir A colour (linear, peak=1):", [round(c, 3) for c in col])
    print("  sRGB 8-bit:", [to_srgb8(c) for c in col])
    print("Sun colour check (5772 K), sRGB 8-bit:", [to_srgb8(c) for c in sun])

    bg = (0.003, 0.004, 0.008)

    # deterministic faint starfield, kept clear of the disk and halo
    rng = random.Random(20261225)
    field = {}
    for _ in range(220):
        x = rng.randrange(W)
        y = rng.randrange(H)
        r = math.hypot(x - CX, y - CY)
        if r < R_PX + 60:
            continue
        b = 0.05 + 0.35 * rng.random() ** 3
        field[(x, y)] = field.get((x, y), 0.0) + b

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
