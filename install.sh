#!/usr/bin/env bash
# VioletVoid – purple/black anime-gaming theme for KDE Plasma 6 (made on Bazzite)
# https://github.com/Lamahrr/VioletVoid
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
D="$HOME/.local/share"
STATE="$D/violetvoid"
ALL=(colors icons cursor konsole fastfetch browser decky wallpaper splash clock continue hud nowplaying)
declare -A DESC=(
  [colors]="Color scheme + purple accent + window decoration"
  [icons]="Papirus-Dark icons with purple folders (needs Papirus)"
  [cursor]="Violet mouse cursor"
  [konsole]="Konsole terminal profile"
  [fastfetch]="fastfetch config with VioletVoid logo (keeps an existing config)"
  [browser]="Brave/Chrome theme (you load it once in the browser)"
  [decky]="Steam Gaming Mode theme for Decky CSS Loader (needs Decky)"
  [wallpaper]="Wallpaper for desktop + lock screen (animated Neon Night)"
  [splash]="Global theme + 'PRESS START' splash screen"
  [clock]="Widget: neon clock (top centre)"
  [continue]="Widget: 'Continue' – recent games (Steam, emulators, Lutris, Heroic)"
  [hud]="Widget: subtle system HUD (CPU/GPU/RAM)"
  [nowplaying]="Widget: Now Playing (Spotify, browser, any player)"
)
WALLPAPER="animated"
FOLDERS="violet"
YES=0; SELECTED=(); EXCLUDE=(); RESTART=1

c() { printf '\e[38;2;192;132;252m%s\e[0m' "$*"; }
info() { echo "$(c '==>') $*"; }
warn() { echo -e "\e[33m  ! $*\e[0m"; }

usage() {
  cat <<EOF
$(c VioletVoid) installer

Usage: ./install.sh [options]

  (no options)            interactive – asks for every component
  -a, --all               install everything
  -o, --only a,b,c        install only these components
  -x, --without a,b,c     install everything except these
  -w, --wallpaper NAME    animated (default: Neon Night with falling petals and
                          flickering neon) | neonnight (static) | flow | retro
  -f, --folders COLOR     folder color for the icons: violet (default), magenta,
                          pink, black, indigo, … or blue (= plain Papirus-Dark)
  -y, --yes               don't ask, use defaults / given options
      --no-restart        don't restart plasmashell (widgets appear after re-login)
  -l, --list              list components
  -h, --help              this help

Components: ${ALL[*]}
Undo everything with ./uninstall.sh
EOF
}

list() { for k in "${ALL[@]}"; do printf '  %-10s %s\n' "$k" "${DESC[$k]}"; done; }
split() { tr ',' ' ' <<<"$1"; }

while [ $# -gt 0 ]; do
  case "$1" in
    -a|--all) SELECTED=("${ALL[@]}"); YES=1 ;;
    -o|--only) read -ra SELECTED <<<"$(split "$2")"; YES=1; shift ;;
    -x|--without) read -ra EXCLUDE <<<"$(split "$2")"; YES=1; shift ;;
    -w|--wallpaper) WALLPAPER="${2,,}"; shift ;;
    -f|--folders) FOLDERS="${2,,}"; shift ;;
    -y|--yes) YES=1 ;;
    --no-restart) RESTART=0 ;;
    -l|--list) list; exit 0 ;;
    -h|--help) usage; exit 0 ;;
    --no-apply) exit 0 ;;   # legacy flag, ignored
    *) echo "unknown option: $1"; usage; exit 1 ;;
  esac
  shift
done
case "$WALLPAPER" in animated|neonnight|flow|retro) ;; *) echo "unknown wallpaper: $WALLPAPER"; exit 1 ;; esac
for k in "${SELECTED[@]:-}" "${EXCLUDE[@]:-}"; do
  [ -z "$k" ] || [[ " ${ALL[*]} " == *" $k "* ]] || { echo "unknown component: $k"; list; exit 1; }
done

# ---------- requirements
for b in kwriteconfig6 kreadconfig6 plasma-apply-colorscheme kpackagetool6 plasma-apply-wallpaperimage; do
  command -v "$b" >/dev/null || { echo "Missing $b – VioletVoid needs KDE Plasma 6."; exit 1; }
done
has_font() { fc-list : family 2>/dev/null | grep -i "^$1" >/dev/null; }
has_icons() { for d in /usr/share/icons "$HOME/.local/share/icons" "$HOME/.icons"; do [ -d "$d/Papirus-Dark" ] && [ -d "$d/Papirus" ] && return 0; done; return 1; }

