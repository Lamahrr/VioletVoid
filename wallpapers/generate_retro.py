#!/usr/bin/env python3
"""VioletVoid wallpaper generator: python3 generate.py [W H] [out.png]"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) >= 3 else (3840, 2160)
OUT = sys.argv[3] if len(sys.argv) >= 4 else "VioletVoid.png"
S = W / 3840
random.seed(7)
HZ = int(H * 0.60)  # horizon

# --- background gradient
bg = Image.new("RGB", (W, H))
px = bg.load()
top, mid, bot = (5, 3, 10), (24, 8, 42), (8, 5, 14)
col = []
for y in range(H):
    if y < HZ:
        t = (y / HZ) ** 1.6
        c = tuple(int(top[i] + (mid[i] - top[i]) * t) for i in range(3))
    else:
        t = ((y - HZ) / (H - HZ)) ** 0.7
        c = tuple(int(mid[i] + (bot[i] - mid[i]) * t) for i in range(3))
    col.append(c)
d = ImageDraw.Draw(bg)
for y, c in enumerate(col):
    d.line([(0, y), (W, y)], fill=c)

# --- stars
stars = Image.new("RGB", (W, H))
sd = ImageDraw.Draw(stars)
for _ in range(int(900 * S * S) + 300):
    x, y = random.randrange(W), random.randrange(int(HZ * 0.95))
    b = random.random() ** 3
    r = 1 if b < 0.8 else 2
    r = max(1, int(r * S * 1.5))
    v = int(80 + 175 * b)
    sd.ellipse([x - r, y - r, x + r, y + r], fill=(v, int(v * 0.8), v))
bg = ImageChops.add(bg, stars)

def glow(layer, radii=(60, 25, 8), gains=(1.0, 1.0, 1.0)):
    out = layer.copy()
    for r, g in zip(radii, gains):
        bl = layer.filter(ImageFilter.GaussianBlur(r * S))
        if g != 1.0:
            bl = bl.point(lambda v: min(255, int(v * g)))
        out = ImageChops.add(out, bl)
    return out

# --- hexagon "sun" ring on the horizon
cx, cy, R = W // 2, HZ - int(40 * S), int(520 * S)
hexl = Image.new("RGB", (W, H))
hd = ImageDraw.Draw(hexl)
def hexpts(r, rot=math.pi / 6):
    return [(cx + r * math.cos(rot + k * math.pi / 3), cy + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]
# filled inner glow
for i, (rr, w, c) in enumerate([(R, 14, (192, 132, 252)), (R * 0.82, 6, (168, 85, 247)), (R * 0.66, 3, (232, 121, 249))]):
    p = hexpts(rr)
    hd.line(p + [p[0]], fill=c, width=max(2, int(w * S)), joint="curve")
hexl = glow(hexl, (120, 40, 10), (0.9, 0.8, 0.9))
# dark gradient core inside the hex
core = Image.new("RGB", (W, H))
cm = Image.new("L", (W, H), 0)
ImageDraw.Draw(cm).polygon(hexpts(R * 0.62), fill=255)
cd = ImageDraw.Draw(core)
y0 = int(cy - R * 0.62)
for y in range(y0, HZ):
    t = (y - y0) / max(1, HZ - y0)
    cd.line([(0, y), (W, y)], fill=(int(60 + 110 * t), int(15 + 30 * t), int(110 + 110 * t)))
hexl = ImageChops.add(hexl, Image.composite(core, Image.new("RGB", (W, H)), cm))
# horizontal cut stripes (synthwave sun style)
cut = Image.new("L", (W, H), 255)
cdr = ImageDraw.Draw(cut)
for k in range(8):
    yy = int(cy - R * 0.30) + int((k * k * 6 + k * 20) * S)
    cdr.rectangle([cx - R * 0.9, yy, cx + R * 0.9, yy + int((3 + k * 2.5) * S)], fill=0)
hexl = Image.composite(hexl, Image.new("RGB", (W, H)), cut)
# keep stars out of the hex
smask = Image.new("L", (W, H), 0)
ImageDraw.Draw(smask).polygon(hexpts(R * 1.02), fill=255)
ImageDraw.Draw(smask).rectangle([0, HZ, W, H], fill=0)
bg = Image.composite(Image.new("RGB", (W, H), col[cy]), bg, smask.filter(ImageFilter.GaussianBlur(6)))
# mask everything below horizon
mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).rectangle([0, 0, W, HZ], fill=255)
bg = Image.composite(ImageChops.add(bg, hexl), bg, mask)

# --- perspective grid
grid = Image.new("RGB", (W, H))
gd = ImageDraw.Draw(grid)
gc = (120, 50, 190)
lw = max(2, int(3 * S))
vx = cx
for k in range(-24, 25):
    xb = vx + k * 420 * S
    gd.line([(vx + (xb - vx) * 0.02, HZ), (vx + (xb - vx) * 3.2, H)], fill=gc, width=lw)
for i in range(1, 18):
    t = (i / 18) ** 2.0
    y = int(HZ + (H - HZ) * t)
    gd.line([(0, y), (W, y)], fill=gc, width=lw)
gd.line([(0, HZ), (W, HZ)], fill=(232, 121, 249), width=max(3, int(5 * S)))
# fade grid toward horizon
fade = Image.new("L", (W, H), 0)
fdd = ImageDraw.Draw(fade)
for y in range(HZ, H):
    fdd.line([(0, y), (W, y)], fill=int(255 * min(1, 0.08 + ((y - HZ) / (H - HZ)) * 1.1)))
grid = Image.composite(grid, Image.new("RGB", (W, H)), fade)
grid = glow(grid, (30, 8), (0.8, 0.7))
bg = ImageChops.add(bg, grid)

# --- horizon haze
haze = Image.new("RGB", (W, H))
ImageDraw.Draw(haze).ellipse([cx - 1900 * S, HZ - 140 * S, cx + 1900 * S, HZ + 140 * S], fill=(60, 18, 100))
haze = haze.filter(ImageFilter.GaussianBlur(120 * S))
bg = ImageChops.add(bg, haze)

# --- scanlines + vignette
scan = Image.new("L", (W, H), 255)
sdd = ImageDraw.Draw(scan)
step = max(3, int(4 * S))
for y in range(0, H, step):
    sdd.line([(0, y), (W, y)], fill=225)
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-W * 0.25, -H * 0.35, W * 1.25, H * 1.35], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(400 * S))
m = ImageChops.multiply(scan, vig)
bg = Image.composite(bg, Image.new("RGB", (W, H), (0, 0, 0)), m)

# --- tag
try:
    font = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", int(46 * S))
    try: font.set_variation_by_name("Bold")
    except Exception: pass
except Exception:
    font = ImageFont.load_default()
td = ImageDraw.Draw(bg)
txt = "V I O L E T V O I D"
tw = td.textlength(txt, font=font)
td.text((W - tw - 90 * S, H - 120 * S), txt, font=font, fill=(120, 80, 170))

bg.save(OUT, optimize=True)
print("wrote", OUT, W, H)
