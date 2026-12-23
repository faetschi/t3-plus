# t3-themes

Themes for T3 Code. Each theme is a folder with its theme `.json` and the `.png` background that T3 Code loads for it.

## Make a background for any theme

```
pip install numpy pillow
python build.py THEME.json OUT_DIR [--image PIC] [--id ID] [--name NAME] [--centre PCT] [--dot PX]
```

- Without `--image` it draws the horizon scene.
- With `--image` it dithers your picture. White on transparent works best.
- It writes `OUT_DIR/<id>.json` and `OUT_DIR/<id>.png`. Copy both into `~/.t3/userdata/themes` (Windows: `%USERPROFILE%\.t3\userdata\themes`).

Example:

```
python build.py my-theme.json out --image sunset.png --id my-theme --name "My Theme"
```

The input theme needs the usual T3 Code fields (`id`, `name`, `appearance`, `colors`). The script only adds `css`.
