#!/usr/bin/env python3
"""Print the most recently played installed Steam games as JSON.
usage: steam_recent.py [count] [steam_dir]"""
import os, re, sys, json, glob

N = int(sys.argv[1]) if len(sys.argv) > 1 else 3
CANDIDATES = ([sys.argv[2]] if len(sys.argv) > 2 and sys.argv[2] else []) + [
    "~/.local/share/Steam",
    "~/.steam/steam",
    "~/.var/app/com.valvesoftware.Steam/.local/share/Steam",
    "~/.var/app/com.valvesoftware.Steam/data/Steam",
]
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

def main():
    steams = []
    for c in CANDIDATES:
        p = os.path.realpath(os.path.expanduser(c))
        if os.path.isdir(os.path.join(p, "steamapps")) and p not in steams:
            steams.append(p)
    if not steams:
        print(json.dumps({"error": "nosteam", "games": []})); return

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
    for appid, (lp, pt) in sorted(played.items(), key=lambda kv: -kv[1][0]):
        name = installed.get(appid)
        if not name or SKIP.search(name): continue
        out.append({"appid": appid, "name": name, "lastPlayed": lp, "playtimeMin": pt, "cover": cover(appid)})
        if len(out) >= N: break
    print(json.dumps({"error": "", "games": out}, ensure_ascii=False))

main()
