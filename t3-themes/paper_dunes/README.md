# Paper Dunes

Terracotta desert dunes and a soft sun on warm paper. Light mode only. Web and desktop only.

![Paper Dunes, new thread](preview.png)

![Paper Dunes, in a chat](preview-chat.png)

## Install

1. Copy `paper-dunes.json` and `paper-dunes.png` into the themes folder on the machine running T3 Code:
   - Windows: `%USERPROFILE%\.t3\userdata\themes`
   - macOS / Linux: `~/.t3/userdata/themes`
2. In a T3 Code chat on that machine, with full access, send: `Set my T3 Code theme to paper-dunes, light mode`

Don't use the theme import in Settings. It takes only the `.json`, so the background is lost.

## Rebuild

Edit colours in the `.json` or the `dunes` scene in [`../scenes.py`](../scenes.py), then from this folder:

```
python ../build.py paper-dunes.json . --scene dunes
```
