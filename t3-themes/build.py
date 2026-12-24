"""Give a T3 Code theme a dithered background.

    python build.py THEME.json OUT_DIR [--scene NAME | --image PIC] [--id ID]
                    [--name NAME] [--centre PCT] [--dot PX]

Writes OUT_DIR/<id>.json (the theme with a new `css`) and OUT_DIR/<id>.png
(the background; T3 Code finds it by theme id). Copy both into
~/.t3/userdata/themes to use the theme.

--scene picks a scene from scenes.py (default: horizon). Every scene but horizon
has coloured dots and needs a theme with one appearance and a hex `canvas` role.
--image dithers a picture instead: brighter pixels get denser dots, so white on
transparent works best.

--centre  dots behind the chat column, percent. 0 hides them. Default 3.
--dot     size of the 8x8 dot tile in CSS pixels. Default 16, which is 2px dots.

Needs numpy and pillow.
"""
import argparse
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from scenes import SCENES, TALL, smooth

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("theme", type=Path, help="theme JSON to build on")
ap.add_argument("out", type=Path, help="output folder")
source = ap.add_mutually_exclusive_group()
source.add_argument("--scene", choices=SCENES, default="horizon")
source.add_argument("--image", type=Path, help="picture to dither instead of a scene")
ap.add_argument("--id", help="theme id (default: the input's id)")
ap.add_argument("--name", help="theme name (default: the input's name)")
ap.add_argument("--centre", type=float, default=3, help="dots behind the chat, percent")
ap.add_argument("--dot", type=int, default=16, help="8x8 dot tile size in CSS px")
args = ap.parse_args()

W, H = 2400, 1200


def draw(scene):
    h = 1680 if scene in TALL else H
    x, y = np.meshgrid((np.arange(W) + .5) / W, (h - np.arange(h) - .5) / W)
    tone, ink = SCENES[scene](x, y)
    tone = np.clip(tone * smooth(h / W, h / W - .10, y), 0, 1)   # nothing reaches the top edge
    assert tone[0].max() < 1 / 255
    return tone, ink


def picture(path):
    """Luminance times alpha, so transparent pixels stay empty."""
    im = Image.open(path).convert("RGBA")
    im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS)
    rgba = np.asarray(im, dtype=float) / 255
    return rgba[..., :3].mean(axis=2) * rgba[..., 3]


theme = json.loads(args.theme.read_text(encoding="utf8"))
tone, ink = draw(args.scene) if args.image is None else (picture(args.image), None)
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
if args.image is None and ink is None:
    layers += [f"radial-gradient(circle at {a}% {b}%, #fff 1.2px, #0000 1.3px)" for a, b in STARS]
layers += [f'url("{tile_url}") 0 0 / {args.dot}px {args.dot}px',
           "var(--theme-background-image) bottom / max(100%, 60rem) auto no-repeat",
           "#000"]
label = args.scene if args.image is None else "picture"
background = ",\n    ".join(layers)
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
    {background};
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

if ink is not None:
    # ::before paints hard white dots (black on light themes). ::after then caps them at the ink colour:
    # darken/lighten leaves the canvas alone as long as no ink channel is on the wrong side of it.
    dark = theme["appearance"] == "dark"
    canvas = np.array([int(theme["colors"]["canvas"][i:i + 2], 16) / 255 for i in (1, 3, 5)])
    bright = (.55 + .45 * tone)[..., None]            # sparse dots are dimmer, as in horizon
    ink = canvas + (ink - canvas) * bright
    ink = np.maximum(ink, canvas) if dark else np.minimum(ink, canvas)
    buf = io.BytesIO()
    small = Image.fromarray((ink * 255).round().astype("uint8")).resize((W // 4, tone.shape[0] // 4), Image.BOX)
    small.save(buf, "WEBP", quality=80)
    ink_url = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
    reach = TALL.get(args.scene, "36rem 100%")
    veil = lambda pct: f"color-mix(in srgb, var(--background) {pct:g}%, transparent)"
    blend, cap, dots = ("screen", "darken", "contrast(300)") if dark else ("multiply", "lighten", "contrast(300) invert(1)")
    css = f"""/* Dithered {label}, after dithercn (github.com/opencoredev/dithercn, Bayer 8x8). */
[data-workspace-area="conversation"] {{ isolation: isolate; }}
[data-workspace-area="conversation"]::before,
[data-workspace-area="conversation"]::after {{
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  pointer-events: none;
}}
[data-workspace-area="conversation"]::before {{
  background:
    {background};
  image-rendering: pixelated;
  filter: {dots};
  mix-blend-mode: {blend};
}}
/* Ink colours under a soft veil of canvas colour: round behind the chat, fading out under the header. */
[data-workspace-area="conversation"]::after {{
  background:
    radial-gradient({reach} at 50% 100%, {veil(100 - args.centre)} 62%, {veil(78)} 78%, transparent 104%),
    linear-gradient(var(--background), transparent 7rem),
    url("{ink_url}") bottom / max(100%, 60rem) auto no-repeat,
    var(--background);
  mix-blend-mode: {cap};
}}
"""
    assert len(css) <= 100_000, "T3 Code rejects theme css over 100,000 characters"

theme["css"] = css
theme |= {key: value for key, value in (("id", args.id), ("name", args.name)) if value}
args.out.mkdir(parents=True, exist_ok=True)
art.save(args.out / f"{theme['id']}.png", optimize=True)
(args.out / f"{theme['id']}.json").write_text(json.dumps(theme, indent=2), encoding="utf8")
print(f"{theme['id']}: {art.width}x{art.height} png, {len(css)} chars of css")