# ---------- choose components
want=()
if [ ${#SELECTED[@]} -gt 0 ]; then
  want=("${SELECTED[@]}")
elif [ $YES -eq 1 ] || [ ! -t 0 ]; then
  want=("${ALL[@]}")
else
  echo; echo "  $(c 'V I O L E T V O I D')  – choose what to install"; echo
  for k in "${ALL[@]}"; do
    read -rp "  $(printf '%-50s' "${DESC[$k]}") [Y/n] " a
    [[ "${a,,}" == n* ]] || want+=("$k")
  done
  if [[ " ${want[*]} " == *" wallpaper "* || " ${want[*]} " == *" splash "* ]]; then
    echo; read -rp "  Wallpaper: [1] Neon Night animated  [2] Neon Night static  [3] Flow  [4] Retro grid  > " a
    case "$a" in 2) WALLPAPER=neonnight ;; 3) WALLPAPER=flow ;; 4) WALLPAPER=retro ;; *) WALLPAPER=animated ;; esac
  fi
  if [[ " ${want[*]} " == *" icons "* ]] && has_icons; then
    read -rp "  Folder color: violet, magenta, pink, black, indigo, blue (original) … [violet] > " a
    FOLDERS="${a,,}"; FOLDERS="${FOLDERS:-violet}"
  fi
  echo
fi
for x in "${EXCLUDE[@]:-}"; do want=("${want[@]/$x}"); done
on() { [[ " ${want[*]} " == *" $1 "* ]]; }
[ -n "$(echo "${want[@]:-}" | tr -d ' ')" ] || { echo "Nothing selected."; exit 0; }

# ---------- backup (the very first one is kept as 'latest' = your original look)
BK="$STATE/backups/backup-$(date +%Y%m%d-%H%M%S)"
info "Backing up your current config to $BK"
mkdir -p "$BK"
for f in kdeglobals kwinrc breezerc plasmarc ksplashrc konsolerc kscreenlockerrc kcminputrc plasma-org.kde.plasma.desktop-appletsrc; do
  [ -f "$HOME/.config/$f" ] && cp -a "$HOME/.config/$f" "$BK/"
done
grep -m1 '^Image=' "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc" 2>/dev/null | cut -d= -f2- > "$BK/wallpaper.txt" || true
kreadconfig6 --file kdeglobals --group Icons --key Theme > "$BK/icons.txt" || true
[ -e "$STATE/backups/latest" ] || ln -sfn "$BK" "$STATE/backups/latest"

# ---------- files
info "Installing files"
mkdir -p "$D/color-schemes" "$D/konsole" "$D/plasma/look-and-feel" "$D/wallpapers"
cp "$HERE/colors/VioletVoid.colors" "$D/color-schemes/"
for W in NeonNight Flow Retro; do
  id="VioletVoid-$W"; mkdir -p "$D/wallpapers/$id/contents/images"
  cp "$HERE/wallpapers/$W.jpg" "$D/wallpapers/$id/contents/images/3840x2160.jpg"
  printf '{ "KPlugin": { "Id": "%s", "Name": "VioletVoid %s", "Authors": [{ "Name": "lamahr" }], "License": "CC-BY-SA-4.0" } }\n' "$id" "$W" \
    > "$D/wallpapers/$id/metadata.json"
done
rm -rf "$D/plasma/look-and-feel/VioletVoid"
cp -r "$HERE/look-and-feel/VioletVoid" "$D/plasma/look-and-feel/"
WPNAME=$(case $WALLPAPER in flow) echo Flow;; retro) echo Retro;; *) echo NeonNight;; esac)
if command -v magick >/dev/null; then
  magick "$HERE/wallpapers/$WPNAME.jpg" -resize 2560x1440 -quality 90 "$D/plasma/look-and-feel/VioletVoid/contents/splash/images/background.jpg"
fi
cp "$HERE/konsole/VioletVoid.colorscheme" "$HERE/konsole/VioletVoid.profile" "$D/konsole/"
for PL in "$HERE"/plasmoids/*/; do
  kpackagetool6 -t Plasma/Applet -u "$PL" >/dev/null 2>&1 || kpackagetool6 -t Plasma/Applet -i "$PL" >/dev/null
done
for PL in "$HERE"/wallpaper-plugins/*/; do
  kpackagetool6 -t Plasma/Wallpaper -u "$PL" >/dev/null 2>&1 || kpackagetool6 -t Plasma/Wallpaper -i "$PL" >/dev/null
done

