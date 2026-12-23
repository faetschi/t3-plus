# t3-themes

Themes for T3 Code. Each theme is a folder with its theme `.json` and the `.png` background that T3 Code loads for it.

## Drafts

| Theme | Scene | Look | Preview |
|---|---|---|---|
| [Crimson Eclipse](crimson-eclipse/) | `eclipse` | Solar eclipse, ember orange on near-black red | <img src="crimson-eclipse/preview.png" width="360" alt="Crimson Eclipse"> |
| [Aurora Fjord](aurora-fjord/) | `aurora` | Green to violet northern lights over ridges, dark teal | <img src="aurora-fjord/preview.png" width="360" alt="Aurora Fjord"> |
| [Synthwave Grid](synthwave-grid/) | `synthwave` | Striped sun and neon grid, pink on indigo | <img src="synthwave-grid/preview.png" width="360" alt="Synthwave Grid"> |
| [Moonlit Waves](moonlit-waves/) | `waves` | Woodblock-style sea under a cream moon, navy | <img src="moonlit-waves/preview.png" width="360" alt="Moonlit Waves"> |
| [Saturn Dusk](saturn-dusk/) | `saturn` | Ringed planet and nebula, peach and mint on plum | <img src="saturn-dusk/preview.png" width="360" alt="Saturn Dusk"> |
| [Topo Forest](topo-forest/) | `contours` | Map contour lines, lime on forest green | <img src="topo-forest/preview.png" width="360" alt="Topo Forest"> |
| [Paper Dunes](paper-dunes/) | `dunes` | Terracotta dunes on warm paper, light theme | <img src="paper-dunes/preview.png" width="360" alt="Paper Dunes"> |
| [Neon Harbor](neon-harbor/) | `city` | City windows at night, amber and cyan on midnight blue | <img src="neon-harbor/preview.png" width="360" alt="Neon Harbor"> |

Each one has a single appearance, dark unless noted. Install them like [JetBrains Horizon](jetbrains_horizon/#install), using the theme's own id.

## Make a background for any theme

```
pip install numpy pillow
python build.py THEME.json OUT_DIR [--scene NAME | --image PIC] [--id ID] [--name NAME] [--centre PCT] [--dot PX]
```

- `--scene` picks a scene from [`scenes.py`](scenes.py). The default is `horizon`, in white dots. The others have coloured dots and need a theme with one appearance and a hex `canvas` colour.
- With `--image` it dithers your picture. White on transparent works best.
- It writes `OUT_DIR/<id>.json` and `OUT_DIR/<id>.png`. Copy both into `~/.t3/userdata/themes` (Windows: `%USERPROFILE%\.t3\userdata\themes`).

Example:

```
python build.py my-theme.json out --image sunset.png --id my-theme --name "My Theme"
```

The input theme needs the usual T3 Code fields (`id`, `name`, `appearance`, `colors`). The script only adds `css`.
