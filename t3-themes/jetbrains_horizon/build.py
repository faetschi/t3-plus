"""Builds the JetBrains Horizon theme for T3 Code. Usage: build.py <base-theme.json> <out-dir>

Tone field: numpy port of dithercn's Horizon (domain-warped fbm, lit rim, glow) plus a sun.
Dither: dithercn's Bayer 8x8 thresholds, applied live by CSS so dots stay 2px at any window size.
"""
import base64, io, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ID = "jetbrains-horizon"
base, out = Path(sys.argv[1]), Path(sys.argv[2])

# --- tone field, in units of pane width, y up from the bottom ---
W, H = 2400, 1200
x, y = np.meshgrid((np.arange(W) + .5) / W, (H - np.arange(H) - .5) / W)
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

smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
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
tone = np.where(e > 0, halo, land + beam) + rim + sun
tone = np.clip(tone * smooth(.5, .40, y), 0, 1)   # nothing reaches the image's top edge
assert tone[0].max() < 1 / 255 and tone.max() == 1
alpha = Image.fromarray((tone * 255).round().astype("uint8"))
art = Image.merge("LA", (Image.new("L", (W, H), 255), alpha)).convert("RGBA")

# --- dithercn BAYER_8: threshold = (rank + 0.5) / 64, ink where tone > threshold ---
def rank(cx, cy, r=0):
    for bit in (1, 2, 4):
        bx, by = cx // bit % 2, cy // bit % 2
        r = r * 4 + 2 * ((bx + by) % 2) + by
    return r
ranks = [[rank(cx, cy) for cx in range(8)] for cy in range(8)]
assert sorted(sum(ranks, [])) == list(range(64))
# (tone + 1 - threshold) / 2 > 0.5 once drawn at half opacity; 0.985 keeps tone 0 clear of rounding
tile = Image.fromarray(np.array([[round(255 * .985 * (1 - (r + .5) / 64)) for r in row] for row in ranks], "uint8"))
buf = io.BytesIO()
Image.merge("LA", (tile, Image.new("L", (8, 8), 128))).save(buf, "PNG")
tile_url = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

STARS = [(1, 45), (8.3, 44), (9.6, 43), (14.6, 44.3), (6, 50), (10.4, 52.5), (9.5, 59.5), (3, 62.5),
         (2.4, 64), (15.2, 64), (4, 71), (93.4, 44.2), (96, 44), (81.7, 52), (93.4, 55.8), (88, 36), (12, 31)]
stars = ",\n    ".join(f"radial-gradient(circle at {a}% {b}%, #fff 1.2px, #0000 1.3px)" for a, b in STARS)

css = f"""/* Dithered horizon, after dithercn (github.com/opencoredev/dithercn, Bayer 8x8). */
[data-workspace-area="conversation"] {{ isolation: isolate; }}
[data-workspace-area="conversation"]::before {{
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  /* stars, threshold tile at half opacity, tone; contrast() turns the sum into hard dots */
  background:
    {stars},
    url("{tile_url}") 0 0 / 16px 16px,
    var(--theme-background-image) bottom / max(100%, 60rem) auto no-repeat,
    #000;
  image-rendering: pixelated;
  filter: contrast(300);
  mix-blend-mode: screen;
  /* First layer: soft, round dimming behind the composer and messages. The rest: dots brighten with tone. */
  mask:
    radial-gradient(36rem 100% at 50% 100%, rgb(0 0 0 / 3%) 62%, rgb(0 0 0 / 22%) 78%, #000 104%) intersect,
    var(--theme-background-image) bottom / max(100%, 60rem) auto no-repeat,
    linear-gradient(rgb(0 0 0 / 45%) 0 0);
}}
:root:not(.dark) [data-workspace-area="conversation"]::before {{
  filter: contrast(300) invert(1);
  mix-blend-mode: multiply;
}}
"""
theme = json.loads(base.read_text(encoding="utf8"))
theme.pop("collection", None)
theme |= {"id": ID, "name": "JetBrains Horizon", "css": css}
out.mkdir(exist_ok=True)
art.save(out / f"{ID}.png", optimize=True)
(out / f"{ID}.json").write_text(json.dumps(theme, indent=2), encoding="utf8")
print(len(css), (out / f"{ID}.png").stat().st_size)