# ---------- apply
if on colors; then
  info "Color scheme"
  kwriteconfig6 --file kdeglobals --group General --key AccentColor "168,85,247"
  kwriteconfig6 --file kdeglobals --group General --key LastUsedCustomAccentColor "168,85,247"
  kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
  plasma-apply-colorscheme VioletVoid >/dev/null
  plasma-apply-desktoptheme default >/dev/null 2>&1 || true
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
  kwriteconfig6 --file breezerc --group Common --key OutlineIntensity OutlineMedium
fi
if on icons; then
  if has_icons; then
    ERR=$(mktemp)
    if ICON_THEME=$("$HERE/icons/papirus-folders.sh" "$FOLDERS" 2>"$ERR"); then
      info "Icons: $ICON_THEME"
    else
      warn "$(cat "$ERR") – using plain Papirus-Dark"; ICON_THEME=Papirus-Dark
    fi
    rm -f "$ERR"
    /usr/libexec/plasma-changeicons "$ICON_THEME" 2>/dev/null || kwriteconfig6 --file kdeglobals --group Icons --key Theme "$ICON_THEME"
  else
    warn "Papirus icon theme not found – skipped (install papirus-icon-theme and re-run with --only icons)"
  fi
fi
if on cursor; then
  info "Mouse cursor"
  for dir in "$HOME/.icons" "$D/icons"; do   # ~/.icons for Plasma, ~/.local/share/icons for Flatpak apps
    mkdir -p "$dir"; rm -rf "$dir/VioletVoid-cursors"; cp -a "$HERE/cursors/VioletVoid-cursors" "$dir/"
  done
  plasma-apply-cursortheme VioletVoid-cursors >/dev/null 2>&1 || kwriteconfig6 --file kcminputrc --group Mouse --key cursorTheme VioletVoid-cursors
fi
if on fastfetch; then
  info "fastfetch: ~/.config/fastfetch/violetvoid.jsonc"
  FF="$HOME/.config/fastfetch"; mkdir -p "$FF"
  cp "$HERE/fastfetch/logo.txt" "$FF/violetvoid-logo.txt"
  cp "$HERE/fastfetch/config.jsonc" "$FF/violetvoid.jsonc"
  # distros like Bazzite alias 'fastfetch' to their own config – point it at ours (marked block, removed by uninstall.sh)
  for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
    [ -f "$rc" ] || continue
    sed -i '/# >>> VioletVoid fastfetch >>>/,/# <<< VioletVoid fastfetch <<</d' "$rc"
    printf '%s
' '# >>> VioletVoid fastfetch >>>' "alias fastfetch='/usr/bin/env fastfetch -c ~/.config/fastfetch/violetvoid.jsonc'" '# <<< VioletVoid fastfetch <<<' >> "$rc"
  done
  echo "    open a new terminal and run: fastfetch"
fi
if on browser; then
  # Flatpak browsers can only read the Downloads folder, so the theme lives there
  DL=$(xdg-user-dir DOWNLOAD 2>/dev/null || echo "$HOME/Downloads"); [ -d "$DL" ] || DL="$HOME/Downloads"
  rm -rf "$DL/VioletVoid-browser-theme"; mkdir -p "$DL"; cp -r "$HERE/browser-theme" "$DL/VioletVoid-browser-theme"
  info "Browser theme copied to $DL/VioletVoid-browser-theme"
  echo "    Brave/Chrome: open brave://extensions (or chrome://extensions) › Developer mode ON ›"
  echo "    'Load unpacked' › pick that folder. Keep the folder – the browser reads the theme from it."
fi
if on decky; then
  DECKY="$HOME/homebrew/themes"
  if [ -d "$DECKY" ]; then
    rm -rf "$DECKY/VioletVoid"; cp -r "$HERE/decky-theme/VioletVoid" "$DECKY/VioletVoid"
    info "Decky theme copied to $DECKY/VioletVoid"
    echo "    Gaming Mode: ... › Decky › CSS Loader › reload themes, then switch VioletVoid on."
  else
    warn "Decky Loader / CSS Loader not found ($DECKY) – skipped the Gaming Mode theme"
  fi
fi
if on konsole; then
  info "Konsole profile"
  kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile VioletVoid.profile
fi
if on splash; then
  info "Global theme + splash screen"
  kwriteconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage VioletVoid
  kwriteconfig6 --file ksplashrc --group KSplash --key Theme VioletVoid
  kwriteconfig6 --file ksplashrc --group KSplash --key Engine KSplashQML
