#!/usr/bin/env python3
"""
2026-12-25_render_dysmorph.py

Draft orbital render of Dysmorph (Orpheus and Eurydice System/Dysmorph.md),
standard library only. Gibbous view lit by Orpheus (K0 V, 5250 K).

Page-based choices
- Near-spherical body (flattening 0.0025 is invisible at this scale).
- Dense Xe-halide atmosphere: blue-grey to lavender cloud bands, CsI and
  metal-halide aerosol mottling, scattering haze at the limb.
- Night side: phosphorescent haze glowing over fission basins, and lightning
  in the thermal lightning fields above them.
- Lighting colour: 5250 K blackbody (same method as
  2026-12-25_render_star_disk.py).

Artistic (not calculated): cloud pattern, band count, glow colour and
strength, basin positions, lightning, exposure, starfield.

Output: images/Dysmorph_render_draft.png (vault root, two levels up).
"""

import math
import os
import random
import struct
import zlib

W = H = 800
CX = CY = (W - 1) / 2.0
R_PX = 300.0
T_STAR = 5250.0
EXPOSURE = 1.05

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "images", "Dysmorph_render_draft.png"))

rng = random.Random(1225)


# ---------- colour ----------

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
    c = 1.0 - math.exp(-max(c, 0.0))  # soft filmic shoulder
    s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return int(round(255 * min(max(s, 0.0), 1.0)))


# ---------- noise ----------

PERM = list(range(256))
rng.shuffle(PERM)
PERM += PERM
VAL = [rng.random() for _ in range(256)]


def vnoise(x, y, z):
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
    xf, yf, zf = x - xi, y - yi, z - zi
    u = xf * xf * (3 - 2 * xf)
    v = yf * yf * (3 - 2 * yf)
    w = zf * zf * (3 - 2 * zf)
    xi &= 255
    yi &= 255
    zi &= 255
    P = PERM
    a = P[xi] + yi
    b = P[xi + 1] + yi
    aa, ab = P[a] + zi, P[a + 1] + zi
    ba, bb = P[b] + zi, P[b + 1] + zi
    c000, c001 = VAL[P[aa]], VAL[P[aa + 1]]
    c010, c011 = VAL[P[ab]], VAL[P[ab + 1]]
    c100, c101 = VAL[P[ba]], VAL[P[ba + 1]]
    c110, c111 = VAL[P[bb]], VAL[P[bb + 1]]
    x00 = c000 + u * (c100 - c000)
    x10 = c010 + u * (c110 - c010)
    x01 = c001 + u * (c101 - c001)
    x11 = c011 + u * (c111 - c011)
    y0 = x00 + v * (x10 - x00)
    y1 = x01 + v * (x11 - x01)
    return y0 + w * (y1 - y0)


def fbm(x, y, z, octaves):
    total, amp, norm = 0.0, 0.5, 0.0
    for _ in range(octaves):
        total += amp * vnoise(x, y, z)
        norm += amp
        amp *= 0.5
        x, y, z = x * 2.03 + 17.1, y * 2.03 + 3.7, z * 2.03 + 9.3
    return total / norm


# ---------- helpers ----------

