#!/usr/bin/env python3
"""Print the most recently played games as JSON for the VioletVoid Continue widget.

Sources: Steam (incl. non-Steam shortcuts, e.g. EmuDeck / Steam ROM Manager), Lutris, Heroic.
Results are cached in ~/.cache/violetvoid/ and only rebuilt when a source file changes.

usage: recent_games.py [--count N] [--sources steam,shortcuts,lutris,heroic]
                       [--steam-path DIR] [--lutris-path DIR] [--heroic-path DIR] [--no-cache]
"""
import os, re, sys, json, glob, struct, sqlite3, hashlib, argparse
from datetime import datetime

ap = argparse.ArgumentParser()
ap.add_argument("--count", type=int, default=3)
ap.add_argument("--sources", default="steam,shortcuts,lutris,heroic")
ap.add_argument("--steam-path", default="")
ap.add_argument("--lutris-path", default="")
ap.add_argument("--heroic-path", default="")
ap.add_argument("--no-cache", action="store_true")
args = ap.parse_args()
SOURCES = {s.strip().lower() for s in args.sources.split(",") if s.strip()}
home = lambda p: os.path.realpath(os.path.expanduser(p))
file_url = lambda p: "file://" + p if p else ""

# launchers / tools that people add to Steam as shortcuts – not games
TOOL = re.compile(r"proton|steam linux runtime|steamworks|redistributable|steamvr|sdk|dedicated server|"
                  r"^(heroic|lutris|emulationstation|es-de|steam rom manager|srm|emudeck|decky|bottles|"
                  r"protonup|itch|playnite|retroarch)\b", re.I)

# ------------------------------------------------------------------ discovery
def find_steam():
    out = []
    for c in ([args.steam_path] if args.steam_path else []) + [
            "~/.local/share/Steam", "~/.steam/steam",
            "~/.var/app/com.valvesoftware.Steam/.local/share/Steam",
            "~/.var/app/com.valvesoftware.Steam/data/Steam"]:
        p = home(c)
        if os.path.isdir(os.path.join(p, "steamapps")) and p not in out:
            out.append(p)
    return out

def find_lutris():
    out = []
    for c in ([args.lutris_path] if args.lutris_path else []) + [
            "~/.local/share/lutris", "~/.var/app/net.lutris.Lutris/data/lutris"]:
        p = home(c)
        if os.path.isfile(os.path.join(p, "pga.db")) and p not in out:
            out.append(p)
    return out

def find_heroic():
    out = []
    for c in ([args.heroic_path] if args.heroic_path else []) + [
            "~/.config/heroic", "~/.var/app/com.heroicgameslauncher.hgl/config/heroic"]:
        p = home(c)
        if os.path.isfile(os.path.join(p, "store", "timestamp.json")) and p not in out:
            out.append(p)
    return out

STEAMS, LUTRIS, HEROICS = find_steam(), find_lutris(), find_heroic()

# ------------------------------------------------------------------ cache
def signature():
    files = []
    for s in STEAMS:
        files += glob.glob(os.path.join(s, "userdata/*/config/localconfig.vdf"))
        files += glob.glob(os.path.join(s, "userdata/*/config/shortcuts.vdf"))
        files += [os.path.join(s, "steamapps"), os.path.join(s, "steamapps/libraryfolders.vdf")]
    files += [os.path.join(l, "pga.db") for l in LUTRIS]
    for h in HEROICS:
        files += [os.path.join(h, "store/timestamp.json"), os.path.join(h, "sideload_apps/library.json"),
                  os.path.join(h, "legendaryConfig/legendary/installed.json"), os.path.join(h, "gog_store/installed.json")]
    st = []
    for f in sorted(set(files)):
        try:
            m = os.stat(f); st.append(f"{f}:{m.st_mtime_ns}:{m.st_size}")
        except OSError:
            pass
    key = json.dumps([vars(args), st, 6], sort_keys=True)
    return hashlib.sha1(key.encode()).hexdigest()

CACHE_DIR = home("~/.cache/violetvoid")
CACHE = os.path.join(CACHE_DIR, "continue.json")
SIG = signature()
if not args.no_cache:
    try:
        c = json.load(open(CACHE))
        if c.get("sig") == SIG:
            print(json.dumps(c["data"], ensure_ascii=False)); sys.exit(0)
    except Exception:
        pass

