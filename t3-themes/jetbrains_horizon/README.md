# JetBrains Horizon

JetBrains New UI colours with a dithered horizon behind the chat, dark and light. Web and desktop only.

<img width="1654" height="909" alt="image" src="https://github.com/user-attachments/assets/345b1f50-878f-444a-b39b-1852ed3d9c2e" />

## Files

- `jetbrains-horizon.json`: the theme
- `jetbrains-horizon.png`: the background T3 Code loads for it
- `build.py`: made both files from the JetBrains base theme

## Install

1. Copy both files into the themes folder on the machine running T3 Code:
   - Windows: `%USERPROFILE%\.t3\userdata\themes`
   - macOS / Linux: `~/.t3/userdata/themes`
2. In a T3 Code chat on that machine, with full access, send: `Set my T3 Code theme to jetbrains-horizon, dark mode`
3. If the background is missing, reload the window.

Don't use the theme import in Settings. It takes only the `.json`, so the background is lost.

## Change it

Rebuild with [`../build.py`](../build.py) from this theme's own `.json`:

```
python ../build.py jetbrains-horizon.json out --centre 5 --dot 24
```

- `--centre`: dots behind the chat, percent. 0 hides them. Default 3.
- `--dot`: size of the 8x8 dot tile in CSS pixels. Default 16, which is 2px dots.

Then copy the two files from `out/` into the themes folder.

## Remove

Switch to another theme, then delete the two files.

## Credits

Dither pattern and horizon based on [dithercn](https://github.com/opencoredev/dithercn). Colours from the JetBrains New UI Color Theme Extended (Open VSX `fogio.jetbrains-color-theme`).