fi
if on wallpaper; then
  if [ "$WALLPAPER" = animated ]; then
    info "Wallpaper: Neon Night (animated) – right-click desktop › Configure Desktop to tune petals & flicker"
    dbus-send --session --print-reply --dest=org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript \
      string:'var d = desktops(); for (var i = 0; i < d.length; i++) d[i].wallpaperPlugin = "org.violetvoid.neonnight";' >/dev/null 2>&1 \
      || warn "Could not talk to plasmashell – pick 'VioletVoid Neon Night (animated)' in Configure Desktop"
  else
    info "Wallpaper: $WPNAME"
    plasma-apply-wallpaperimage "$D/wallpapers/VioletVoid-$WPNAME" >/dev/null || true
  fi
  kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General \
    --key Image "file://$D/wallpapers/VioletVoid-$WPNAME"
fi
dbus-send --session --type=signal /KWin org.kde.KWin.reloadConfig 2>/dev/null || true

# ---------- widgets: add the ones that are missing, keep positions of existing ones
W_LIST=(); for w in clock continue hud nowplaying; do on $w && W_LIST+=($w); done
if [ ${#W_LIST[@]} -gt 0 ]; then
  info "Widgets: ${W_LIST[*]}"
  JS='
var want = ['"$(printf '"%s",' "${W_LIST[@]}")"'];
// the primary screen is screen 0 in Plasma 6 – put the widgets there, not on a random monitor
var ds = desktops(), d = ds[0];
for (var i = 0; i < ds.length; i++) if (ds[i].screen === 0) { d = ds[i]; break; }
var g = screenGeometry(d.screen);
var top = 0, bottom = 0, left = 0, right = 0, ps = panels();
for (var i = 0; i < ps.length; i++) {
  if (ps[i].screen !== d.screen) continue;
  var t = ps[i].height + 16;
  if (ps[i].location === "top") top += t; else if (ps[i].location === "bottom") bottom += t;
  else if (ps[i].location === "left") left += t; else if (ps[i].location === "right") right += t;
}
var aw = g.width - left - right, ah = g.height - top - bottom, m = 48;
var geo = {
  clock:    [Math.round(g.width / 2 - left - 360), 24, 720, 288],
  "continue": [m, ah - m - 336, 464, 336],
  hud:      [aw - m - 272, ah - m - 144, 272, 144],
  nowplaying: [Math.round(aw / 2 - 220), ah - m - 132, 440, 132]
};
var key = "ItemGeometries-" + g.width + "x" + g.height;
d.currentConfigGroup = [];
var cur = d.readConfig(key, "") || "";
var added = 0;
for (var k = 0; k < want.length; k++) {
  var id = "org.violetvoid." + want[k];
  if (d.widgets(id).length) continue;
  var w = d.addWidget(id);
  cur += "Applet-" + w.id + ":" + geo[want[k]].join(",") + ",0;";
  added++;
}
print(d.id + "|" + g.width + "x" + g.height + "|" + added + "|" + cur);'
  RES=$(dbus-send --session --print-reply --dest=org.kde.plasmashell /PlasmaShell \
        org.kde.PlasmaShell.evaluateScript string:"$JS" 2>/dev/null | sed -n 's/^ *string "\(.*\)"$/\1/p' || true)
  if [ -z "$RES" ]; then
    warn "Could not talk to plasmashell – add the widgets via right-click › Add Widgets › 'VioletVoid'"
  else
    IFS='|' read -r CID SIZE ADDED GEO <<<"$RES"
    if [ "$ADDED" != "0" ]; then
      if [ $RESTART -eq 1 ]; then
        info "Placing widgets (plasmashell restarts for ~3 s)"
        sleep 1
        systemctl --user stop plasma-plasmashell
        kwriteconfig6 --file plasma-org.kde.plasma.desktop-appletsrc --group Containments --group "$CID" --key "ItemGeometries-$SIZE" "$GEO"
        kwriteconfig6 --file plasma-org.kde.plasma.desktop-appletsrc --group Containments --group "$CID" --key ItemGeometriesHorizontal "$GEO"
        systemctl --user start plasma-plasmashell
      else
        warn "Widgets added; drag them where you like (or re-run without --no-restart)"
      fi
    else
      echo "    (already on your desktop – positions kept)"
    fi
  fi
fi

mkdir -p "$STATE"; printf '%s\n' "${want[@]}" > "$STATE/installed"
has_font "Fira Code" || warn "Font 'Fira Code' not found – widgets fall back to another monospace font"
has_font "Noto Sans CJK" || warn "Font 'Noto Sans CJK JP' not found – Japanese text may not render"
echo; info "Done! Right-click a widget › Configure to switch its features on/off."
echo "    Undo everything: $HERE/uninstall.sh"
