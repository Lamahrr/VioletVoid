# Changelog

## v1.3.5

- **Continue:** covers for newer Steam games too – Steam keeps their art under a different address, so v1.3.4 still left some of them blank. Continue now asks Steam's store for the right address

## v1.3.4

- **Continue:** Steam games no longer show up without a cover. Steam only keeps cover art for games it has displayed in your library, and newer Steam versions name it differently – Continue now also finds those covers, and if none is on disk it fetches the official one from Steam once and keeps it in `~/.cache/violetvoid/covers/` (reported on Reddit – thanks!)

## v1.3.3

- **Full experience:** VioletVoid now has a Gaming Mode half – [VioletVoid for Decky](https://github.com/Lamahrr/VioletVoid-Decky) (separate repo, for Decky Loader + CSS Loader). README points to it, and the installer mentions it when it finds Decky Loader

## v1.3.2

- Animated wallpaper: the 'pause while a window covers the desktop' check could get stuck and keep the animation paused even on an empty desktop – it now re-checks the window list on every change

## v1.3.1

- Browser theme: images are PNG now – Chromium/Brave refused to load the theme with JPGs ("Could not load theme"), so nothing happened

## v1.3 – it's alive 🌸

- **Animated wallpaper** (new default): Neon Night with falling sakura petals, flickering neon signs and city windows that switch on and off. Petal amount and wind are adjustable, every effect can be switched off, and it pauses while a maximized/fullscreen window covers the desktop
- **Continue** now also shows
  - **non-Steam games** you added to Steam – emulators via EmuDeck / Steam ROM Manager, other launchers, … (with your SteamGridDB covers)
  - **Heroic** games (Epic, GOG, Amazon) – native and Flatpak
  - the game list is cached and only re-read when a launcher's data changes
- New **Now Playing** widget (Spotify, browser, any MPRIS player)
- New **violet mouse cursor**
- New **fastfetch** config with a crescent-moon logo
- New **Brave/Chrome theme**
- Installer: widgets go to the **primary screen** on multi-monitor setups; new components `cursor`, `fastfetch`, `browser`, `nowplaying`; `uninstall.sh --purge` removes everything new as well
- Automatic checks on GitHub (shellcheck, JSON, a test for the Continue game scanner, package build)

## v1.2 – purple folders

- Papirus-Dark with **violet folders** by default, any Papirus folder color via `--folders`

## v1.1 – Lutris

- Continue widget supports **Lutris** (Steam imports are skipped so nothing shows up twice)

## v1.0

- Color scheme, Neon Night / Flow / Retro wallpapers, neon clock, Continue (Steam), system HUD, PRESS START splash screen, Konsole profile, installer with optional components
