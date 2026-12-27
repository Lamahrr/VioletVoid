#!/usr/bin/env python3
"""Smoke test for the Continue widget's game scanner – builds a fake home with Steam
(incl. a non-Steam shortcut), Lutris and Heroic data and checks what comes out.
run: python3 tests/test_recent_games.py"""
import os, sys, json, struct, sqlite3, tempfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plasmoids/org.violetvoid.continue/contents/code/recent_games.py")
NOW = 1_800_000_000

def w(path, text, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f: f.write(text)

def bvdf(d):
    out = b""
    for k, v in d.items():
        kb = k.encode() + b"\0"
        if isinstance(v, dict): out += b"\x00" + kb + bvdf(v) + b"\x08"
        elif isinstance(v, int): out += b"\x02" + kb + struct.pack("<I", v)
        else: out += b"\x01" + kb + v.encode() + b"\0"
    return out

def fake_home(h):
    st = os.path.join(h, ".local/share/Steam")
    w(f"{st}/steamapps/libraryfolders.vdf", '"libraryfolders" { "0" { "path" "%s" } }' % st)
    w(f"{st}/steamapps/appmanifest_100.acf", '"AppState" { "appid" "100" "name" "Store Game" }')
    w(f"{st}/steamapps/appmanifest_228980.acf", '"AppState" { "appid" "228980" "name" "Steamworks Common Redistributables" }')
    w(f"{st}/appcache/librarycache/100/abc/library_600x900.jpg", "x")
    # newer Steam: portrait capsule named library_capsule.jpg
    w(f"{st}/steamapps/appmanifest_200.acf", '"AppState" { "appid" "200" "name" "Capsule Game" }')
    w(f"{st}/appcache/librarycache/200/library_capsule.jpg", "x")
    w(f"{st}/appcache/librarycache/200/header.jpg", "x")
    # only a landscape header cached locally -> official portrait from the CDN cache
    w(f"{st}/steamapps/appmanifest_300.acf", '"AppState" { "appid" "300" "name" "Header Only" }')
    w(f"{st}/appcache/librarycache/300/header.jpg", "x")
    w(f"{h}/.cache/violetvoid/covers/300.jpg", b"\xff\xd8\xff\xe0 jpeg", "wb")
    sc_id = 3000000000                           # shortcut ids are > 2^31
    signed = sc_id - (1 << 32)
    w(f"{st}/userdata/1/config/localconfig.vdf", '''"UserLocalConfigStore" { "Software" { "Valve" { "Steam" { "apps" {
        "100" { "LastPlayed" "%d" "Playtime" "90" }
        "200" { "LastPlayed" "%d" "Playtime" "10" }
        "300" { "LastPlayed" "%d" "Playtime" "10" }
        "228980" { "LastPlayed" "%d" "Playtime" "1" }
        "%d" { "Playtime" "42" } } } } } }''' % (NOW - 500, NOW - 600, NOW - 700, NOW, signed))
    w(f"{st}/userdata/1/config/shortcuts.vdf", b"\x00shortcuts\x00" + bvdf({
        "0": {"appid": sc_id, "AppName": "Zelda (Emulator)", "LastPlayTime": NOW - 100, "IsHidden": 0},
        "1": {"appid": sc_id + 1, "AppName": "Hidden One", "LastPlayTime": NOW, "IsHidden": 1},
        "2": {"appid": sc_id + 2, "AppName": "EmulationStation-DE", "LastPlayTime": NOW, "IsHidden": 0},
    }) + b"\x08\x08", "wb")
    w(f"{st}/userdata/1/config/grid/{sc_id}p.png", "x")
    # an animated WebP saved as .png (typical SteamGridDB download) must not beat the official cover
    w(f"{st}/userdata/1/config/grid/100p.png", b"RIFF\x00\x00\x00\x00WEBPVP8X\x0a\x00\x00\x00\x02" + b"\x00" * 40, "wb")

    lu = os.path.join(h, ".local/share/lutris"); os.makedirs(lu)
    con = sqlite3.connect(f"{lu}/pga.db")
    con.execute("CREATE TABLE games (id INTEGER, name TEXT, slug TEXT, runner TEXT, installed INTEGER, lastplayed INTEGER, playtime REAL, service TEXT)")
    con.executemany("INSERT INTO games VALUES (?,?,?,?,?,?,?,?)", [
        (1, "Wine Game", "wine-game", "wine", 1, NOW - 300, 1.5, ""),
        (2, "Store Game", "store-game", "steam", 1, NOW - 50, 9.0, "steam"),   # Steam import → skipped
        (3, "Old Uninstalled", "old", "wine", 0, NOW, 1.0, ""),
    ]); con.commit(); con.close()
    w(f"{lu}/coverart/wine-game.jpg", "x")

    he = os.path.join(h, ".config/heroic")
    w(f"{he}/store/timestamp.json", json.dumps({
        "epicApp": {"firstPlayed": "2027-01-01T00:00:00.000Z", "lastPlayed": "2027-01-15T08:00:00.000Z", "totalPlayed": 75},
        "notInstalled": {"lastPlayed": "2027-01-16T08:00:00.000Z", "totalPlayed": 5}}))
    w(f"{he}/legendaryConfig/legendary/installed.json", json.dumps({"epicApp": {}}))
    w(f"{he}/store_cache/legendary_library.json", json.dumps({"library": [
        {"app_name": "epicApp", "title": "Epic Game", "art_square": "https://example.invalid/sq.jpg"}]}))

def run(home, *args):
    env = dict(os.environ, HOME=home, VIOLETVOID_NO_DOWNLOAD="1")
    out = subprocess.run([sys.executable, SCRIPT, "--no-cache", *args], env=env, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)

def main():
    fails = []
    def check(cond, msg):
        print(("  ok   " if cond else "  FAIL ") + msg)
        if not cond: fails.append(msg)
    with tempfile.TemporaryDirectory() as empty:
        r = run(empty)
        check(r["error"] == "nolauncher" and r["games"] == [], "no launchers -> 'nolauncher'")
    with tempfile.TemporaryDirectory() as h:
        fake_home(h)
        r = run(h, "--count", "5")
        names = [g["name"] for g in r["games"]]
        print("  games:", names)
        check(set(r["sources"]) == {"steam", "lutris", "heroic"}, "all three launchers detected")
        check(names == ["Epic Game", "Zelda (Emulator)", "Wine Game", "Store Game", "Capsule Game"], "sorted by last played")
        check("Zelda (Emulator)" in names, "non-Steam shortcut (emulator) shown")
        z = next(g for g in r["games"] if g["name"] == "Zelda (Emulator)")
        check(z["launch"] == f"steam://rungameid/{(3000000000 << 32) | 0x02000000}", "shortcut launch id")
        check(z["playtimeMin"] == 42 and z["cover"].endswith("3000000000p.png"), "shortcut playtime + grid cover")
        check("Hidden One" not in names and "EmulationStation-DE" not in names, "hidden shortcuts and launchers skipped")
        check("Steamworks Common Redistributables" not in names, "Steam tools skipped")
        check(names.count("Store Game") == 1, "Steam game imported into Lutris shown once")
        check("Old Uninstalled" not in names and "notInstalled" not in names, "uninstalled games skipped")
        e = next(g for g in r["games"] if g["name"] == "Epic Game")
        check(e["launch"] == "heroic://launch?appName=epicApp&runner=legendary" and e["playtimeMin"] == 75, "Heroic launch + playtime")
        wg = next(g for g in r["games"] if g["name"] == "Wine Game")
        check(wg["playtimeMin"] == 90 and wg["launch"] == "lutris:rungameid/1", "Lutris playtime + launch")
        sg = next(g for g in r["games"] if g["name"] == "Store Game")
        check(sg["cover"].endswith("library_600x900.jpg"), "animated grid cover skipped for the official one")
        r = run(h, "--sources", "steam", "--count", "10")
        cg = next(g for g in r["games"] if g["name"] == "Capsule Game")
        check(cg["cover"].endswith("library_capsule.jpg"), "library_capsule.jpg used before the landscape header")
        ho = next(g for g in r["games"] if g["name"] == "Header Only")
        check(ho["cover"].endswith(".cache/violetvoid/covers/300.jpg"), "header-only game gets the cached CDN cover")
        check(all("_portrait" not in g for g in r["games"]), "internal flag not leaked")
        r = run(h, "--sources", "steam", "--count", "5")
        check(all(not g.get("shortcut") for g in r["games"]), "shortcuts can be switched off")
        r = run(h, "--count", "2")
        check(len(r["games"]) == 2, "--count respected")
        # cache: second run without --no-cache must give the same answer
        env = dict(os.environ, HOME=h, VIOLETVOID_NO_DOWNLOAD="1")
        a = subprocess.run([sys.executable, SCRIPT], env=env, capture_output=True, text=True).stdout
        b = subprocess.run([sys.executable, SCRIPT], env=env, capture_output=True, text=True).stdout
        check(a == b and os.path.isfile(os.path.join(h, ".cache/violetvoid/continue.json")), "cache written and reused")
    print("FAILED" if fails else "all good")
    sys.exit(1 if fails else 0)

main()
