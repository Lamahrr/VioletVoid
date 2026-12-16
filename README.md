<div align="center">

# V I O L E T V O I D

**A purple/black anime × gaming theme for KDE Plasma 6** — made on Bazzite, works on any Plasma 6 desktop.

Animated neon night-city wallpaper · neon clock · *Continue* card for your games (Steam, emulators, Lutris, Heroic) · Now Playing · subtle system HUD · violet cursor · "PRESS START" splash screen

![Desktop](screenshots/desktop.jpg)

<img src="screenshots/animated.gif" width="80%"><br>
<sub>the animated wallpaper: falling sakura petals, flickering neon signs, city windows switching on and off</sub>

</div>

## ✨ Features

| | |
|---|---|
| 🎨 **Color scheme** | Near-black with violet undertone, purple accent, pink-violet links — for Qt *and* GTK apps |
| 🌸 **Animated wallpaper** | *Neon Night* comes alive: sakura petals fall (amount + wind adjustable), neon signs flicker like a broken tube now and then, windows in the city switch on and off. Pauses automatically while a maximized or fullscreen window (e.g. a game) covers the desktop — costs ~1–2 % of one CPU core while visible |
| 🌃 **3 wallpapers** | *Neon Night* (anime city, moon, sakura, katakana signs), *Flow* (minimal light ribbon), *Retro* (synthwave grid) — all original & procedurally generated, 4K |
| 🕐 **Neon clock widget** | Big glowing time, blinking colon, date with Japanese weekday (火曜日) and a **DAY XP** bar that fills up over the day. Click to toggle seconds |
| ▶️ **Continue widget** | Your last played games with cover art and playtime — **Steam**, **emulators & other non-Steam games** you added to Steam (EmuDeck, Steam ROM Manager, …), **Lutris** and **Heroic** (Epic, GOG, Amazon). Hover → glow + play button, click → game launches in the right launcher |
| 🎵 **Now Playing widget** | Cover, title, artist, progress bar (click to seek), previous / play / next and little bouncing bars — works with Spotify, your browser and every MPRIS player. Dims when nothing plays |
| 📊 **System HUD** | CPU / GPU / VRAM / RAM + temperatures as thin bars. Stays at 45 % opacity, lights up on hover, turns pink/red when things get hot |
| 🎮 **Splash screen** | `V I O L E T V O I D` + blinking "PRESS START" + gradient loading bar |
| 📁 **Purple folders** | Papirus-Dark with violet folder icons — built as a tiny extra theme, Papirus itself is never touched. Any other Papirus folder color works too |
| 🖱️ **Violet cursor** | Rounded violet-gradient cursors with a dark rim (readable on light and dark backgrounds) — arrow, hand, text, resize, busy spinner and more |
| 💻 **Konsole profile** | Matching terminal colors, Fira Code, slight blur |
| 🌙 **fastfetch** | Crescent moon over a neon city as logo, violet keys, colored bars |
| 🌐 **Browser theme** | Brave / Chrome / Chromium theme: dark violet tabs and toolbar, Neon Night on the new tab page |
| 🎮 **Gaming Mode theme** | Decky CSS Loader theme for Steam Gaming Mode / Big Picture: clean, minimal and violet – frosted-glass stat chips and buttons, gradient play button, neon focus glow, Outfit font, dark void menus and a matching on-screen keyboard. Restyles the *Game Glance* plugin home screen too, if you use it |

**Everything is optional** — pick components in the installer, and switch widget features on/off in each widget's settings.

<p align="center">
  <img src="screenshots/clock.jpg" width="49%">
  <img src="screenshots/continue.jpg" width="30%">
  <img src="screenshots/hud.jpg" width="19%">
</p>
<p align="center">
  <img src="screenshots/nowplaying.jpg" width="38%">
  <img src="screenshots/cursors.jpg" width="60%">
