#!/usr/bin/env python3
"""Print the most recently played games (Steam + Lutris) as JSON.

usage: recent_games.py [--count N] [--sources steam,lutris]
                       [--steam-path DIR] [--lutris-path DIR]
"""
import os, re, sys, json, glob, sqlite3, argparse

ap = argparse.ArgumentParser()
ap.add_argument("--count", type=int, default=3)
ap.add_argument("--sources", default="steam,lutris")
ap.add_argument("--steam-path", default="")
ap.add_argument("--lutris-path", default="")
args = ap.parse_args()
SOURCES = {s.strip().lower() for s in args.sources.split(",") if s.strip()}
home = lambda p: os.path.realpath(os.path.expanduser(p))

# ------------------------------------------------------------------ Steam
STEAM_DIRS = [args.steam_path] if args.steam_path else []
STEAM_DIRS += ["~/.local/share/Steam", "~/.steam/steam",
               "~/.var/app/com.valvesoftware.Steam/.local/share/Steam",
               "~/.var/app/com.valvesoftware.Steam/data/Steam"]
SKIP = re.compile(r"proton|steam linux runtime|steamworks|redistributable|steamvr|sdk|dedicated server", re.I)

def vdf(path):
    tok = re.compile(r'"((?:[^"\\]|\\.)*)"|([{}])')
    root, stack, key = {}, [], None
    cur = root
    with open(path, encoding="utf-8", errors="replace") as f:
        for m in tok.finditer(f.read()):
            s, br = m.group(1), m.group(2)
            if br == "{":
                new = {}; cur[key] = new; stack.append(cur); cur = new; key = None
            elif br == "}":
                cur = stack.pop() if stack else root
            elif key is None:
                key = s
            else:
                cur[key] = s; key = None
    return root

def ci(d, k):
    if not isinstance(d, dict): return {}
    for kk, v in d.items():
        if kk.lower() == k.lower(): return v
    return {}

def steam_games():
    steams = []
    for c in STEAM_DIRS:
        p = home(c)
        if os.path.isdir(os.path.join(p, "steamapps")) and p not in steams:
            steams.append(p)
    if not steams:
        return None
    installed, played, covers = {}, {}, []
    for steam in steams:
        covers.append(os.path.join(steam, "appcache/librarycache"))
        libs = [steam]
        try:
            lf = ci(vdf(os.path.join(steam, "steamapps/libraryfolders.vdf")), "libraryfolders")
            libs += [v.get("path") for v in lf.values() if isinstance(v, dict) and v.get("path")]
        except Exception:
            pass
        for lib in dict.fromkeys(libs):
            for m in glob.glob(os.path.join(lib, "steamapps", "appmanifest_*.acf")):
                try:
                    st = ci(vdf(m), "AppState")
                    installed[st["appid"]] = st.get("name", st["appid"])
                except Exception:
                    continue
        for lc in glob.glob(os.path.join(steam, "userdata/*/config/localconfig.vdf")):
            try:
                apps = ci(ci(ci(ci(ci(vdf(lc), "UserLocalConfigStore"), "Software"), "Valve"), "Steam"), "apps")
            except Exception:
                continue
            for appid, a in apps.items():
                if isinstance(a, dict) and a.get("LastPlayed"):
                    lp = int(a["LastPlayed"]); pt = int(a.get("Playtime", 0) or 0)
                    if lp > played.get(appid, (0, 0))[0]:
                        played[appid] = (lp, pt)

    def cover(appid):
        for base in covers:
            for pat in (f"{appid}/**/library_600x900*.jpg", f"{appid}_library_600x900*.jpg",
                        f"{appid}/**/header*.jpg", f"{appid}_header*.jpg"):
                hits = glob.glob(os.path.join(base, pat), recursive=True)
                if hits: return "file://" + sorted(hits, key=len)[0]
        return ""

    out = []
    for appid, (lp, pt) in played.items():
        name = installed.get(appid)
        if not name or SKIP.search(name): continue
        out.append({"source": "steam", "id": appid, "name": name, "lastPlayed": lp,
                    "playtimeMin": pt, "cover": cover(appid), "launch": f"steam://rungameid/{appid}"})
    return out

# ------------------------------------------------------------------ Lutris
LUTRIS_DIRS = [args.lutris_path] if args.lutris_path else []
LUTRIS_DIRS += ["~/.local/share/lutris", "~/.var/app/net.lutris.Lutris/data/lutris"]
LUTRIS_CACHE = ["~/.cache/lutris", "~/.var/app/net.lutris.Lutris/cache/lutris"]

def lutris_games(skip_steam):
    dbs = []
    for c in LUTRIS_DIRS:
        p = home(c)
        if os.path.isfile(os.path.join(p, "pga.db")) and p not in [d for d, _ in dbs]:
            dbs.append((p, os.path.join(p, "pga.db")))
    if not dbs:
        return None
    out = []
    for data_dir, db in dbs:
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=1)
            con.row_factory = sqlite3.Row
            rows = con.execute("SELECT * FROM games WHERE installed = 1 AND lastplayed > 0").fetchall()
            con.close()
        except Exception:
            continue
        cover_dirs = [os.path.join(data_dir, "coverart")] + [os.path.join(home(c), "coverart") for c in LUTRIS_CACHE]
        banner_dirs = [os.path.join(data_dir, "banners")] + [os.path.join(home(c), "banners") for c in LUTRIS_CACHE]
        for r in rows:
            keys = r.keys()
            runner = (r["runner"] or "").lower()
            service = (r["service"] or "").lower() if "service" in keys else ""
            if skip_steam and (runner == "steam" or service == "steam"):
                continue  # already shown from Steam itself
            slug = r["slug"] or ""
            cover = ""
            for d in cover_dirs + banner_dirs:
                for ext in ("jpg", "png", "webp"):
                    f = os.path.join(d, f"{slug}.{ext}")
                    if slug and os.path.isfile(f):
                        cover = "file://" + f; break
                if cover: break
            hours = r["playtime"] or 0
            out.append({"source": "lutris", "id": str(r["id"]), "name": r["name"] or slug,
                        "lastPlayed": int(r["lastplayed"]), "playtimeMin": int(round(float(hours) * 60)),
                        "cover": cover, "launch": f"lutris:rungameid/{r['id']}"})
    return out

# ------------------------------------------------------------------ merge
games, found = [], []
if "steam" in SOURCES:
    s = steam_games()
    if s is not None: found.append("steam"); games += s
if "lutris" in SOURCES:
    l = lutris_games(skip_steam="steam" in found)
    if l is not None: found.append("lutris"); games += l

seen, merged = set(), []
for g in sorted(games, key=lambda g: -g["lastPlayed"]):
    k = g["name"].casefold()
    if k in seen: continue
    seen.add(k); merged.append(g)
    if len(merged) >= args.count: break

print(json.dumps({"error": "" if found else "nolauncher", "sources": found, "games": merged}, ensure_ascii=False))
