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


def dune_layers(x, y, count=5):
    """Back to front: inside mask, depth under the crest, lee face (0 to 1) and wind ripples (0 to 1)."""
    for i in range(count):
        base, amp, k = .225 - .043 * i, .030 + .010 * i, 5.4 - .55 * i
        wave = x * k + i * 2.3 + .5 * np.sin(x * 3 + i)
        crest = base + amp * np.sin(wave) + .4 * amp * np.sin(wave * 2.1 + i)
        depth = np.maximum(crest - y, 0)
        face = smooth(-.012, .012, np.cos(wave - depth * 26 + .6) * .05)
        ripple = .5 + .5 * np.sin((depth + .012 * np.sin(x * 22 + i)) * 520 / (1 + .35 * i))
        yield i, y < crest, depth, face, ripple


def dunes(x, y):
    dx, dy = x - .84, y - .33
    d = np.hypot(dx, dy)
    disc = .42 + .32 * smooth(.285, .375, y)          # hazy sun, thinning towards the ground
    beams = smooth(.35, .95, np.cos(np.arctan2(dy, dx) * 14 + .5)) * smooth(.050, .062, d) * np.exp(-d / .075)
    tone = np.where(d < .044, disc, .15 * np.exp(-np.maximum(d - .044, 0) / .045) + .32 * beams)
    ink = ramp(np.clip(d / .14, 0, 1), "#e68a4e", "#e68a4e", "#ebb274")
    for i, inside, depth, face, ripple in dune_layers(x, y):
        shade = face * (.62 * np.exp(-depth / .09) + .06) + (1 - face) * (.05 + .20 * ripple ** 4 * np.exp(-depth / .10))
        shade = shade + .8 * np.exp(-depth / .0016)
        tone = np.where(inside, shade, tone)
        ink = pick(inside, pick(face > .5, ramp(x * 0 + i / 4, "#d98a4e", "#b8552f", "#8c3526"),
                                ramp(x * 0 + i / 4, "#dda565", "#c9743c")), ink)
    return tone, ink


def desert_eclipse(x, y):
    dx, dy, r = x - .85, y - .335, .062
    d, ang = np.hypot(dx, dy), np.arctan2(dy, dx)
    out = np.maximum(d - r, 0)
    rays = fbm(np.cos(ang) * 4 + 9, np.sin(ang) * 4 + 9 + d * 3)
    corona = np.exp(-out / (.010 + .060 * smooth(.35, .75, rays))) * (.45 + .6 * rays) + np.exp(-out / .0022)
    bead = 2 * np.exp(-np.hypot(dx + r * .73, dy - r * .73) / .009)
    near = np.exp(-np.abs(dx) / .30)
    wisps = smooth(.45, .80, fbm(x * 4 + y * 6, y * 34, 3))
    dust = (.22 + .20 * near + .24 * wisps) * np.exp(-np.maximum(y - .22, 0) / .045)
    tone = np.where(d > r - .002, np.maximum(corona + bead, dust) + stars(x, y, 40, .30), 0)
    ink = ramp(np.clip(tone, 0, 1), "#a8402a", "#e8682f", "#ffb067", "#fff0d2")
    for i, inside, depth, face, ripple in dune_layers(x, y):
        lit = (1 - face) * (.62 + .40 * ripple ** 3) * np.exp(-depth / .060) + face * .30 * np.exp(-depth / .025)
        shade = lit * (.62 + .60 * near) + (.55 + .5 * near) * np.exp(-depth / .0022)
        tone = np.where(inside, shade, tone)
        ink = pick(inside, ramp(np.clip(shade * 1.1, 0, 1), "#9a4a2c", "#d9793f", "#ffc182"), ink)
    return tone, ink


