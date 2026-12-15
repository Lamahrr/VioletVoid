#!/usr/bin/env python3
"""Build the layers of the animated 'Neon Night' wallpaper plugin.

Renders Neon Night twice with the same grain (neon signs on / dimmed, no painted petals),
cuts every sign out of the 'on' render as a soft-edged PNG and writes the positions of
lit windows plus the wall colour around them, so the QML plugin can flicker the signs,
switch windows on and off and let real petals fall.

usage: python3 build_animated.py [W H] [plugin_dir]
"""
import os, sys, json, random, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) >= 3 else (3840, 2160)
PLUGIN = sys.argv[3] if len(sys.argv) >= 4 else os.path.join(HERE, "..", "wallpaper-plugins", "org.violetvoid.neonnight")
IMG = os.path.join(PLUGIN, "contents", "images")
S = W / 3840
OFF_GAIN = 0.12            # how bright a sign is while it is "off" (neon tubes never go fully black)
tmp = tempfile.mkdtemp(prefix="vv-anim-")

def render(gain, name):
    env = dict(os.environ, VV_SIGNS=str(gain), VV_PETALS="0", VV_NOISE="7", VV_META=os.path.join(tmp, name + ".json"))
    out = os.path.join(tmp, name + ".png")
    subprocess.run([sys.executable, os.path.join(HERE, "generate_neonnight.py"), str(W), str(H), out], env=env, check=True)
    return out

with ThreadPoolExecutor(2) as ex:
    on_p, off_p = ex.map(lambda a: render(*a), [(1, "on"), (OFF_GAIN, "off")])
on, off = Image.open(on_p).convert("RGB"), Image.open(off_p).convert("RGB")
meta = json.load(open(os.path.join(tmp, "on.json")))
os.makedirs(IMG, exist_ok=True)
for f in os.listdir(IMG):
    os.remove(os.path.join(IMG, f))

# ---------------------------------------------------------------- background (signs dimmed)
off.save(os.path.join(IMG, "base.jpg"), quality=92, optimize=True, progressive=True)

# ---------------------------------------------------------------- sign cut-outs
diff = ImageChops.difference(on, off).convert("L")
signs = []
for i, (x, y, w, h) in enumerate(meta["signs"]):
    m = int(170 * S)                       # glow reach around the tube
    box = (max(0, x - m), max(0, y - m), min(W, x + w + m), min(H, y + h + m))
    crop = on.crop(box)
    # alpha follows where the sign actually changes the picture, softly faded at the box edge
    a = diff.crop(box).point(lambda v: min(255, v * 40))
    a = a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6 * S))
    edge = Image.new("L", crop.size, 0)
    f = int(40 * S)
    ImageDraw.Draw(edge).rectangle([f, f, crop.width - f, crop.height - f], fill=255)
    a = ImageChops.multiply(a, edge.filter(ImageFilter.GaussianBlur(f / 2)))
    crop.putalpha(a)
    crop.save(os.path.join(IMG, f"sign{i}.png"), optimize=True)
    signs.append({"src": f"sign{i}.png", "x": box[0], "y": box[1], "w": crop.width, "h": crop.height})

# check: background + cut-outs must look like the original 'on' render
test = off.convert("RGBA")
for s in signs:
    test.alpha_composite(Image.open(os.path.join(IMG, s["src"])), (s["x"], s["y"]))
err = ImageChops.difference(test.convert("RGB"), on).convert("L")
hist = err.histogram()
worst = max(i for i, c in enumerate(hist) if c)
over8 = sum(hist[9:]) / (W * H)
print(f"sign layers: {len(signs)}  max error {worst}/255  pixels off by >8: {over8:.5%}")

# ---------------------------------------------------------------- windows that can switch off
rr = random.Random(3)
px = on.load()
cands = []
for x, y, w, h in meta["windows"]:
    cx, cy = x + w // 2, y + h // 2
    if not (0 < x and x + w < W and 0 < y and y + h < H): continue
    if any(sx - 20 < cx < sx + sw + 20 and sy - 20 < cy < sy + sh + 20 for sx, sy, sw, sh in meta["signs"]): continue
    lum = sum(px[cx, cy]) / 3
    if lum < 70: continue                  # hidden behind the pole / too dark to notice
    # wall colour: the darkest pixel a little left and right of the window
    side = [px[min(W - 1, max(0, xx)), cy] for xx in (x - int(7 * S), x + w + int(7 * S), x - int(4 * S))]
    wall = min(side, key=sum)
    cands.append({"x": x - 1, "y": y - 1, "w": w + 2, "h": h + 2, "c": "#%02x%02x%02x" % wall})
rr.shuffle(cands)
windows = cands[:160]
print(f"windows: {len(meta['windows'])} lit, {len(cands)} usable, {len(windows)} animated")

# ---------------------------------------------------------------- petal sprites (white, tinted in QML)
def petal(blur):
    n = 96; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([12, 28, 80, 68], fill=(255, 255, 255, 255))
    d.polygon([(74, 38), (90, 48), (74, 58)], fill=(0, 0, 0, 0))   # the little notch of a sakura petal
    sh = Image.new("L", (n, n), 0); ImageDraw.Draw(sh).ellipse([20, 30, 78, 52], fill=60)
    im = Image.composite(Image.new("RGBA", (n, n), (255, 235, 245, 255)), im, sh.filter(ImageFilter.GaussianBlur(6)))
    im.putalpha(im.getchannel("A"))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
petal(0.6).save(os.path.join(IMG, "petal.png")); petal(5).save(os.path.join(IMG, "petal_blur.png"))

data = {"width": W, "height": H, "signs": signs, "windows": windows}
with open(os.path.join(PLUGIN, "contents", "ui", "layers.js"), "w") as f:
    f.write(".pragma library\n// generated by wallpapers/build_animated.py – do not edit\nvar data = ")
    json.dump(data, f, separators=(",", ":"))
    f.write(";\n")
total = sum(os.path.getsize(os.path.join(IMG, f)) for f in os.listdir(IMG))
print(f"images: {total / 1e6:.1f} MB in {IMG}")
shutil.rmtree(tmp, ignore_errors=True)
