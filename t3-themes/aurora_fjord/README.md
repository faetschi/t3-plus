# Aurora Fjord

Green to violet northern lights over dark ridges. Buttons, panels and sidebar stay neutral grey. Dark mode only. Web and desktop only.

![Aurora Fjord, new thread](preview.png)

![Aurora Fjord, in a chat](preview-chat.png)

## Install

1. Copy `aurora-fjord.json` and `aurora-fjord.png` into the themes folder on the machine running T3 Code:
   - Windows: `%USERPROFILE%\.t3\userdata\themes`
   - macOS / Linux: `~/.t3/userdata/themes`
2. In a T3 Code chat on that machine, with full access, send: `Set my T3 Code theme to aurora-fjord, dark mode`

Don't use the theme import in Settings. It takes only the `.json`, so the background is lost.

## Rebuild

Edit colours in the `.json` or the `aurora` scene in [`../scenes.py`](../scenes.py), then from this folder:

```
python ../build.py aurora-fjord.json . --scene aurora --centre 1
```