def mountain_city(x, y):
    """Looking down from a hillside onto a river city stacked up its slopes."""
    rng = np.random.default_rng(11)
    w = x.shape[1]
    side = smooth(.10, .42, np.abs(x[0] - .5))
    shore = .045 + .055 * smooth(.58, .80, x)
    glow = (.10 + .30 * side) * np.exp(-np.maximum(y - .20, 0) / .055) * (.5 + .9 * fbm(x * 4, y * 9))
    tone = np.maximum(glow, stars(x, y, 30, .36))
    ink = ramp(np.clip((y - .12) / .22, 0, 1), "#c98a78", "#8f74a8", "#5a78a8")
    lights = ("#e8a650", "#e8708a", "#4fc4bc", "#6f98f0", "#b07ae0", "#ecd08c", "#5fc48a")
    layers = [(.190, .012, .026, .15, .20, 9, 12, 0.), (.130, .020, .036, .17, 0., 12, 16, .30),
              (.070, .028, .048, .13, 0., 16, 20, .34)]
    turn = 0
    for base, lo, hi, height, body, px, py, chance in layers:
        left = -.005
        while left < 1:
            width = rng.uniform(lo, hi)
            c0, c1 = max(int(left * w), 0), min(int((left + width) * w), w)
            left += width + rng.choice([.001, .003, .010])
            if c1 - c0 < 14:
                continue
            mid = (c0 + c1) // 2
            ground = base + .025 * np.sin(mid / w * 9 + base * 40)
            top = ground + height * rng.uniform(.25, 1) * (.35 + .75 * side[mid])
            cols = np.arange(c1 - c0)
            edge = np.minimum(cols, cols[::-1])
            crown = rng.integers(4)                   # flat, stepped, spired or slanted roof
            roof = np.full(len(cols), top)
            if crown == 1:
                roof -= np.where(edge < len(cols) * .22, .012, 0)
            elif crown == 2:
                roof += np.where(np.abs(cols - len(cols) // 2) < 2, .018, 0)
            elif crown == 3:
                roof -= cols / len(cols) * .012
            s = np.s_[:, c0:c1]
            rows = np.floor((roof - y[s]) * w).astype(int)
            inside = rows >= 0
            lit = rng.random((300, 60)) < chance
            on = lit[np.clip(rows // py, 0, 299), np.clip(cols // px, 0, 59)[None, :]]
            face = on & (rows % py > py - px * .75) & (cols % px > px * .35)[None, :] & (rows > 8)
            sign = rng.random()                       # a few towers carry light strips
            strip = np.zeros_like(face)
            if body:
                sign = 1
            elif sign < .28:
                strip = np.broadcast_to((edge < 4)[None, :], face.shape) & (rows < 190)
            elif sign < .50:
                strip = (rows > 3) & (rows < 72) & (rows % 14 < 6) & (edge > 5)[None, :]
            shade = np.maximum.reduce([face * .95, strip * .92, (rows < 4) * (.35 if body else .62), body * np.exp(-np.maximum(rows, 0) / 260)])
            tone[s] = np.where(inside, shade, tone[s])
            turn += 1
            colour = ramp(np.array(0.), lights[turn * 3 % len(lights)])
            ink[s] = pick(inside, colour, ink[s])
        fog = (.10 + .14 * fbm(x * 6, y * 20)) * np.exp(-np.abs(y - base + .02) / .018) * (.3 + .7 * side)
        ink = pick(fog > tone, ramp(np.clip(y * 5, 0, 1), "#7f7f9c", "#a8808c"), ink)
        tone = np.maximum(tone, fog)
    # river: each column carries the average light above it, broken up by ripples
    water, band = y < shore, (y > shore) & (y < shore + .13)
    column = (tone * band).sum(0) / band.sum(0)
    tint = (ink * (tone * band)[..., None]).sum(0) / np.maximum((tone * band).sum(0), 1e-6)[:, None]
    ripple = smooth(.40, .64, fbm(x * 16, y * 200, 2))
    river = np.clip(column * 2.6 - .10, 0, .8) * ripple * smooth(-.02, .06, y + .10 - shore) + .5 * np.exp(-(shore - y) / .0014)
    tone, ink = np.where(water, river, tone), pick(water, tint[None], ink)
    # suspension bridge on the right
    deck, t0, t1 = .058, .745, .955
    span = np.clip((x - t0) / (t1 - t0), 0, 1)
    sag = .010 + .052 * (2 * span - 1) ** 2
    cable = np.where((x > t0) & (x < t1), deck + sag, deck + .062 - np.minimum(np.abs(x - t0), np.abs(x - t1)) * .75)
    on_bridge = x > .665
    lines = on_bridge & ((np.abs(y - cable) < .0008) & (y > deck) | (np.abs(y - deck) < .0016))
    hangers = on_bridge & (y > deck) & (y < cable) & ((x * w).astype(int) % 16 < 2)
    towers = ((np.abs(x - t0) < .0022) | (np.abs(x - t1) < .0022)) & (y < deck + .066) & (y > deck - .030)
    bridge = lines | towers
    tone = np.where(bridge, .95, np.where(hangers, .45, tone))
    ink = pick(bridge | hangers, ramp(x * 0, "#e0b070"), ink)
    # dark wooded slope and a lit pavilion in the foreground
    ridge = .165 * smooth(.34, -.04, x) + .018 * fbm(x * 40, x * 0 + 2, 5) - .014
    slope = y < ridge
    leaves = .55 * np.exp(-np.maximum(ridge - y, 0) / .0018)
    tone, ink = np.where(slope, leaves, tone), pick(slope, ramp(x * 0, "#5f7f86"), ink)
    for n in range(9):                                # lanterns along the path down
        lamp = np.hypot(x - .135 - .016 * n, y - .048 + .0052 * n + .003 * np.sin(n * 1.7))
        tone = np.maximum(tone, np.where(lamp < .0019, .95, .28 * np.exp(-lamp / .003) * (lamp < .009)))
        ink = pick(lamp < .009, ramp(x * 0, "#e8a55a"), ink)
    px, floor = x - .085, .050
    for lift, half in ((0, .036), (.0215, .023)):
        h = y - floor - lift
        body = (np.abs(px) < half * .72) & (h > 0) & (h < .0125)
        posts = np.abs((px / half * 3.2 + .5) % 1 - .5) < .13
        out = np.minimum(np.abs(px) / half, 1)
        eave = .0115 + .009 * (1 - out) ** 1.6 + .003 * out ** 6  # upturned corners
        roof = (np.abs(px) < half) & (h < eave) & (h > eave - .0045)
        tone = np.where(body, np.where(posts, 0, .72), tone)
        ink = pick(body, ramp(x * 0, "#e8a55a"), ink)
        tone = np.where(roof, .55, tone)
        ink = pick(roof, ramp(x * 0, "#c97a5a"), ink)
    grey = ink.mean(-1, keepdims=True)
    return tone, grey + (ink - grey) * .90            # muted, so the chat stays the focus


def pines(x, y):
    rng = np.random.default_rng(5)
    h, w = x.shape
    d = np.hypot(x - .85, y - .385)
    mist = fbm(x * 3 + 2 * fbm(x * 4, y * 8), y * 12)
    tone = np.where(d < .034, .62 + .3 * fbm(x * 45, y * 45), .26 * np.exp(-np.maximum(d - .034, 0) / .05))
    tone = np.maximum(tone, .30 * smooth(.40, .75, mist) * np.exp(-np.abs(y - .28) / .05))
    ink = ramp(np.clip(d / .12, 0, 1), "#e9eee6", "#a9bcbc")
    sizes = (.060, .100, .165, .250)
    for i, size in enumerate(sizes):                  # back to front, each tree lit from the moon's side
        ridge = (.235, .170, .090, -.005)[i] + .030 * (fbm(x[0] * 4 + i * 7, x[0] * 0 + i, 3) - .5)
        ridge = ridge + .040 * smooth(.18, .48, np.abs(x[0] - .5))
        depth = np.maximum(ridge[None, :] - y, 0)
        ground = y < ridge[None, :]
        tone = np.where(ground, .02, tone)
        shade = ramp(np.array(i / 3), "#7f9a9a", "#9db8b2", "#c3d6cc")
        ink = pick(ground, shade, ink)
        at = -size * .1
        while at < 1 + size * .1:
            tall = size * rng.uniform(.45, 1)
            foot = ridge[int(np.clip(at, 0, .9999) * w)] - .012
            c0, c1 = (int(np.clip(at + k * tall, 0, 1) * w) for k in (-.25, .25))
            r0, r1 = max(int(h - (foot + tall) * w), 0), min(int(h - foot * w), h)
            t = (1 - (y[r0:r1, :1] - foot) / tall).clip(0, 1)  # 0 at the tip, 1 at the foot
            tier = (t ** .8 * 9) % 1                   # drooping branch tiers
            half = .004 + .19 * t * (.40 + .60 * tier)
            u = (x[r0:r1, c0:c1] - at) / tall / half   # -1 to 1 across the branches
            tree = np.abs(u) < 1
            light = (.18, .30, .52, .90)[i] * (.15 + .85 * tier ** 1.5) * (.35 + .65 * smooth(-.8, .9, u))
            tone[r0:r1, c0:c1] = np.where(tree, light, tone[r0:r1, c0:c1])
            ink[r0:r1, c0:c1] = pick(tree, shade, ink[r0:r1, c0:c1])
            at += tall * rng.uniform(.22, .60)
        fog = (.24, .17, .09, 0)[i] * (.2 + 1.3 * mist) * np.exp(-np.abs(y - ridge[None, :] + .006) / (.16 * size))
        ink = pick(fog > tone, ramp(x * 0, "#a9bcbc"), ink)
        tone = np.maximum(tone, fog)
    return tone, ink


def peaks(x, y):
    """Light theme: tone is darkness."""
    rng = np.random.default_rng(4)
    d = np.hypot(x - .15, y - .36)
    tone = np.where(d < .036, .34 + .20 * smooth(.32, .40, y), .10 * np.exp(-np.maximum(d - .036, 0) / .04))
    ink = ramp(x * 0, "#d98f9c")
    for cx, top, spread, dark in ((.03, .285, .10, .36), (.22, .255, .09, .30), (.40, .225, .12, .22), (.62, .235, .10, .28), (.84, .375, .150, .95)):
        dx = x - cx
        crag = .016 * (fbm(x * 26 + cx * 30, x * 0 + cx * 9, 5) - .5)
        ridge = np.minimum(.03 + (top - .03) * np.exp(-np.abs(dx) / spread), top - .022 + .012 * fbm(x * 60, x * 0)) + crag
        depth = np.maximum(ridge - y, 0)
        gully = fbm(dx / (.25 + depth * 6) * 14 + 40, depth * 7 + cx * 9, 4)
        shade = smooth(-.03, .03, dx + .05 * (gully - .5))  # light from the left
        snow = depth < .030 + .075 * gully
        rock = dark * (.62 + .45 * shade) * (.60 + .65 * gully) * np.exp(-depth / .16)
        cap = (.03 + .26 * shade * smooth(.35, .65, gully)) if top > .3 else rock
        inside = y < ridge
        tone = np.where(inside, np.where(snow, cap, rock) + dark * np.exp(-depth / .0024), tone)
        ink = pick(inside, ramp(np.clip(depth / .22, 0, 1), "#46528f", "#6673ad", "#a99bc4"), ink)
    for i in range(5):                                # sea of clouds, back to front
        base = .150 - .034 * i + .012 * np.sin(x * 6 + i * 2)
        top = base - .01
        at = -.03
        while at < 1.03:
            r = rng.uniform(.014, .030) * (1 + .22 * i)
            at += r * rng.uniform(.7, 1.6)
            top = np.maximum(top, base + np.sqrt(np.clip(r * r - (x - at) ** 2, 0, None)) * .85)
        depth = np.maximum(top - y, 0)
        puff = smooth(.40, .75, fbm(x * 12 + i * 5, y * 24 + i))
        shade = .80 * np.exp(-depth / .0024) + (.08 + .42 * puff) * smooth(.004, .030, depth) * np.exp(-depth / .06)
        inside = y < top
        tone = np.where(inside, shade, tone)
        ink = pick(inside, ramp(np.clip(i / 4 + .5 * puff - .2, 0, 1), "#d796a4", "#b78fb4", "#7f88bd"), ink)
    return tone, ink


SCENES = {f.__name__: f for f in (horizon, aurora, saturn, contours, contours_blue, dunes, desert_eclipse,
                                  mountain_city, pines, peaks)}
