<div align="center">

# V I O L E T V O I D

**A purple/black anime × gaming theme for KDE Plasma 6** — made on Bazzite, works on any Plasma 6 desktop.

Neon night-city wallpaper · animated neon clock · *Continue* card for your Steam & Lutris games · subtle system HUD · "PRESS START" splash screen

![Desktop](screenshots/desktop.jpg)

</div>

## ✨ Features

| | |
|---|---|
| 🎨 **Color scheme** | Near-black with violet undertone, purple accent, pink-violet links — for Qt *and* GTK apps |
| 🌃 **3 wallpapers** | *Neon Night* (anime city, moon, sakura, katakana signs), *Flow* (minimal light ribbon), *Retro* (synthwave grid) — all original & procedurally generated, 4K |
| 🕐 **Neon clock widget** | Big glowing time, blinking colon, date with Japanese weekday (火曜日) and a **DAY XP** bar that fills up over the day. Click to toggle seconds |
| ▶️ **Continue widget** | Your last played **Steam and Lutris** games with cover art and playtime. Hover → glow + play button, click → game launches in the right launcher |
| 📊 **System HUD** | CPU / GPU / VRAM / RAM + temperatures as thin bars. Stays at 45 % opacity, lights up on hover, turns pink/red when things get hot |
| 🎮 **Splash screen** | `V I O L E T V O I D` + blinking "PRESS START" + gradient loading bar |
| 📁 **Purple folders** | Papirus-Dark with violet folder icons — built as a tiny extra theme, Papirus itself is never touched. Any other Papirus folder color works too |
| 💻 **Konsole profile** | Matching terminal colors, Fira Code, slight blur |

**Everything is optional** — pick components in the installer, and switch widget features on/off in each widget's settings.

<p align="center">
  <img src="screenshots/clock.jpg" width="49%">
  <img src="screenshots/continue.jpg" width="30%">
  <img src="screenshots/hud.jpg" width="19%">
</p>

<p align="center"><img src="screenshots/folders.jpg" width="70%"></p>

## 🚀 Install

```bash
git clone https://github.com/Lamahrr/VioletVoid.git
cd VioletVoid
./install.sh
```

The installer asks for every component (`[Y/n]`) and which wallpaper you want. A backup of your current look is made automatically.

### Installer options

```bash
./install.sh --all                        # everything, no questions
./install.sh --only colors,wallpaper      # just these
./install.sh --without hud,konsole        # everything except these
./install.sh --all --wallpaper flow       # neonnight (default) | flow | retro
./install.sh --only icons --folders pink  # folder color: violet (default), magenta, pink, black, … or blue
./install.sh --list                       # show components
```

| Component | What it does |
|---|---|
| `colors` | Color scheme, purple accent, Breeze window decoration |
| `icons` | Papirus-Dark icons with **purple folders** (needs Papirus) |
| `konsole` | Konsole profile + colors |
| `wallpaper` | Desktop + lock screen wallpaper |
| `splash` | Global theme + "PRESS START" splash screen |
| `clock` | Neon clock widget (top centre) |
| `continue` | *Continue* widget for Steam & Lutris (bottom left) |
| `hud` | System HUD widget (bottom right) |

Widgets are placed automatically based on your screen and panel sizes (plasmashell restarts once for ~3 s). Widgets you already placed keep their position when you re-run the installer.

## ⚙️ Widget settings

Right-click a widget → **Configure…**

![Settings](screenshots/settings.jpg)

- **Clock:** seconds · 12/24 h · date line · Japanese weekday · DAY XP bar · glow strength
- **Continue:** Steam and/or Lutris · number of games (1–5) · titles · playtime · launcher badge · custom Steam/Lutris folders (native and Flatpak versions are auto-detected). Lutris entries that are just imported Steam games are skipped, so nothing shows up twice
- **HUD:** each row (CPU/GPU/VRAM/RAM) · temperatures · header · idle opacity · which GPU (`gpu0`, `gpu1`, …)

## 🖼️ Wallpapers

![Wallpapers](screenshots/wallpapers.jpg)

All wallpapers are rendered from code — tweak colors, text or layout and regenerate in any resolution:

```bash
python3 wallpapers/generate_neonnight.py 2560 1440 my-wallpaper.png
python3 wallpapers/generate_flow.py      3840 2160 flow.png
python3 wallpapers/generate_retro.py     1920 1080 retro.png
```

(needs `python3-pillow`)

## 📋 Requirements

- KDE Plasma **6** (tested on Plasma 6.8 / Bazzite)
- `python3` (Continue widget)
- Recommended: fonts **Fira Code** and **Noto Sans CJK JP**, icon theme **Papirus** — the installer tells you if something is missing
- Steam and/or Lutris (optional — the Continue widget shows *NO LAUNCHER FOUND* otherwise)

## ↩️ Uninstall

```bash
./uninstall.sh           # restores your original look, removes the widgets
./uninstall.sh --purge   # …and deletes all installed VioletVoid files
```

Backups live in `~/.local/share/violetvoid/backups/`.

## 📦 KDE Store / single parts

`./build-packages.sh` builds `.plasmoid` files for each widget, the global theme, the color scheme and a wallpaper zip into `dist/` — ready to install via *Get New Widgets → Install from file* or to upload to [store.kde.org](https://store.kde.org).

## 📄 License

Code: **GPL-2.0-or-later** ([LICENSE](LICENSE)) · Wallpapers & images: **CC BY-SA 4.0** ([LICENSE-ASSETS.md](LICENSE-ASSETS.md))
Game covers shown by the Continue widget come from your local Steam/Lutris cache and are not part of this repo.

Made with 💜 by **lamahr** · built with help from [Claude](https://claude.ai)
