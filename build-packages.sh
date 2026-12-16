#!/usr/bin/env bash
# Build upload-ready packages for the KDE Store / GitHub releases into ./dist
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="$HERE/dist"
rm -rf "$OUT"; mkdir -p "$OUT"
for PL in "$HERE"/plasmoids/*/; do
  id=$(basename "$PL"); (cd "$PL" && zip -qr "$OUT/$id.plasmoid" .)
done
for PL in "$HERE"/wallpaper-plugins/*/; do
  id=$(basename "$PL"); (cd "$PL" && zip -qr "$OUT/$id-wallpaper.zip" .)
done
(cd "$HERE/look-and-feel" && tar czf "$OUT/VioletVoid-global-theme.tar.gz" VioletVoid)
cp "$HERE/colors/VioletVoid.colors" "$OUT/"
(cd "$HERE/wallpapers" && zip -q "$OUT/VioletVoid-wallpapers.zip" NeonNight.jpg Flow.jpg Retro.jpg)
(cd "$HERE/cursors" && tar czf "$OUT/VioletVoid-cursors.tar.gz" VioletVoid-cursors)
(cd "$HERE" && zip -qr "$OUT/VioletVoid-browser-theme.zip" browser-theme)
(cd "$HERE/decky-theme" && zip -qr "$OUT/VioletVoid-decky-theme.zip" VioletVoid)
ls -lh "$OUT"