</p>
<p align="center"><img src="screenshots/fastfetch.jpg" width="70%"></p>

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
./install.sh --all --wallpaper flow       # animated (default) | neonnight (static) | flow | retro
./install.sh --only icons --folders pink  # folder color: violet (default), magenta, pink, black, … or blue
./install.sh --list                       # show components
```

| Component | What it does |
|---|---|
| `colors` | Color scheme, purple accent, Breeze window decoration |
| `icons` | Papirus-Dark icons with **purple folders** (needs Papirus) |
| `cursor` | Violet mouse cursor |
| `konsole` | Konsole profile + colors |
| `fastfetch` | fastfetch config + logo (your own `config.jsonc` is not touched; on Bazzite the `fastfetch` alias is pointed at it) |
| `browser` | Brave/Chrome theme, copied to your *Downloads* folder (see below) |
| `decky` | Gaming Mode theme for Decky CSS Loader (see below) |
| `wallpaper` | Desktop + lock screen wallpaper (animated by default) |
| `splash` | Global theme + "PRESS START" splash screen |
| `clock` | Neon clock widget (top centre) |
| `continue` | *Continue* widget for your games (bottom left) |
| `hud` | System HUD widget (bottom right) |
| `nowplaying` | Now Playing widget (bottom centre) |

Widgets are placed automatically on your primary screen based on its size and your panels (plasmashell restarts once for ~3 s). Widgets you already placed keep their position when you re-run the installer.

**Browser theme:** browsers only allow themes from their store or loaded by hand, so this is one manual step — open `brave://extensions` (or `chrome://extensions`), switch on **Developer mode**, click **Load unpacked** and pick `~/Downloads/VioletVoid-browser-theme`. Keep that folder; the browser reads the theme from it. Themes don't show up in the extension list – you'll just see the new colors right away. (Flatpak browsers can only see your Downloads folder, that's why it lands there.)

**Gaming Mode theme:** needs [Decky Loader](https://decky.xyz) with the **CSS Loader** plugin. The installer copies the theme to `~/homebrew/themes/VioletVoid`; in Gaming Mode open *… › Decky › CSS Loader*, reload the themes and switch **VioletVoid** on. Options:

- **Game Glance Home** – if you use the *Game Glance* plugin (big game title, stat chips, play button and recent games on the home screen): *VioletVoid* (violet everywhere), *Game Art Colors* (keeps the color Game Glance picks from each game's art, VioletVoid style around it) or *Off*
- **Font** – Outfit on the home screen, Outfit everywhere, or Steam's own font
- **Accent** – Violet, Neon Pink, Lavender, Deep Purple or your own color
- **Neon Glow** – off / soft / strong
- **Void Menus**, **Keyboard** – dark violet Quick Access, Steam menu, settings, dialogs and keyboard
- **Home Background** – void gradient, Neon Night, Flow, Retro or off (with Game Glance it shows behind games without artwork)

Works next to themes that change the layout (e.g. Clean Gameview).

## ⚙️ Widget settings

Right-click a widget → **Configure…**

![Settings](screenshots/settings.jpg)

- **Clock:** seconds · 12/24 h · date line · Japanese weekday · DAY XP bar · glow strength
- **Continue:** Steam · non-Steam games/emulators in Steam · Lutris · Heroic (each on/off) · number of games (1–5) · titles · playtime · launcher badge · custom folders (native and Flatpak versions are auto-detected). Entries that exist in two launchers show up once; the game list is cached and only re-read when a launcher's data changes
- **Now Playing:** cover · buttons · progress bar · bouncing bars · hide or dim when nothing plays
- **HUD:** each row (CPU/GPU/VRAM/RAM) · temperatures · header · idle opacity · which GPU (`gpu0`, `gpu1`, …)

## 🌸 Animated wallpaper

Right-click the desktop → **Configure Desktop and Wallpaper…** → *VioletVoid Neon Night (animated)*: petals on/off, amount, wind, flickering neon, switching windows, pause when covered. Want the still image instead? `./install.sh --only wallpaper --wallpaper neonnight`.

The animation uses the same picture as the static wallpaper, split into layers. Rebuild them after changing the generator with `python3 wallpapers/build_animated.py`.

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
- Steam, Lutris and/or Heroic (optional — the Continue widget shows *NO LAUNCHER FOUND* otherwise)

## ↩️ Uninstall

```bash
./uninstall.sh           # restores your original look, removes the widgets
./uninstall.sh --purge   # …and deletes all installed VioletVoid files
```

Backups live in `~/.local/share/violetvoid/backups/`.

## 📦 KDE Store / single parts

`./build-packages.sh` builds `.plasmoid` files for each widget, the animated wallpaper plugin, the global theme, the color scheme, the cursors, the browser theme and a wallpaper zip into `dist/` — ready to install via *Get New Widgets → Install from file* or to upload to [store.kde.org](https://store.kde.org).

## 📄 License

Code: **GPL-2.0-or-later** ([LICENSE](LICENSE)) · Wallpapers & images: **CC BY-SA 4.0** ([LICENSE-ASSETS.md](LICENSE-ASSETS.md))
Game covers shown by the Continue widget come from your local Steam/Lutris/Heroic cache and are not part of this repo.

What changed in each version: [CHANGELOG.md](CHANGELOG.md)

Made with 💜 by **lamahr** · built with help from [Claude](https://claude.ai)