# ------------------------------------------------------------------ Steam
def animated_png(path):
    """SteamGridDB covers are often animated (APNG / WebP) and start with a black frame – QML only shows that frame"""
    try:
        with open(path, "rb") as f:
            head = f.read(4096)
        if head[:8] == b"\x89PNG\r\n\x1a\n":                     # APNG
            return b"acTL" in head.split(b"IDAT")[0]
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP":           # (often saved as .png) animated WebP
            return head[12:16] == b"VP8X" and bool(head[20] & 0x02)
        return False
    except OSError:
        return False

def grid_cover(user, names):
    still = anim = ""
    for fn in names:
        g = os.path.join(user, "grid", fn)
        if os.path.isfile(g):
            if not animated_png(g): still = still or g
            else: anim = anim or g
    return still, anim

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

def bvdf(b, i=0):
    """binary VDF (shortcuts.vdf)"""
    out = {}
    while i < len(b):
        t = b[i]; i += 1
        if t == 8: return out, i
        j = b.index(0, i); key = b[i:j].decode("utf-8", "replace"); i = j + 1
        if t == 0: out[key], i = bvdf(b, i)
        elif t == 1: j = b.index(0, i); out[key] = b[i:j].decode("utf-8", "replace"); i = j + 1
        elif t == 2: out[key] = struct.unpack_from("<I", b, i)[0]; i += 4
        elif t == 7: out[key] = struct.unpack_from("<Q", b, i)[0]; i += 8
        else: raise ValueError(f"unknown binary VDF type {t}")
    return out, i

def ci(d, k):
    if not isinstance(d, dict): return {}
    for kk, v in d.items():
        if kk.lower() == k.lower(): return v
    return {}

def steam_games(with_store, with_shortcuts):
    out = []
    for steam in STEAMS:
        installed, played = {}, {}
        libs = [steam]
        try:
            lf = ci(vdf(os.path.join(steam, "steamapps/libraryfolders.vdf")), "libraryfolders")
            libs += [v.get("path") for v in lf.values() if isinstance(v, dict) and v.get("path")]
        except Exception:
            pass
        for lib in dict.fromkeys(libs):
            for m in glob.glob(os.path.join(lib, "steamapps", "appmanifest_*.acf")):
                try:
                    st = ci(vdf(m), "AppState"); installed[st["appid"]] = st.get("name", st["appid"])
                except Exception:
                    continue
        for user in glob.glob(os.path.join(steam, "userdata/*/config")):
            try:
                apps = ci(ci(ci(ci(ci(vdf(os.path.join(user, "localconfig.vdf")), "UserLocalConfigStore"),
                                   "Software"), "Valve"), "Steam"), "apps")
            except Exception:
                apps = {}
            for appid, a in apps.items():
                if isinstance(a, dict):
                    lp = int(a.get("LastPlayed", 0) or 0); pt = int(a.get("Playtime", 0) or 0)
                    if lp > played.get(appid, (0, 0))[0] or appid not in played:
                        played[appid] = (lp, pt)

            if with_store:
                cache = os.path.join(steam, "appcache/librarycache")
                for appid, (lp, pt) in played.items():
                    name = installed.get(appid)
                    if not lp or not name or TOOL.search(name): continue
                    cover, portrait = "", False
                    # Steam only caches art for games it has shown in the library; newer clients
                    # also name the portrait capsule library_capsule.jpg
                    for pat, tall in ((f"{appid}/**/library_600x900*.jpg", True), (f"{appid}_library_600x900*.jpg", True),
                                      (f"{appid}/**/library_capsule*.jpg", True), (f"{appid}_library_capsule*.jpg", True),
                                      (f"{appid}/**/header*.jpg", False), (f"{appid}_header*.jpg", False)):
                        hits = glob.glob(os.path.join(cache, pat), recursive=True)
                        if hits: cover, portrait = sorted(hits, key=len)[0], tall; break
                    # a custom grid image set by the user wins (animated ones only if nothing else exists)
                    still, anim = grid_cover(user, (f"{appid}p.png", f"{appid}p.jpg"))
                    if still: portrait = True
                    cover = still or cover or anim
                    out.append({"source": "steam", "id": appid, "name": name, "lastPlayed": lp,
                                "playtimeMin": pt, "cover": file_url(cover), "_portrait": portrait,
                                "launch": f"steam://rungameid/{appid}"})

            if with_shortcuts:
                try:
                    sc = ci(bvdf(open(os.path.join(user, "shortcuts.vdf"), "rb").read())[0], "shortcuts")
                except Exception:
                    sc = {}
                for e in sc.values():
                    if not isinstance(e, dict): continue
                    name = e.get("AppName") or e.get("appname") or ""
                    appid = int(e.get("appid", 0))
                    lp = int(e.get("LastPlayTime", 0) or 0)
                    if not name or not appid or not lp or e.get("IsHidden") or TOOL.search(name): continue
                    signed = appid - (1 << 32) if appid >= 1 << 31 else appid
                    # Steam keeps two entries (unsigned id: badges only, signed id: playtime)
                    pt = max(played.get(str(appid), (0, 0))[1], played.get(str(signed), (0, 0))[1])
                    still, anim = grid_cover(user, (f"{appid}p.png", f"{appid}p.jpg", f"{appid}.png", f"{appid}.jpg"))
                    cover = still or anim
                    out.append({"source": "steam", "id": str(appid), "name": name, "lastPlayed": lp,
                                "playtimeMin": pt, "cover": file_url(cover), "shortcut": True,
                                "launch": f"steam://rungameid/{(appid << 32) | 0x02000000}"})
    return out

