"""Background scenes for build.py.

A scene takes x (0 to 1) and y (0 to 0.5, up from the bottom), both in pane widths, and returns:
  tone: dot density, 0 to 1
  ink:  dot colour as RGB 0 to 1, or None for white
Keep focal points near x = 0.15 or 0.85: the middle is dimmed for the chat.
"""
import numpy as np

RAND = np.random.default_rng(7).random((256, 256))


def noise(px, py):
    ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
    fx, fy = px - ix, py - iy
    u, v = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    r = lambda a, b: RAND[(iy + b) % 256, (ix + a) % 256]
    return (r(0, 0) * (1 - u) + r(1, 0) * u) * (1 - v) + (r(0, 1) * (1 - u) + r(1, 1) * u) * v


def fbm(px, py, octaves=4):
    total, amp, norm = 0, .5, 0
    for _ in range(octaves):
        total, norm = total + amp * noise(px, py), norm + amp
        px, py, amp = px * 2.03 + 17.1, py * 2.03 + 9.2, amp / 2
    return total / norm


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(t, *colours):
    """Blend evenly spaced hex colours by t in [0, 1]."""
    rgb = np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for c in colours])
    stops = np.linspace(0, 1, len(colours))
    return np.stack([np.interp(t, stops, rgb[:, k]) for k in range(3)], axis=-1)


def pick(mask, a, b):
    return np.where(mask[..., None], a, b)


def stars(x, y, count, floor=.2, seed=3):
    rng, out = np.random.default_rng(seed), np.zeros_like(x)
    h, w = x.shape
    for sx, sy, r in zip(rng.random(count), rng.uniform(floor, .46, count), rng.choice([1, 1, 2], count)):
        col, row = int(sx * w), int(h - sy * w)
        out[max(row - r, 0):row + r + 1, max(col - r, 0):col + r + 1] = 1
    return out


def horizon(x, y):
    """dithercn's Horizon plus a sun."""
    R, PEAK, SUN = 1.7, .16, .855
    e = np.hypot(x - .5, y - (PEAK - R)) - R          # signed distance from the horizon
    above, below = np.maximum(e, 0), np.maximum(-e, 0)
    dx = x - SUN
    warp = fbm(x * 5, y * 5)
    near = np.exp(-np.abs(dx) / .13)                  # light falls off along the horizon
    halo = (.16 + .30 * near) * np.exp(-above / (.034 + .022 * near)) * (.7 + .6 * warp)
    rim = np.exp(-np.abs(e) / .0024) * (.32 + 1.1 * near)
    clouds = fbm(x * 7 + 2 * warp, below * 34 + 1.5 * warp)
    land = (.08 + .62 * smooth(.45, .78, clouds)) * np.exp(-below / .10) * (.45 + .75 * near)
    streaks = smooth(.42, .72, fbm(x * 8 + warp, below * 110 + 2 * warp))
    beam = streaks * np.exp(-below / .030) * np.exp(-np.abs(dx - .05) / .10) * 1.9
    sun = 1.9 * np.exp(-((dx / .022) ** 2 + (e / .015) ** 2)) + .6 * np.exp(-np.hypot(dx, e * 1.3) / .030)
    return np.where(e > 0, halo, land + beam) + rim + sun, None


def aurora(x, y):
    tone, high = np.zeros_like(x), np.zeros_like(x)
    for i, (base, power) in enumerate([(.25, .55), (.19, 1.0)]):
        line = base + .045 * np.sin(x * 7 + i * 2.1) + .07 * (fbm(x * 3.5 + i * 9, x * 0 + i) - .5)
        up = y - line
        rays = .25 + 1.1 * smooth(.25, .8, fbm(x * 46 + 4 * i + up * 5, up * 2 + i * 7, 3))
        sides = .35 + .65 * smooth(.12, .40, np.abs(x - .5))
        band = np.where(up > 0, np.exp(-np.maximum(up, 0) / .075), np.exp(np.minimum(up, 0) / .007)) * rays * power * sides
        high = np.where(band > tone, np.clip(up / .16, 0, 1), high)
        tone = np.maximum(tone, band)
    tone = np.maximum(tone, stars(x, y, 50))
    ink = ramp(high, "#5dffb0", "#38e0d0", "#6d8dff", "#b07cff")
    for base, amp, freq, lit in [(.07, .15, 5, .30), (.005, .13, 8, .16)]:
        ridge = base + amp * fbm(x * freq + base * 90, x * 0 + 3, 6)
        depth = ridge - y
        snow = smooth(.50, .62, fbm(x * 30 + depth * 60, y * 22 + base * 50)) * np.exp(-np.maximum(depth, 0) / .05)
        body = lit * snow + .75 * np.exp(-np.maximum(depth, 0) / .0022)
        tone = np.where(depth > 0, body, tone)
        ink = pick(depth > 0, ramp(np.clip(depth / .08, 0, 1), "#bff5e6", "#3f9c97"), ink)
    return tone, ink


