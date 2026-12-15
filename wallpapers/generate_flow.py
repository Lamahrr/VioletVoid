#!/usr/bin/env python3
"""VioletVoid 'Flow' wallpaper (Pillow only): python3 generate_flow.py [W H] [out.png]"""
import sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops

W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) >= 3 else (3840, 2160)
OUT = sys.argv[3] if len(sys.argv) >= 4 else "VioletVoid-Flow.png"
S = W / 3840

img = Image.new("RGB", (W, H), (5, 3, 9))

def blob(cx, cy, rx, ry, color, k):
    g = Image.radial_gradient("L").resize((int(2 * rx * W), int(2 * ry * H)), Image.BILINEAR)
    g = g.point(lambda v: int(255 * math.exp(-((v / 128) ** 2) * 1.2) * k))
    layer = Image.new("RGB", (W, H))
    layer.paste(Image.new("RGB", g.size, color), (int(cx * W - rx * W), int(cy * H - ry * H)), g)
    return layer

for b in [(0.80, 0.28, 0.50, 0.60, (100, 28, 190), 0.38),
          (0.12, 0.92, 0.45, 0.40, (60, 18, 130), 0.30),
          (0.55, 0.60, 0.28, 0.22, (190, 60, 230), 0.12)]:
    img = ImageChops.add(img, blob(*b))

# --- flowing light ribbon: bundle of thin curves
lines = Image.new("RGB", (W, H))
ld = ImageDraw.Draw(lines)
N = 38
xs = [-0.05 + 1.1 * k / 699 for k in range(700)]
for i in range(N):
    t = i / (N - 1)
    pts = []
    for x in xs:
        base = 0.60 - 0.22 * x + 0.10 * math.sin(2.2 * math.pi * x + 0.6)
        width = 0.20 * math.cos(1.6 * math.pi * x - 0.9 + t * 0.35)
        y = base + (t - 0.5) * width + 0.012 * math.sin(9 * x + t * 3)
        pts.append((x * W, y * H))
    edge = abs(t - 0.5) * 2
    f = 0.45 + 0.55 * edge ** 2
    c0, c1 = (124, 58, 237), (232, 121, 249)
    c = tuple(int((c0[j] * (1 - t) + c1[j] * t) * f) for j in range(3))
    ld.line(pts, fill=c, width=max(1, int(2 * S)))
glow = lines
for r, g in ((90, 0.9), (20, 0.55), (3, 0.9)):
    bl = lines.filter(ImageFilter.GaussianBlur(r * S)).point(lambda v, g=g: min(255, int(v * g)))
    glow = ImageChops.add(glow, bl)
img = ImageChops.add(img, glow)

# --- small HUD accent bottom-left
hd = ImageDraw.Draw(img)
x0, y0 = int(150 * S), int(H - 170 * S)
for k in range(24):
    h = (18 if k % 6 else 40) * S
    hd.line([(x0 + k * 14 * S, y0), (x0 + k * 14 * S, y0 - h)], fill=(120, 80, 170), width=max(1, int(2 * S)))
hd.line([(x0, y0 + 14 * S), (x0 + 330 * S, y0 + 14 * S)], fill=(168, 85, 247), width=max(1, int(3 * S)))

# --- vignette
vig = Image.radial_gradient("L").resize((int(W * 1.5), int(H * 1.7)), Image.BILINEAR)
vig = vig.point(lambda v: int(255 * max(0.3, 1 - (v / 255) ** 1.6 * 1.1)))
vig = vig.crop((int(W * 0.25), int(H * 0.35), int(W * 0.25) + W, int(H * 0.35) + H))
img = Image.composite(img, Image.new("RGB", (W, H)), vig)

# --- film grain
noise = Image.effect_noise((W, H), 14).point(lambda v: v - 128 + 128)
grain = Image.merge("RGB", (noise, noise, noise))
img = ImageChops.add(img, grain, scale=1.0, offset=-128)
img = ImageChops.add(img, Image.new("RGB", (W, H), (0, 0, 0)))
img.save(OUT, optimize=True)
print("wrote", OUT, W, H)
