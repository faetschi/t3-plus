# t3-themes

Themes for T3 Code. Each theme is a folder with its theme `.json` and the `.png` background that T3 Code loads for it.

## Themes

| Theme | Look | Preview |
|---|---|---|
| [JetBrains Horizon](jetbrains_horizon/) | JetBrains New UI colours with a dithered horizon, dark and light. | [Screenshot](jetbrains_horizon/) |
| [Aurora Fjord](aurora_fjord/) | Green to violet northern lights over dark ridges. | <img src="aurora_fjord/preview.png" width="360" alt="Aurora Fjord"> |
| [Topo Forest](topo_forest/) | Map contour lines, lime on forest green. | <img src="topo_forest/preview.png" width="360" alt="Topo Forest"> |
| [Topo Midnight](topo_midnight/) | Map contour lines, ice blue on midnight blue. | <img src="topo_midnight/preview.png" width="360" alt="Topo Midnight"> |
| [Crimson Eclipse](crimson_eclipse/) | A solar eclipse over wind-blown desert dunes. | <img src="crimson_eclipse/preview.png" width="360" alt="Crimson Eclipse"> |
| [Mountain City](mountain_city/) | A river city at night, seen from a hillside, in muted coloured lights. | <img src="mountain_city/preview.png" width="360" alt="Mountain City"> |
| [Paper Dunes](paper_dunes/) | Terracotta desert dunes and a soft sun on warm paper. Light theme. | <img src="paper_dunes/preview.png" width="360" alt="Paper Dunes"> |
| [Paper Peaks](paper_peaks/) | A snow-capped mountain above a sea of clouds, indigo and rose on cool paper. Light theme. | <img src="paper_peaks/preview.png" width="360" alt="Paper Peaks"> |

Previews are screenshots from T3 Code. Each theme's folder also shows it in a chat.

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

The input theme needs the usual T3 Code fields (`id`, `name`, `appearance`, `colors`). The script only adds `css`. Set the `error` and `warning` colours too (`error`, `errorForeground`, `errorSurface` and the same three for `warning`). T3 Code fills in missing ones from its pink T3 Chat theme, so red buttons can look grey.