def norm3(x, y, z):
    m = math.sqrt(x * x + y * y + z * z)
    return x / m, y / m, z / m


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def smoothstep(e0, e1, v):
    t = clamp((v - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)


def lerp3(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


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


# ---------- scene ----------

def main():
    star = blackbody_linear_srgb(T_STAR)
    print("Orpheus light colour (linear, peak=1):", [round(c, 3) for c in star])

    L = norm3(-0.86, -0.28, 0.40)          # light from upper left, half phase
    axis = norm3(0.18, -0.97, 0.12)        # spin axis, slight tilt

    blue_grey = (0.20, 0.25, 0.36)
    lavender = (0.52, 0.42, 0.70)
    pale = (0.70, 0.66, 0.84)
    dark = (0.10, 0.09, 0.16)
    haze = (0.55, 0.50, 0.85)
    glow_col = (0.42, 0.40, 1.00)
    bg = (0.002, 0.003, 0.006)

    # fission basins: mostly on the visible night side, a few elsewhere
    basins = []
    while len(basins) < 7:
        n = norm3(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.15, 1))
        if n[0] * L[0] + n[1] * L[1] + n[2] * L[2] < -0.18:
            basins.append(n)
    for _ in range(4):
        basins.append(norm3(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))

    # lightning flecks clustered around night-side basins
    flecks = {}
    for b in basins[:7]:
        for _ in range(rng.randint(3, 9)):
            n = norm3(b[0] + rng.gauss(0, 0.06), b[1] + rng.gauss(0, 0.06), b[2] + rng.gauss(0, 0.06))
            if n[2] <= 0.05:
                continue
            if n[0] * L[0] + n[1] * L[1] + n[2] * L[2] > -0.05:
                continue
            px, py = int(round(CX + n[0] * R_PX)), int(round(CY + n[1] * R_PX))
            amp = 0.6 + 1.8 * rng.random() ** 2
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    k = (px + ox, py + oy)
                    flecks[k] = flecks.get(k, 0.0) + amp * (1.0 if ox == oy == 0 else 0.18)

    field = {}
    for _ in range(260):
        x, y = rng.randrange(W), rng.randrange(H)
        if math.hypot(x - CX, y - CY) < R_PX + 25:
            continue
        field[(x, y)] = field.get((x, y), 0.0) + 0.04 + 0.5 * rng.random() ** 3

    Lxy = norm3(L[0], L[1], 1e-9)
    buf = bytearray(W * H * 3)
    i = 0
    for y in range(H):
        dyp = y - CY
        for x in range(W):
            dxp = x - CX
            rp = math.sqrt(dxp * dxp + dyp * dyp)
            cover = clamp(R_PX - rp + 0.5)

            planet = (0.0, 0.0, 0.0)
            if cover > 0.0:
                nx, ny = dxp / R_PX, dyp / R_PX
                r2 = nx * nx + ny * ny
                if r2 > 1.0:
                    s = 1.0 / math.sqrt(r2)
                    nx, ny, r2 = nx * s, ny * s, 1.0
                nz = math.sqrt(1.0 - r2)
                ndl = nx * L[0] + ny * L[1] + nz * L[2]
                lat = nx * axis[0] + ny * axis[1] + nz * axis[2]

                wv = fbm(nx * 2.2 + 5.0, ny * 2.2, nz * 2.2, 3)
                band = 0.5 + 0.5 * math.sin(lat * 10.0 + (wv - 0.5) * 6.0)
                c = fbm(nx * 4.0 + wv * 1.8, ny * 4.0 + wv * 1.1, nz * 4.0, 5)

                base = lerp3(blue_grey, lavender, band)
                base = lerp3(base, dark, smoothstep(0.52, 0.75, c) * 0.7)
                base = lerp3(base, pale, smoothstep(0.40, 0.22, c) * 0.5)

                day = clamp((ndl + 0.18) / 1.18) ** 1.4
                rim = (1.0 - nz) ** 2.2
                rim_lit = clamp((ndl + 0.30) / 1.30)

                night = 1.0 - smoothstep(-0.08, 0.12, ndl)
                gsum = 0.0
                for b in basins:
                    cosang = nx * b[0] + ny * b[1] + nz * b[2]
                    if cosang > 0.97:
                        gsum += math.exp(-(1.0 - cosang) / 0.0045)
                glow = gsum * (0.35 + 1.1 * c) * night * 0.55

                fl = flecks.get((x, y), 0.0) * night

                planet = tuple(
                    EXPOSURE * (base[k] * star[k] * day + haze[k] * star[k] * rim * rim_lit * 0.55)
                    + glow_col[k] * glow + (0.85 + 0.05 * k) * fl
                    for k in range(3)
                )

            outside = list(bg)
            d = rp - R_PX
            if d > -0.5:
                ux, uy = dxp / max(rp, 1e-9), dyp / max(rp, 1e-9)
                facing = clamp(0.25 + 0.75 * (ux * Lxy[0] + uy * Lxy[1]))
                atm = math.exp(-max(d, 0.0) / 5.0) * 0.55 * facing
                for k in range(3):
                    outside[k] += EXPOSURE * haze[k] * star[k] * atm
            sf = field.get((x, y), 0.0)

            for k in range(3):
                v = cover * planet[k] + (1.0 - cover) * (outside[k] + sf)
                buf[i] = to_srgb8(v)
                i += 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_png(OUT, W, H, bytes(buf))
    print("Wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
