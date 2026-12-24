# Topo Forest

Map contour lines, lime on forest green. Buttons, panels and sidebar stay neutral grey. Dark mode only. Web and desktop only.

![Topo Forest, new thread](preview.png)

![Topo Forest, in a chat](preview-chat.png)

## Install

1. Copy `topo-forest.json` and `topo-forest.png` into the themes folder on the machine running T3 Code:
   - Windows: `%USERPROFILE%\.t3\userdata\themes`
   - macOS / Linux: `~/.t3/userdata/themes`
2. In a T3 Code chat on that machine, with full access, send: `Set my T3 Code theme to topo-forest, dark mode`

Don't use the theme import in Settings. It takes only the `.json`, so the background is lost.

## Rebuild

Edit colours in the `.json` or the `contours` scene in [`../scenes.py`](../scenes.py), then from this folder:

```
python ../build.py topo-forest.json . --scene contours
```
