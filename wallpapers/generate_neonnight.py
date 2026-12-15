#!/usr/bin/env python3
"""VioletVoid 'Neon Night' – anime-style night city + gaming HUD (Pillow only)
usage: python3 generate_city.py [W H] [out.png]"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) >= 3 else (3840, 2160)
OUT = sys.argv[3] if len(sys.argv) >= 4 else "VioletVoid-NeonNight.png"
# layer mode (used by build_animated.py): VV_SIGNS = sign brightness, VV_PETALS=0 drops the painted petals,
# VV_META = json file that receives sign boxes + lit windows, VV_NOISE = fixed grain seed
import os, json
SIGN_GAIN = float(os.environ.get("VV_SIGNS", "1"))
PETALS = os.environ.get("VV_PETALS", "1") != "0"
META = {"size": [W, H], "signs": [], "windows": []}
S = W / 3840
R = random.Random(42)
CJK = "/usr/share/fonts/google-noto-sans-cjk-fonts/NotoSansCJK-Bold.ttc"
MONO = "/usr/share/fonts/fira-code/FiraCode-Bold.ttf"
def font(path, size):
    try: return ImageFont.truetype(path, int(size * S))
    except Exception:
        try: return ImageFont.truetype(CJK, int(size * S))
        except Exception: return ImageFont.load_default()

def glow(layer, radii=((40, 1.0), (12, 1.0), (3, 0.8))):
    out = layer
    for r, g in radii:
        bl = layer.filter(ImageFilter.GaussianBlur(r * S))
        if g != 1.0: bl = bl.point(lambda v, g=g: min(255, int(v * g)))
        out = ImageChops.add(out, bl)
    return out

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

HZ = int(H * 0.78)
# ---------------- sky
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
stops = [(0.0, (6, 3, 12)), (0.40, (24, 9, 44)), (0.65, (62, 22, 104)), (0.78, (150, 60, 200)), (1.0, (40, 14, 70))]
for y in range(H):
    f = y / H
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if a <= f <= b:
            d.line([(0, y), (W, y)], fill=lerp(ca, cb, ((f - a) / (b - a)) ** 1.2)); break

# stars
st = Image.new("RGB", (W, H)); sd = ImageDraw.Draw(st)
for _ in range(int(700 * S) + 200):
    x, y = R.randrange(W), int(R.random() ** 1.8 * H * 0.6)
    v = int(90 + 165 * R.random() ** 3); r = max(1, int(S * (1 if R.random() < .85 else 2)))
    sd.ellipse([x - r, y - r, x + r, y + r], fill=(v, int(v * .85), v))
img = ImageChops.add(img, st)

# ---------------- moon
mx, my, mr = int(W * 0.79), int(H * 0.33), int(340 * S)
moon = Image.new("RGB", (W, H)); md = ImageDraw.Draw(moon)
md.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(238, 222, 255))
for cx, cy, cr in [(-.3, -.2, .18), (.25, .1, .12), (-.05, .35, .1), (.35, -.35, .08), (-.4, .25, .07)]:
    md.ellipse([mx + cx * mr - cr * mr, my + cy * mr - cr * mr, mx + cx * mr + cr * mr, my + cy * mr + cr * mr], fill=(214, 196, 240))
halo = Image.new("RGB", (W, H))
ImageDraw.Draw(halo).ellipse([mx - mr * 1.1, my - mr * 1.1, mx + mr * 1.1, my + mr * 1.1], fill=(150, 90, 230))
img = ImageChops.add(img, halo.filter(ImageFilter.GaussianBlur(220 * S)))
img = ImageChops.add(img, halo.filter(ImageFilter.GaussianBlur(70 * S)).point(lambda v: v // 2))
mm = Image.new("L", (W, H)); ImageDraw.Draw(mm).ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=255)
img = Image.composite(moon, img, mm.filter(ImageFilter.GaussianBlur(2 * S)))
# thin clouds across the moon
cl = Image.new("L", (W, H)); cd = ImageDraw.Draw(cl)
for k, (dy, dx, ln) in enumerate([(150, -350, 520), (215, 120, 640), (265, -150, 420)]):
    cy, cx = my + dy * S, mx + dx * S
    cd.ellipse([cx - ln * S, cy - 9 * S, cx + ln * S, cy + 9 * S], fill=255)
cl = cl.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda v: int(v * .8))
img = Image.composite(Image.new("RGB", (W, H), (60, 24, 100)), img, cl)

# ---------------- city layers
def city(base, hmin, hmax, wmin, wmax, color, win_p, win_cols, seed, antenna=False):
    rr = random.Random(seed)
    layer = Image.new("RGB", (W, H)); ld = ImageDraw.Draw(layer)
    mask = Image.new("L", (W, H)); md = ImageDraw.Draw(mask)
    lights = Image.new("RGB", (W, H)); lt = ImageDraw.Draw(lights)
    blds = []
    x = -rr.randint(0, 80) * S
    while x < W:
        bw = rr.randint(wmin, wmax) * S; bh = rr.randint(hmin, hmax) * S
        top = base - bh
        for dd in (ld, md):
            dd.rectangle([x, top, x + bw, H], fill=color if dd is ld else 255)
            if rr.random() < .35:  # rooftop box / water tank
                tw = bw * rr.uniform(.2, .4); tx = x + bw * rr.uniform(.1, .5)
                dd.rectangle([tx, top - 40 * S, tx + tw, top], fill=color if dd is ld else 255)
        if antenna and rr.random() < .4:
            ax = x + bw * rr.uniform(.3, .7)
            for dd in (ld, md):
                dd.line([(ax, top), (ax, top - 120 * S)], fill=color if dd is ld else 255, width=int(4 * S))
            lt.ellipse([ax - 6 * S, top - 126 * S, ax + 6 * S, top - 114 * S], fill=(255, 70, 120))
        # windows
        ww, wh, gx, gy = 9 * S, 13 * S, 26 * S, 38 * S
        yy = top + 30 * S
        while yy < base - 10 * S:
            xx = x + 20 * S
            while xx < x + bw - 20 * S - ww:
                if rr.random() < win_p * (1.8 if (int(yy) // 200) % 3 == 0 else .6):
                    wc = rr.choice(win_cols)
                    lt.rectangle([xx, yy, xx + ww, yy + wh], fill=wc)
                    if seed == 7: META["windows"].append([round(xx), round(yy), round(ww) + 1, round(wh) + 1])
                xx += gx
            yy += gy
        blds.append((x, top, bw, bh))
        x += bw + rr.randint(-10, 30) * S
    return layer, mask, lights, blds

far, farm, farl, _ = city(HZ, 200, 700, 120, 260, (44, 20, 78), .18, [(120, 80, 170), (150, 100, 200)], 1)
img = Image.composite(far, img, farm)
img = ImageChops.add(img, glow(farl, ((10, .8),)))
# haze between layers
hz = Image.new("RGB", (W, H)); ImageDraw.Draw(hz).rectangle([0, HZ - 260 * S, W, HZ + 40 * S], fill=(110, 40, 160))
img = ImageChops.add(img, hz.filter(ImageFilter.GaussianBlur(120 * S)).point(lambda v: int(v * .55)))

midbase = int(H * 0.93)
mid, midm, midl, blds = city(midbase, 380, 1250, 160, 360, (16, 8, 30), .16,
                             [(200, 140, 200), (160, 120, 220), (210, 110, 170), (120, 100, 210), (240, 200, 160)], 7, antenna=True)
img = Image.composite(mid, img, midm)
img = ImageChops.add(img, glow(midl, ((14, .7), (3, .5))))

# ---------------- neon signs on mid buildings
signs = Image.new("RGB", (W, H)); sg = ImageDraw.Draw(signs)
texts = [("ゲーム", (232, 121, 249)), ("アーケード", (168, 85, 247)), ("レベルアップ", (255, 120, 190)),
         ("コンボ", (125, 211, 252)), ("プレイ", (192, 132, 252))]
fs = font(CJK, 64)
cands = [b for b in blds if b[2] > 220 * S and b[3] > 650 * S and 0 < b[0] < W - 200 * S]
R.shuffle(cands)
hb = max([b for b in blds if W * .2 < b[0] < W * .5], key=lambda b: b[2])
used = [hb[0]]
for (txt, col), b in zip(texts, cands):
    x, top, bw, bh = b
    if any(abs(x - u) < 420 * S for u in used): continue
    used.append(x)
    ch = 78 * S; pad = 22 * S
    sx = x + (bw - (ch + 2 * pad)) / 2 if R.random() < .5 else x + 18 * S
    sy = top + 80 * S + R.random() * 120 * S
    h = len(txt) * ch + 2 * pad
    sg.rounded_rectangle([sx, sy, sx + ch + 2 * pad, sy + h], radius=int(10 * S), outline=col, width=int(5 * S))
    META["signs"].append([round(sx), round(sy), round(ch + 2 * pad), round(h)])
    for i, c in enumerate(txt):
        sg.text((sx + pad + ch / 2, sy + pad + i * ch + ch / 2), c, font=fs, fill=col, anchor="mm")
# a horizontal one
fh = font(CJK, 70)
t = "ゲームセンター"
tw = sg.textlength(t, font=fh)
hx, hy = hb[0] + hb[2] / 2 - tw / 2, hb[1] + 40 * S
sg.rounded_rectangle([hx - 30 * S, hy - 20 * S, hx + tw + 30 * S, hy + 100 * S], radius=int(12 * S), outline=(232, 121, 249), width=int(5 * S))
sg.text((hx, hy + 40 * S), t, font=fh, fill=(255, 200, 250), anchor="lm")
META["signs"].append([round(hx - 30 * S), round(hy - 20 * S), round(tw + 60 * S), round(120 * S)])
if SIGN_GAIN != 1: signs = signs.point(lambda v: int(v * SIGN_GAIN))
img = ImageChops.add(img, glow(signs, ((60, 1.1), (18, 1.0), (4, .9))))

# ---------------- foreground: utility pole + wires + railing
fg = Image.new("L", (W, H)); fd = ImageDraw.Draw(fg)
px_ = int(W * 0.10)
fd.rectangle([px_ - 22 * S, H * 0.12, px_ + 22 * S, H], fill=255)
arms = []
for k, (yy, half) in enumerate([(0.17, 190), (0.24, 160), (0.31, 120)]):
    y = H * yy
    fd.rectangle([px_ - half * S, y - 9 * S, px_ + half * S, y + 9 * S], fill=255)
    for sx in (-half + 20, -half / 2, half / 2, half - 20):
        fd.rectangle([px_ + sx * S - 7 * S, y - 26 * S, px_ + sx * S + 7 * S, y - 9 * S], fill=255)
        arms.append((px_ + sx * S, y - 26 * S, k))
fd.rectangle([px_ + 30 * S, H * 0.38, px_ + 110 * S, H * 0.46], fill=255)  # transformer
fd.line([(px_ + 22 * S, H * .40), (px_ + 30 * S, H * .40)], fill=255, width=int(8 * S))
# second pole far right, smaller
qx = int(W * 0.94)
fd.rectangle([qx - 12 * S, H * 0.30, qx + 12 * S, H], fill=255)
for yy, half in [(0.33, 110), (0.38, 90)]:
    fd.rectangle([qx - half * S, H * yy - 6 * S, qx + half * S, H * yy + 6 * S], fill=255)
# wires: catenaries from pole 1 arms to off-screen / pole 2
for (ax, ay, k) in arms:
    ex, ey = W + 50 * S, H * (0.30 + 0.05 * k) + R.uniform(-30, 30) * S
    sag = (200 + 90 * R.random()) * S
    pts = []
    for i in range(201):
        t = i / 200
        pts.append((ax + (ex - ax) * t, ay + (ey - ay) * t + sag * 4 * t * (1 - t)))
    fd.line(pts, fill=255, width=max(2, int(4 * S)))
for (ax, ay, k) in arms[:5]:
    ex, ey = -50 * S, ay + (60 + 40 * k) * S
    pts = [(ax + (ex - ax) * t, ay + (ey - ay) * t + 70 * S * 4 * t * (1 - t)) for t in [i / 60 for i in range(61)]]
    fd.line(pts, fill=255, width=max(2, int(4 * S)))
img = Image.composite(Image.new("RGB", (W, H), (7, 3, 12)), img, fg)
# ---------------- sakura petals
pet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for i in range(70 if PETALS else 0):
    z = R.random()  # depth
    size = (8 + 22 * z) * S
    p = Image.new("RGBA", (int(size * 2.2), int(size * 2.2)), (0, 0, 0, 0))
    pd = ImageDraw.Draw(p)
    col = lerp((200, 120, 220), (255, 190, 230), R.random()) + (int(120 + 120 * z),)
    pd.ellipse([size * .5, size * .75, size * 1.7, size * 1.45], fill=col)
    pd.polygon([(size * 1.6, size * .95), (size * 1.85, size * 1.1), (size * 1.6, size * 1.25)], fill=(0, 0, 0, 0))
    p = p.rotate(R.uniform(0, 360), resample=Image.BICUBIC, expand=True)
    if z < .35: p = p.filter(ImageFilter.GaussianBlur(3 * S))
    if z > .92: p = p.filter(ImageFilter.GaussianBlur(6 * S))
    # drift diagonally from top-right
    x = int(R.random() * W); y = int(R.random() ** 1.3 * H * .95)
    pet.alpha_composite(p, (min(W - p.width, max(0, x)), min(H - p.height, max(0, y))))
img = Image.alpha_composite(img.convert("RGBA"), pet).convert("RGB")

# ---------------- gaming HUD
hud = Image.new("RGB", (W, H)); hd = ImageDraw.Draw(hud)
fm, fsm, fb = font(MONO, 34), font(MONO, 26), font(MONO, 44)
x0, y0 = 120 * S, 110 * S
ft = font(MONO, 30)
for i, line in enumerate(["STAGE 1-1  ネオン街", "SCORE 0013370", "x 03  ♥"]):
    tw = hd.textlength(line, font=font(CJK, 30) if "ネ" in line else ft)
    hd.text((W - 120 * S - tw, y0 + 10 * S + i * 46 * S), line, font=font(CJK, 30) if "ネ" in line else ft,
            fill=(232, 222, 245) if i == 0 else (192, 132, 252))
img = ImageChops.add(img, glow(hud, ((10, .7),)))

# ---------------- grade: scanline-free grain + vignette
vig = Image.radial_gradient("L").resize((int(W * 1.5), int(H * 1.7)), Image.BILINEAR)
vig = vig.point(lambda v: int(255 * max(.35, 1 - (v / 255) ** 1.8 * 1.0)))
vig = vig.crop((int(W * .25), int(H * .35), int(W * .25) + W, int(H * .35) + H))
img = Image.composite(img, Image.new("RGB", (W, H), (4, 2, 8)), vig)
if os.environ.get("VV_NOISE"):  # reproducible grain so several renders line up pixel-exactly
    n = Image.frombytes("L", (W, H), random.Random(int(os.environ["VV_NOISE"])).randbytes(W * H))
    n = n.point(lambda v: 128 + (v - 128) * 17 // 128)
else:
    n = Image.effect_noise((W, H), 10)
img = ImageChops.add(img, Image.merge("RGB", (n, n, n)), offset=-128)
img.save(OUT, optimize=True) if OUT.endswith(".png") else img.save(OUT, quality=93)
if os.environ.get("VV_META"):
    json.dump(META, open(os.environ["VV_META"], "w"))
print("wrote", OUT, W, H)
