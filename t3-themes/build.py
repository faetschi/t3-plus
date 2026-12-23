"""Give a T3 Code theme a dithered background.

    python build.py THEME.json OUT_DIR [--image PIC] [--id ID] [--name NAME]
                    [--centre PCT] [--dot PX]

Writes OUT_DIR/<id>.json (the theme with a new `css`) and OUT_DIR/<id>.png
(the background; T3 Code finds it by theme id). Copy both into
~/.t3/userdata/themes to use the theme.

Without --image it draws the horizon scene (dithercn's Horizon). With --image
it dithers that picture: brighter pixels get denser dots, so white on
transparent works best.

--centre  dots behind the chat column, percent. 0 hides them. Default 3.
--dot     dot grid in CSS pixels. Default 16.

Needs numpy and pillow.
"""
import argparse
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("theme", type=Path, help="theme JSON to build on")
ap.add_argument("out", type=Path, help="output folder")
ap.add_argument("--image", type=Path, help="picture to dither instead of the horizon")
ap.add_argument("--id", help="theme id (default: the input's id)")
ap.add_argument("--name", help="theme name (default: the input's name)")
ap.add_argument("--centre", type=float, default=3, help="dots behind the chat, percent")
ap.add_argument("--dot", type=int, default=16, help="dot grid in CSS px")
args = ap.parse_args()

W, H = 2400, 1200


def horizon():
    """Tone field in [0, 1], y up from the bottom, in units of pane width."""
    x, y = np.meshgrid((np.arange(W) + .5) / W, (H - np.arange(H) - .5) / W)
    rand = np.random.default_rng(7).random((256, 256))

    def noise(px, py):
        ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
        fx, fy = px - ix, py - iy
        u, v = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        r = lambda a, b: rand[(iy + b) % 256, (ix + a) % 256]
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
    tone = np.clip(tone * smooth(.5, .40, y), 0, 1)   # nothing reaches the top edge
    assert tone[0].max() < 1 / 255 and tone.max() == 1
    return tone


def picture(path):
    """Luminance times alpha, so transparent pixels stay empty."""
    im = Image.open(path).convert("RGBA")
    im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS)
    rgba = np.asarray(im, dtype=float) / 255
    return rgba[..., :3].mean(axis=2) * rgba[..., 3]


tone = horizon() if args.image is None else picture(args.image)
assert tone.min() >= 0 and tone.max() <= 1 and tone.max() > 0, "picture has no visible pixels"
art = Image.merge("LA", (Image.new("L", tone.shape[::-1], 255),
                         Image.fromarray((tone * 255).round().astype("uint8")))).convert("RGBA")


# Bayer 8x8 thresholds, as dithercn's BAYER_8: threshold = (rank + 0.5) / 64.
def rank(cx, cy):
    r = 0
    for bit in (1, 2, 4):
        bx, by = cx // bit % 2, cy // bit % 2
        r = r * 4 + 2 * ((bx + by) % 2) + by
    return r


ranks = [[rank(cx, cy) for cx in range(8)] for cy in range(8)]
assert sorted(sum(ranks, [])) == list(range(64))
tile = Image.fromarray(np.array([[round(255 * .985 * (1 - (r + .5) / 64)) for r in row] for row in ranks], "uint8"))
buf = io.BytesIO()
Image.merge("LA", (tile, Image.new("L", (8, 8), 128))).save(buf, "PNG")
tile_url = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

STARS = [(1, 45), (8.3, 44), (9.6, 43), (14.6, 44.3), (6, 50), (10.4, 52.5), (9.5, 59.5), (3, 62.5),
         (2.4, 64), (15.2, 64), (4, 71), (93.4, 44.2), (96, 44), (81.7, 52), (93.4, 55.8), (88, 36), (12, 31)]
layers = []
if args.image is None:
    layers += [f"radial-gradient(circle at {a}% {b}%, #fff 1.2px, #0000 1.3px)" for a, b in STARS]
layers += [f'url("{tile_url}") 0 0 / {args.dot}px {args.dot}px',
           "var(--theme-background-image) bottom / max(100%, 60rem) auto no-repeat",
           "#000"]
label = "horizon" if args.image is None else "picture"
css = f"""/* Dithered {label}, after dithercn (github.com/opencoredev/dithercn, Bayer 8x8). */
[data-workspace-area="conversation"] {{ isolation: isolate; }}
[data-workspace-area="conversation"]::before {{
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  /* stars, threshold tile at half opacity, tone; contrast() turns the sum into hard dots */
  background:
    {",\n    ".join(layers)};
  image-rendering: pixelated;
  filter: contrast(300);
  mix-blend-mode: screen;
  /* First layer: soft, round dimming behind the composer and messages. The rest: dots brighten with tone. */
  mask:
    radial-gradient(36rem 100% at 50% 100%, rgb(0 0 0 / {args.centre:g}%) 62%, rgb(0 0 0 / 22%) 78%, #000 104%) intersect,
    var(--theme-background-image) bottom / max(100%, 60rem) auto no-repeat,
    linear-gradient(rgb(0 0 0 / 45%) 0 0);
}}
:root:not(.dark) [data-workspace-area="conversation"]::before {{
  filter: contrast(300) invert(1);
  mix-blend-mode: multiply;
}}
"""

theme = json.loads(args.theme.read_text(encoding="utf8"))
theme["css"] = css
theme |= {key: value for key, value in (("id", args.id), ("name", args.name)) if value}
args.out.mkdir(parents=True, exist_ok=True)
art.save(args.out / f"{theme['id']}.png", optimize=True)
(args.out / f"{theme['id']}.json").write_text(json.dumps(theme, indent=2), encoding="utf8")
print(f"{theme['id']}: {art.width}x{art.height} png, {len(css)} chars of css")
