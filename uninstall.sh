#!/usr/bin/env bash
# Restore the look you had before the first VioletVoid install.
#   ./uninstall.sh            restore config + remove widgets from the desktop
#   ./uninstall.sh --purge    also delete all installed VioletVoid files
set -euo pipefail
D="$HOME/.local/share"
STATE="$D/violetvoid"
BK="$STATE/backups/latest"
PURGE=0; [ "${1:-}" = "--purge" ] && PURGE=1

if [ -d "$BK" ]; then
  echo "==> Restoring config from $(readlink -f "$BK")"
  for f in kdeglobals kwinrc breezerc plasmarc ksplashrc konsolerc kscreenlockerrc kcminputrc; do
    [ -f "$BK/$f" ] && cp -a "$BK/$f" "$HOME/.config/"
  done
  CS=$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)
  [ -n "$CS" ] && plasma-apply-colorscheme "$CS" >/dev/null 2>&1 || true
  TH=$(kreadconfig6 --file plasmarc --group Theme --key name)
  [ -n "$TH" ] && plasma-apply-desktoptheme "$TH" >/dev/null 2>&1 || true
  CU=$(kreadconfig6 --file kcminputrc --group Mouse --key cursorTheme)
  plasma-apply-cursortheme "${CU:-breeze_cursors}" >/dev/null 2>&1 || true
  [ -s "$BK/icons.txt" ] && /usr/libexec/plasma-changeicons "$(cat "$BK/icons.txt")" 2>/dev/null || true
  [ -s "$BK/wallpaper.txt" ] && plasma-apply-wallpaperimage "$(sed 's|^file://||' "$BK/wallpaper.txt")" >/dev/null 2>&1 || true
else
  echo "No backup found – only removing VioletVoid pieces."
fi

for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
  [ -f "$rc" ] && sed -i '/# >>> VioletVoid fastfetch >>>/,/# <<< VioletVoid fastfetch <<</d' "$rc"
done
echo "==> Removing VioletVoid widgets from the desktop"
dbus-send --session --print-reply --dest=org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript string:'
var ds = desktops();
for (var i = 0; i < ds.length; i++) {
  var ws = ds[i].widgets();
  for (var j = 0; j < ws.length; j++) if (ws[j].type.indexOf("org.violetvoid.") === 0) ws[j].remove();
  if (ds[i].wallpaperPlugin.indexOf("org.violetvoid.") === 0) ds[i].wallpaperPlugin = "org.kde.image";
}' >/dev/null 2>&1 || true
dbus-send --session --type=signal /KWin org.kde.KWin.reloadConfig 2>/dev/null || true

if [ $PURGE -eq 1 ]; then
  echo "==> Deleting installed files"
  for p in "$D"/plasma/plasmoids/org.violetvoid.*; do
    [ -d "$p" ] && kpackagetool6 -t Plasma/Applet -r "$(basename "$p")" >/dev/null 2>&1 || true
  done
  for p in "$D"/plasma/wallpapers/org.violetvoid.*; do
    [ -d "$p" ] && kpackagetool6 -t Plasma/Wallpaper -r "$(basename "$p")" >/dev/null 2>&1 || true
  done
  rm -rf "$HOME/.cache/violetvoid" "$HOME/.icons/VioletVoid-cursors" "$D/icons/VioletVoid-cursors" \
         "$HOME/.config/fastfetch/violetvoid.jsonc" "$HOME/.config/fastfetch/violetvoid-logo.txt" \
         "$HOME/homebrew/themes/VioletVoid"
  echo "    (the browser theme in your Downloads folder stays – remove it in the browser first)"
  rm -rf "$D/plasma/look-and-feel/VioletVoid" "$D/wallpapers/VioletVoid-"* \
         "$D/color-schemes/VioletVoid.colors" "$D/konsole/VioletVoid.colorscheme" "$D/konsole/VioletVoid.profile"
  for t in "$HOME"/.local/share/icons/Papirus-Dark-*; do
    grep -q "made by VioletVoid" "$t/index.theme" 2>/dev/null && rm -rf "$t"
  done
  rm -f "$STATE/installed"
  echo "    (backups kept in $STATE/backups)"
fi
echo "==> Done. Log out and back in if anything still looks purple."
