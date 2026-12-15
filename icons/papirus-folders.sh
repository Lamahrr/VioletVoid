#!/usr/bin/env bash
# Build a tiny icon theme "Papirus-Dark-<Color>" in ~/.local/share/icons that inherits
# Papirus-Dark and only swaps the (blue) folder icons for another Papirus folder color.
# Papirus itself is never modified.
#
#   icons/papirus-folders.sh violet     -> prints the theme name on success
#   icons/papirus-folders.sh --list     -> list available colors
set -euo pipefail
COLOR="${1:-violet}"

base=""
for b in "$HOME/.local/share/icons/Papirus" "$HOME/.icons/Papirus" /usr/share/icons/Papirus; do
  [ -f "$b/index.theme" ] && { base="$b"; break; }
done
[ -n "$base" ] || { echo "Papirus not found" >&2; exit 1; }

colors() { ls "$base/48x48/places/" | sed -n 's/^folder-\([a-z]*\)-documents\.svg$/\1/p' | sort -u; }
if [ "$COLOR" = "--list" ]; then colors | tr '\n' ' '; echo; exit 0; fi
colors | grep -qx "$COLOR" || { echo "unknown folder color '$COLOR' – available: $(colors | tr '\n' ' ')" >&2; exit 1; }
[ "$COLOR" = "blue" ] && { echo "Papirus-Dark"; exit 0; }   # blue = Papirus default, nothing to build

NAME="Papirus-Dark-${COLOR^}"
OUT="$HOME/.local/share/icons/$NAME"
rm -rf "$OUT"; mkdir -p "$OUT"
dirs=$(grep '^Directories=' "$base/index.theme" | cut -d= -f2 | tr ',' '\n' | grep '/places$' || true)
used=()
for d in $dirs; do
  [ -d "$base/$d" ] || continue
  made=0
  while IFS= read -r link; do
    # follow the whole chain (inode-directory -> folder -> folder-blue)
    tgt=$(readlink -f "$base/$d/$link" 2>/dev/null) || continue
    tgt=$(basename "$tgt")
    [[ "$tgt" == *-blue* ]] || continue
    new="${tgt/-blue/-$COLOR}"
    [ -e "$base/$d/$new" ] || continue
    mkdir -p "$OUT/$d"
    ln -s "$base/$d/$new" "$OUT/$d/$link"; made=1
  done < <(find -H "$base/$d/" -maxdepth 1 -type l -printf '%f\n')
  [ $made -eq 1 ] && used+=("$d")
done
{
  echo "[Icon Theme]"
  echo "Name=$NAME"
  echo "Comment=Papirus-Dark with $COLOR folders (made by VioletVoid)"
  echo "Inherits=Papirus-Dark,breeze-dark,hicolor"
  echo "Directories=$(IFS=,; echo "${used[*]}")"
  for d in "${used[@]}"; do echo; awk -v s="[$d]" '$0==s{p=1;print;next} /^\[/{p=0} p&&NF' "$base/index.theme"; done
} > "$OUT/index.theme"
rm -f "$HOME/.cache/icon-cache.kcache"
echo "$NAME"
