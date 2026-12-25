#!/usr/bin/env python3
"""
2026-12-25_render_life_on_magnum.py

Draft artistic scene for Life on Magnum (Methuselan System/Life on Magnum.md).
Standard library only. An image-generation tool was unavailable, so this is a
procedural illustration, not a calculated view.

Page-based choices
- Soft, hazy orange-red light from Methuselah (current BD epoch, ~4,000 K).
- Thick atmosphere, 90% ocean, rare island margins.
- Photic zone: modular planimals and gigantic radially symmetric Radionauts
  with photosynthetic fronds and sails, not bilateral fish or whales.
- Reef-like sessile colonies on the seafloor.

Artistic (not calculated): composition, creature shapes, colours, haze,
exposure. No surface detail is claimed as observed.

Output: images/Life_on_Magnum_biosphere_draft.png
"""

import math
import os
import random
import struct
import zlib

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Life_on_Magnum_biosphere_draft.png"))
rng = random.Random(20261225 + 13)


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


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c0, c1, t):
    return tuple(lerp(c0[k], c1[k], t) for k in range(3))


def add(buf, x, y, col, alpha):
    if x < 0 or y < 0 or x >= W or y >= H or alpha <= 0:
        return
    i = (y * W + x) * 3
    for k in range(3):
        buf[i + k] = to_srgb8(
            (buf[i + k] / 255.0) * (1 - alpha) + col[k] * alpha
        )


def disk(buf, cx, cy, r, col, alpha=1.0, squash=1.0):
    x0 = max(0, int(cx - r - 1))
    x1 = min(W - 1, int(cx + r + 1))
    y0 = max(0, int(cy - r * squash - 1))
    y1 = min(H - 1, int(cy + r * squash + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / r
            dy = (y - cy) / (r * squash)
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.05:
                edge = 1.0 if d < 0.92 else max(0.0, (1.05 - d) / 0.13)
                add(buf, x, y, col, alpha * edge)


def frond(buf, x0, y0, ang, length, width, col, alpha):
    steps = int(length)
    for s in range(steps):
        t = s / max(steps, 1)
        x = x0 + math.cos(ang) * s
        y = y0 + math.sin(ang) * s * 0.85
        w = width * (1.0 - 0.7 * t)
        disk(buf, x, y, max(w, 1.2), col, alpha * (1.0 - 0.35 * t), squash=0.55)


def radionaut(buf, cx, cy, scale, n, body, sail, alpha):
    disk(buf, cx, cy, 18 * scale, body, alpha, squash=0.72)
    disk(buf, cx, cy - 4 * scale, 10 * scale, mix(body, sail, 0.35), alpha * 0.9, squash=0.6)
    for i in range(n):
        ang = -math.pi / 2 + (i - (n - 1) / 2) * (math.pi / (n + 1))
        frond(buf, cx, cy - 6 * scale, ang, 42 * scale, 5.5 * scale, sail, alpha)
        # lower grazing fronds
        ang2 = math.pi / 2 + (i - (n - 1) / 2) * 0.35
        frond(buf, cx, cy + 8 * scale, ang2, 18 * scale, 3.2 * scale, mix(sail, body, 0.4), alpha * 0.75)


def planimal(buf, cx, cy, scale, col, alpha):
    disk(buf, cx, cy, 7 * scale, col, alpha, squash=0.8)
    for i in range(5):
        ang = i * 1.25 + 0.4
        frond(buf, cx, cy, ang, 14 * scale, 2.2 * scale, mix(col, (0.55, 0.22, 0.12), 0.4), alpha * 0.8)


def main():
    buf = bytearray(W * H * 3)
    horizon = 250

    sky_top = (0.18, 0.10, 0.08)
    sky_h = (0.72, 0.38, 0.18)
    water_top = (0.08, 0.22, 0.28)
    water_deep = (0.02, 0.06, 0.10)
    seafloor = (0.08, 0.07, 0.06)

    for y in range(H):
        for x in range(W):
            if y < horizon:
                t = y / horizon
                col = mix(sky_top, sky_h, t ** 0.85)
                # soft sun glow, low and left of centre
                dx = (x - 420) / 280.0
                dy = (y - 150) / 160.0
                glow = math.exp(-(dx * dx + dy * dy))
                col = mix(col, (0.95, 0.55, 0.22), 0.45 * glow)
                # haze bands
                haze = 0.08 * math.sin(y * 0.04 + x * 0.002)
                col = tuple(min(1.0, c + haze) for c in col)
            else:
                t = (y - horizon) / (H - horizon)
                col = mix(water_top, water_deep, t ** 0.7)
                # surface glitter
                if y < horizon + 18:
                    spark = 0.15 * math.exp(-((y - horizon) / 8.0) ** 2) * (0.5 + 0.5 * math.sin(x * 0.2))
                    col = mix(col, sky_h, spark)
                # depth haze toward horizon
                col = mix(col, water_top, 0.35 * math.exp(-(y - horizon) / 90.0))
            i = (y * W + x) * 3
            buf[i] = to_srgb8(col[0])
            buf[i + 1] = to_srgb8(col[1])
            buf[i + 2] = to_srgb8(col[2])

    # distant island silhouettes on the horizon
    for base, width, height in ((180, 90, 28), (310, 50, 16), (980, 120, 34)):
        for x in range(base, base + width):
            u = (x - base) / width
            ridge = height * math.sin(math.pi * u) ** 1.2
            for y in range(int(horizon - ridge), horizon + 2):
                add(buf, x, y, (0.12, 0.08, 0.07), 0.85)

    # seafloor ridge and reef colonies
    for x in range(W):
        ridge = 620 + 18 * math.sin(x * 0.01) + 10 * math.sin(x * 0.027)
        for y in range(int(ridge), H):
            add(buf, x, y, seafloor, 0.92)
        if 80 < x < 1200 and rng.random() < 0.08:
            disk(buf, x, ridge - 4, rng.uniform(4, 11), (0.28, 0.18, 0.10), 0.7, squash=0.7)

    # soft light shafts
    for k in range(5):
        x0 = 340 + k * 140
        for y in range(horizon, 640):
            t = (y - horizon) / 390.0
            xc = x0 + t * 30
            for dx in range(-18, 19):
                fall = math.exp(-(dx / 8.0) ** 2)
                add(buf, int(xc + dx), y, (0.90, 0.50, 0.22), 0.07 * fall * (1 - t))

    # Radionauts: hexaradial and octaradial
    radionaut(buf, 430, 430, 2.4, 6, (0.22, 0.28, 0.18), (0.55, 0.28, 0.12), 0.92)
    radionaut(buf, 820, 390, 1.7, 8, (0.18, 0.24, 0.22), (0.48, 0.32, 0.14), 0.88)
    radionaut(buf, 640, 520, 1.2, 6, (0.16, 0.20, 0.16), (0.40, 0.24, 0.12), 0.75)

    # smaller planimals
    for _ in range(18):
        planimal(buf, rng.uniform(80, 1200), rng.uniform(300, 580),
                 rng.uniform(0.7, 1.4), (0.35, 0.32, 0.16), 0.7)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_png(OUT, W, H, bytes(buf))
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