def saturn(x, y):
    dx, dy, r = x - .85, y - .235, .080
    d = np.hypot(dx, dy)
    c, s = np.cos(np.radians(-18)), np.sin(np.radians(-18))
    a, b = dx * c + dy * s, -dx * s + dy * c          # ring plane axes
    nz = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
    light = np.clip(-.62 * dx / r + .55 * dy / r + .56 * nz, 0, 1)
    bands = .80 + .28 * np.sin((b / r + .10 * a / r * a / r) * 17 + 1.5 * fbm(x * 12, y * 60))
    planet = .03 + 1.05 * light * bands
    q = np.hypot(a, b / .27) / r
    grooves = .55 + .45 * np.sin(q * 34) * np.sin(q * 11)
    ring = ((q > 1.32) & (q < 2.25) & ~((q > 1.84) & (q < 1.93))) * (.30 + .60 * grooves)
    ring = ring * (1 - .85 * ((d < r * 1.02) & (b > 0)))
    shadow = (a > 0) & (b > 0) & (a < r * 1.45)
    ring = np.where(shadow, ring * .35, ring)
    front = (ring > 0) & ((d > r) | (b < 0))
    warp = fbm(x * 4, y * 6)
    dust = .55 * smooth(.42, .80, fbm(x * 5 + 2 * warp, y * 11 + 2 * warp)) * np.exp(-np.maximum(y - .05, 0) / .07)
    tone = np.maximum(dust, stars(x, y, 70, .12))
    ink = ramp(np.clip(warp * 1.4 - .2, 0, 1), "#7a5cff", "#c86bd8", "#ff8fa8")
    tone, ink = np.where(d < r, planet, tone), pick(d < r, ramp(light, "#b8456f", "#ff8c78", "#ffd9a8"), ink)
    tone = np.where(front, ring, tone)
    ink = pick(front, ramp(np.clip((q - 1.3) / .95, 0, 1), "#ffe9c4", "#8ff0d0", "#5ac8c8"), ink)
    mx, my, mr = x - .13, y - .30, .020
    moon = np.hypot(mx, my) < mr
    lit = np.clip(.62 * mx / mr + .3 * my / mr + .6, 0, 1)
    return np.where(moon, lit, tone), pick(moon, ramp(lit, "#5ac8c8", "#d5fff0"), ink)


def contours(x, y, colours=("#1f8a5b", "#4fd07a", "#b9f25a", "#f6ff9a")):
    warp = fbm(x * 2.2, y * 2.2, 3)
    h = fbm(x * 3.4 + 1.3 * warp + 2, y * 3.4 + 1.1 * warp + 5, 3)
    gy, gx = np.gradient(h)
    slope = np.hypot(gx, gy) + 1e-6                   # per pixel, keeps lines one width
    level = h * 26
    off = np.abs((level + .5) % 1 - .5) / 26 / slope
    major = np.round(level) % 5 == 0
    line = np.where(major, off < 2.6, (off < 1.7) * .85)
    t = np.clip((h - .25) / .5, 0, 1)
    tone = np.maximum(line, .26 * smooth(.50, .95, t)) * smooth(.46, .22, y + .10 * (warp - .5))
    return tone, ramp(t, *colours)


def contours_blue(x, y):
    return contours(x, y, ("#2a5fc4", "#4a94f0", "#7cc8ff", "#d6f0ff"))


def dunes(x, y):
    d = np.hypot(x - .84, y - .33)
    disc = .30 + .30 * smooth(.285, .375, y)          # hazy sun, thinning towards the ground
    tone = np.where(d < .042, disc, .11 * np.exp(-np.maximum(d - .042, 0) / .045))
    ink = ramp(np.clip(d / .12, 0, 1), "#e89a63", "#e89a63", "#ecbc85")
    for i in range(5):                                # back to front
        base, amp, k = .225 - .043 * i, .030 + .010 * i, 5.4 - .55 * i
        wave = x * k + i * 2.3 + .5 * np.sin(x * 3 + i)
        crest = base + amp * np.sin(wave) + .4 * amp * np.sin(wave * 2.1 + i)
        depth = np.maximum(crest - y, 0)
        # each dune has a lee side that falls away from its ridge line
        face = smooth(-.012, .012, np.cos(wave - depth * 26 + .6) * .05)
        ripple = .5 + .5 * np.sin((depth * 1.0 + .012 * np.sin(x * 22 + i)) * 520 / (1 + .35 * i))
        shade = face * (.62 * np.exp(-depth / .09) + .06) + (1 - face) * (.05 + .20 * ripple ** 4 * np.exp(-depth / .10))
        shade = shade + .8 * np.exp(-depth / .0016)
        inside = y < crest
        tone = np.where(inside, shade, tone)
        ink = pick(inside, pick(face > .5, ramp(x * 0 + i / 4, "#d98a4e", "#b8552f", "#8c3526"),
                                ramp(x * 0 + i / 4, "#dda565", "#c9743c")), ink)
    return tone, ink


SCENES = {f.__name__: f for f in (horizon, aurora, saturn, contours, contours_blue, dunes)}