# ------------------------------------------------------------------ Lutris
def lutris_games(skip_steam):
    out = []
    for data_dir in LUTRIS:
        try:
            con = sqlite3.connect(f"file:{os.path.join(data_dir, 'pga.db')}?mode=ro", uri=True, timeout=1)
            con.row_factory = sqlite3.Row
            rows = con.execute("SELECT * FROM games WHERE installed = 1 AND lastplayed > 0").fetchall()
            con.close()
        except Exception:
            continue
        caches = [data_dir, home("~/.cache/lutris"), home("~/.var/app/net.lutris.Lutris/cache/lutris")]
        for r in rows:
            keys = r.keys()
            runner = (r["runner"] or "").lower()
            service = (r["service"] or "").lower() if "service" in keys else ""
            if skip_steam and (runner == "steam" or service == "steam"):
                continue  # already shown from Steam itself
            slug = r["slug"] or ""
            cover = ""
            for sub in ("coverart", "banners"):
                for d in caches:
                    for ext in ("jpg", "png", "webp"):
                        f = os.path.join(d, sub, f"{slug}.{ext}")
                        if slug and os.path.isfile(f): cover = f; break
                    if cover: break
                if cover: break
            out.append({"source": "lutris", "id": str(r["id"]), "name": r["name"] or slug,
                        "lastPlayed": int(r["lastplayed"]), "playtimeMin": int(round(float(r["playtime"] or 0) * 60)),
                        "cover": file_url(cover), "launch": f"lutris:rungameid/{r['id']}"})
    return out

# ------------------------------------------------------------------ Heroic
def jload(p, default):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception:
        return default

def heroic_games():
    out = []
    for h in HEROICS:
        stamps = jload(os.path.join(h, "store/timestamp.json"), {})
        if not stamps: continue
        installed = {}  # app_name -> runner
        for k in jload(os.path.join(h, "legendaryConfig/legendary/installed.json"), {}):
            installed[k] = "legendary"
        for g in jload(os.path.join(h, "gog_store/installed.json"), {}).get("installed", []):
            if g.get("appName"): installed[g["appName"]] = "gog"
        for g in jload(os.path.join(h, "nile_store/installed.json"), []) if isinstance(
                jload(os.path.join(h, "nile_store/installed.json"), []), list) else []:
            if isinstance(g, dict) and g.get("id"): installed[g["id"]] = "nile"
        meta = {}
        for g in jload(os.path.join(h, "sideload_apps/library.json"), {}).get("games", []):
            installed[g.get("app_name")] = "sideload"; meta[g.get("app_name")] = g
        wanted = {a for a in stamps if a in installed}
        for lib in ("store_cache/legendary_library.json", "store_cache/gog_library.json", "store_cache/nile_library.json"):
            if not wanted - set(meta): break
            data = jload(os.path.join(h, lib), {})
            games = data.get("library") or data.get("games") or [] if isinstance(data, dict) else []
            for g in games:
                if isinstance(g, dict) and g.get("app_name") in wanted:
                    meta.setdefault(g["app_name"], g)
        for app in wanted:
            st, g = stamps[app], meta.get(app, {})
            try:
                lp = int(datetime.fromisoformat(st["lastPlayed"].replace("Z", "+00:00")).timestamp())
            except Exception:
                continue
            name = g.get("title") or app
            if TOOL.search(name): continue
            cover = ""
            for k in ("art_square", "art_cover"):
                u = g.get(k) or ""
                if u.startswith("file://"): cover = u[7:]; break
                f = os.path.join(h, "images-cache", hashlib.sha256(u.encode()).hexdigest()) if u else ""
                if f and os.path.isfile(f): cover = f; break
            runner = installed[app]
            out.append({"source": "heroic", "id": app, "name": name, "lastPlayed": lp,
                        "playtimeMin": int(st.get("totalPlayed", 0) or 0), "cover": file_url(cover),
                        "launch": f"heroic://launch?appName={app}&runner={runner}"})
    return out

