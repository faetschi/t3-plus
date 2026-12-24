# Paper Peaks

A snow-capped mountain above a sea of clouds, indigo and rose on cool paper. Buttons, panels and sidebar stay neutral grey. Light mode only. Web and desktop only.

![Paper Peaks, new thread](preview.png)

![Paper Peaks, in a chat](preview-chat.png)

## Install

1. Copy `paper-peaks.json` and `paper-peaks.png` into the themes folder on the machine running T3 Code:
   - Windows: `%USERPROFILE%\.t3\userdata\themes`
   - macOS / Linux: `~/.t3/userdata/themes`
2. In a T3 Code chat on that machine, with full access, send: `Set my T3 Code theme to paper-peaks, light mode`

Don't use the theme import in Settings. It takes only the `.json`, so the background is lost.

## Rebuild

Edit colours in the `.json` or the `peaks` scene in [`../scenes.py`](../scenes.py), then from this folder:

```
python ../build.py paper-peaks.json . --scene peaks
```
