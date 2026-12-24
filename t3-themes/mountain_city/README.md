# Mountain City

A river city at night, seen from a hillside, in muted coloured lights. Buttons, panels and sidebar stay neutral grey. Dark mode only. Web and desktop only.

![Mountain City, new thread](preview.png)

![Mountain City, in a chat](preview-chat.png)

## Install

1. Copy `mountain-city.json` and `mountain-city.png` into the themes folder on the machine running T3 Code:
   - Windows: `%USERPROFILE%\.t3\userdata\themes`
   - macOS / Linux: `~/.t3/userdata/themes`
2. In a T3 Code chat on that machine, with full access, send: `Set my T3 Code theme to mountain-city, dark mode`

Don't use the theme import in Settings. It takes only the `.json`, so the background is lost.

## Rebuild

Edit colours in the `.json` or the `mountain_city` scene in [`../scenes.py`](../scenes.py), then from this folder:

```
python ../build.py mountain-city.json . --scene mountain_city
```