# ------------------------------------------------------------------ merge
games, found = [], []
if STEAMS and ({"steam", "shortcuts"} & SOURCES):
    found.append("steam"); games += steam_games("steam" in SOURCES, "shortcuts" in SOURCES)
if LUTRIS and "lutris" in SOURCES:
    found.append("lutris"); games += lutris_games(skip_steam="steam" in found)
if HEROICS and "heroic" in SOURCES:
    found.append("heroic"); games += heroic_games()

seen, merged = set(), []
for g in sorted(games, key=lambda g: -g["lastPlayed"]):
    k = re.sub(r"[^a-z0-9]", "", g["name"].casefold())
    if k in seen: continue
    seen.add(k); merged.append(g)
    if len(merged) >= args.count: break

# Steam store games without a local portrait cover: fetch the official one from Steam's CDN
# (only for the few games shown, cached in ~/.cache/violetvoid/covers/)
def cdn_cover(appid):
    d = os.path.join(CACHE_DIR, "covers"); f = os.path.join(d, f"{appid}.jpg")
    if os.path.isfile(f): return f if os.path.getsize(f) else ""
    if os.environ.get("VIOLETVOID_NO_DOWNLOAD"): return ""
    import urllib.request, urllib.parse
    os.makedirs(d, exist_ok=True)
    def get(url):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "VioletVoid"}), timeout=4) as r:
                return r.read()
        except Exception:
            return b""
    def asset_urls():
        # older games: fixed path
        yield f"https://shared.steamstatic.com/store_item_assets/steam/apps/{appid}/library_600x900.jpg"
        # newer games keep their art under a hashed folder – ask Steam's store API for the real path
        q = json.dumps({"ids": [{"appid": int(appid)}], "context": {"language": "english", "country_code": "US"},
                        "data_request": {"include_assets": True}})
        try:
            item = json.loads(get("https://api.steampowered.com/IStoreBrowseService/GetItems/v1?input_json="
                                  + urllib.parse.quote(q)))["response"]["store_items"][0]
            a = item.get("assets", {}); fmt = a.get("asset_url_format", "")
            for k in ("library_capsule", "library_capsule_2x"):
                if fmt and a.get(k):
                    yield "https://shared.steamstatic.com/store_item_assets/" + fmt.replace("${FILENAME}", a[k])
        except Exception:
            pass
    for url in asset_urls():
        body = get(url)
        if body[:3] == b"\xff\xd8\xff":
            open(f + ".tmp", "wb").write(body); os.replace(f + ".tmp", f); return f
    return ""

for g in merged:
    if g.pop("_portrait", True) is False and g["source"] == "steam" and g["id"].isdigit():
        c = cdn_cover(g["id"])
        if c: g["cover"] = file_url(c)

data = {"error": "" if found else "nolauncher", "sources": found, "games": merged}
try:
    os.makedirs(CACHE_DIR, exist_ok=True)
    tmp = CACHE + ".tmp"
    with open(tmp, "w") as f: json.dump({"sig": SIG, "data": data}, f, ensure_ascii=False)
    os.replace(tmp, CACHE)
except Exception:
    pass
print(json.dumps(data, ensure_ascii=False))
